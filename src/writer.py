"""
The AI writer - how the studio talks to the free AI models.

Rules (as requested):
  1. PRIMARY = Google Gemini **Flash** models only (all Flash models your key can use, newest first).
  2. If a model fails (error, busy, bad or incomplete answer), the studio waits 3 seconds and switches to another
     Flash model, shuffling between them, until the script is successfully written.
  3. Only when EVERY Flash model has failed 10 times does it switch to the **Flash-Lite** models (same rules).
  4. A model that does not exist for your key, or has no free quota at all, is skipped at once.
  5. Last resort (only if Flash-Lite also fails 10 times each): the optional free backups Groq, OpenRouter,
     Cerebras, Mistral - and if nothing answers, the offline planner. Every attempt is logged in
     build/writer_log.json and the reason is written in the production report.

Secrets: GEMINI_API_KEY (needed). Optional backups: GROQ_API_KEY, OPENROUTER_API_KEY, CEREBRAS_API_KEY, MISTRAL_API_KEY.
Optional repository variables: GEMINI_MODEL (force one Flash model), GEMINI_SWITCH_SECONDS (default 3),
GEMINI_MAX_FAILS (default 10).
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUILD, env, log, warn  # noqa: E402

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
NOT_TEXT = ("image", "tts", "audio", "live", "embedding", "robotics", "computer", "veo", "imagen", "learnlm", "aqa", "native",
            "thinking-exp", "nano", "banana", "vision", "8b", "gemma", "pro", "ultra", "argon", "carbon")
# Gemini 4 models have code names instead of "flash" in the name: gemini-4-hydrogen is the Flash-tier model.
# More Flash-tier names can be added without code changes with the GEMINI_FLASH_NAMES setting (comma separated).
FLASH_NAMES = ("flash", "hydrogen")


def flash_names() -> tuple:
    extra = tuple(x.strip().lower() for x in env("GEMINI_FLASH_NAMES", "").split(",") if x.strip())
    return FLASH_NAMES + extra


def is_flash_tier(name: str) -> bool:
    n = name.lower()
    return n.startswith("gemini") and any(w in n for w in flash_names())


def http_json(url: str, payload: dict | None = None, headers: dict | None = None, timeout: int = 240) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "flat-studio/3", **(headers or {})},
                                 method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_json_loose(text: str):
    """JSON from a model answer: tolerates ``` fences, text around it, trailing commas and // comments."""
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    t = re.sub(r"^```(?:json)?|```$", "", t.strip(), flags=re.M).strip()
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        pass
    a = min([i for i in (t.find("{"), t.find("[")) if i >= 0] or [0])
    b = max(t.rfind("}"), t.rfind("]"))
    chunk = t[a:b + 1]
    chunk = re.sub(r"(?m)^\s*//.*$", "", chunk)
    chunk = re.sub(r",\s*([}\]])", r"\1", chunk)
    return json.loads(chunk)


def version_key(name: str) -> tuple:
    m = re.search(r"(\d+)(?:\.(\d+))?", name)
    major, minor = (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)
    stable = 0 if any(t in name for t in ("preview", "exp")) else 1
    latest = 1 if "latest" in name else 0
    return (major, minor, stable, latest)


class Rejected(Exception):
    """The model answered, but the answer was not good enough (sent back as feedback on the next try)."""


OPENAI_LIKE = [
    ("Groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1",
     [r"llama-3\.3-70b", r"gpt-oss-120b", r"llama-4-maverick", r"qwen3?-32b", r"kimi", r"llama"], ["llama-3.3-70b-versatile", "openai/gpt-oss-120b"]),
    ("OpenRouter", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1",
     [r"deepseek.*:free", r"gpt-oss-120b:free", r"llama-3\.3-70b.*:free", r"qwen3.*:free", r"gemini.*:free", r"mistral.*:free", r":free"],
     ["deepseek/deepseek-chat-v3.1:free", "openai/gpt-oss-120b:free", "meta-llama/llama-3.3-70b-instruct:free"]),
    ("Cerebras", "CEREBRAS_API_KEY", "https://api.cerebras.ai/v1", [r"gpt-oss-120b", r"llama-3\.3-70b", r"qwen-3-235b", r"llama"], ["gpt-oss-120b", "llama-3.3-70b"]),
    ("Mistral", "MISTRAL_API_KEY", "https://api.mistral.ai/v1", [r"mistral-medium-latest", r"mistral-small-latest", r"mistral-large-latest"], ["mistral-small-latest"]),
]


class Writer:
    def __init__(self):
        self.key = env("GEMINI_API_KEY")
        self.groups: dict[str, list[str]] | None = None
        self.used: list[str] = []
        self.attempts: list[dict] = []
        self.listed: dict[str, list[str]] = {}
        self.variant: dict[str, str] = {}     # "full" (JSON mode + thinking) or "plain" after a 400
        self.blocked: set[str] = set()       # models that do not exist / have no free quota for this key
        self.switch = float(env("GEMINI_SWITCH_SECONDS", "3") or 3)
        self.max_fails = int(env("GEMINI_MAX_FAILS", "10") or 10)
        self.sleep = time.sleep
        self.rng = random.Random(env("RUN_ID", "") or time.time())

    # -- bookkeeping --------------------------------------------------------------
    def note(self, provider: str, model: str, ok: bool, msg: str = "") -> None:
        self.attempts.append({"provider": provider, "model": model, "ok": ok, "msg": msg[:300], "time": time.strftime("%H:%M:%S")})
        try:
            BUILD.mkdir(parents=True, exist_ok=True)
            (BUILD / "writer_log.json").write_text(json.dumps(self.attempts, indent=1, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

    @property
    def available(self) -> list[str]:
        out = ["Gemini"] if self.key else []
        return out + [n for n, sec, *_ in OPENAI_LIKE if env(sec)]

    def explain(self) -> str:
        if self.used:
            return f"Written by {self.used[-1]}."
        if not self.available:
            return ("NO AI KEY FOUND - the offline planner made this video. Add a free GEMINI_API_KEY as a repository secret - "
                    "see docs/AI_KEYS.md.")
        fails = [a for a in self.attempts if not a["ok"]]
        last = fails[-1]["msg"] if fails else "no answer"
        return (f"Every Gemini Flash and Flash-Lite model failed {self.max_fails} times ({len(fails)} attempts); last error: {last}. "
                "The offline planner made this video. Run 'Check my AI keys' to see what is wrong.")

    # -- Gemini models ----------------------------------------------------------------
    def gemini_groups(self) -> dict[str, list[str]]:
        """{'flash': [...], 'lite': [...]} - the text models this key can use."""
        if self.groups is not None:
            return self.groups
        names: list[str] = []
        if self.key:
            try:
                data = http_json(f"{GEMINI_URL}/models?pageSize=1000", headers={"x-goog-api-key": self.key}, timeout=30)
                for m in data.get("models", []):
                    n = m.get("name", "").replace("models/", "")
                    if "generateContent" in m.get("supportedGenerationMethods", []) and is_flash_tier(n) \
                            and not any(b in n.replace("flash-lite", "") for b in NOT_TEXT):
                        names.append(n)
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="ignore")[:300]
                self.note("Gemini", "(list models)", False, f"HTTP {e.code} {body}")
                if e.code in (400, 401, 403):
                    warn(f"Gemini key rejected (HTTP {e.code}) - check the GEMINI_API_KEY secret")
                    self.key = ""
            except Exception as e:  # network trouble: use a built-in list
                self.note("Gemini", "(list models)", False, str(e))
        flash = sorted({n for n in names if "lite" not in n}, key=version_key, reverse=True)[:4]
        lite = sorted({n for n in names if "lite" in n}, key=version_key, reverse=True)[:3]
        if self.key and not names:
            flash, lite = ["gemini-4-hydrogen", "gemini-flash-latest", "gemini-2.5-flash"], ["gemini-flash-lite-latest", "gemini-2.5-flash-lite"]
        forced = env("GEMINI_MODEL")
        if forced:
            (lite if "lite" in forced else flash).insert(0, forced)
        self.groups = {"flash": list(dict.fromkeys(flash)), "lite": list(dict.fromkeys(lite))}
        return self.groups

    def gemini_once(self, model: str, system: str, user: str, as_json: bool, search: bool, max_out: int):
        """ONE request to one model. Returns the answer or raises (HTTPError / ValueError / Rejected ...)."""
        variant = self.variant.get(model, "full")
        cfg: dict = {"maxOutputTokens": max_out, "temperature": 0.85}
        if as_json and not search:
            cfg["responseMimeType"] = "application/json"
        if variant == "full" and "lite" not in model:
            cfg["thinkingConfig"] = {"thinkingLevel": "low"} if re.search(r"gemini-[3-9]", model) else {"thinkingBudget": 1024}
        payload = {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": user}]}],
                   "generationConfig": cfg}
        if search:
            payload["tools"] = [{"google_search": {}}]
        data = http_json(f"{GEMINI_URL}/models/{model}:generateContent", payload, headers={"x-goog-api-key": self.key})
        cand = (data.get("candidates") or [{}])[0]
        parts = (cand.get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if not text.strip():
            raise ValueError(f"empty answer (finishReason {cand.get('finishReason')})")
        return parse_json_loose(text) if as_json else text

    def gemini_rounds(self, system: str, user: str, as_json: bool, search: bool, max_out: int, validate, quick: bool):
        groups = self.gemini_groups()
        for gname in ("flash", "lite"):
            models = [m for m in groups.get(gname, []) if m not in self.blocked]
            if not models or not self.key:
                continue
            limit = 2 if quick else self.max_fails
            fails = {m: 0 for m in models}
            feedback = ""
            log(f"   Gemini {gname.upper()} models: {', '.join(models)} (switch every {self.switch:g}s, up to {limit} fails each)")
            while self.key and any(fails[m] < limit and m not in self.blocked for m in models):
                order = [m for m in models if fails[m] < limit and m not in self.blocked]
                self.rng.shuffle(order)
                for model in order:
                    if not self.key:
                        return None
                    ask_user = user + (f"\n\nYOUR PREVIOUS ANSWER WAS REJECTED: {feedback}\nWrite the COMPLETE answer again and fix this." if feedback else "")
                    try:
                        log(f"   Gemini {model} (try {fails[model] + 1}/{limit})")
                        out = self.gemini_once(model, system, ask_user, as_json, search, max_out)
                        if validate is not None:
                            ok = validate(out)
                            if ok is not True:
                                raise Rejected(str(ok or "the answer is incomplete"))
                        self.used.append(f"Gemini {model}")
                        self.note("Gemini", model, True)
                        return out
                    except urllib.error.HTTPError as e:
                        body = e.read().decode(errors="ignore")[:600]
                        self.note("Gemini", model, False, f"HTTP {e.code} {body}")
                        log(f"   Gemini {model}: HTTP {e.code} {body[:150]}")
                        if e.code in (401, 403) or (e.code == 400 and ("API_KEY" in body.upper() or "API key" in body)):
                            warn("Gemini key rejected - check the GEMINI_API_KEY secret")
                            self.key = ""
                            return None
                        if e.code == 400 and self.variant.get(model, "full") == "full":
                            self.variant[model] = "plain"  # some models refuse JSON mode / thinking settings
                        if e.code == 404 or "limit: 0" in body:
                            self.blocked.add(model)  # not available for this key - skip at once
                        elif e.code == 429 and re.search(r"PerDay|per day|daily", body, re.I):
                            self.blocked.add(model)  # today's free amount is used up - do not waste time on it again in this run
                            log(f"   Gemini {model}: today's free requests are used up - skipped for the rest of this run")
                        fails[model] += 1
                    except Rejected as e:
                        feedback = str(e)[:600]
                        self.note("Gemini", model, False, f"rejected: {feedback}")
                        log(f"   Gemini {model}: answer rejected ({feedback[:150]})")
                        fails[model] += 1
                    except (ValueError, json.JSONDecodeError) as e:
                        feedback = "The answer was not one complete, valid JSON object." if as_json else ""
                        self.note("Gemini", model, False, f"bad answer: {e}")
                        log(f"   Gemini {model}: unusable answer ({str(e)[:120]})")
                        fails[model] += 1
                    except Exception as e:  # timeouts, connection resets
                        self.note("Gemini", model, False, str(e))
                        log(f"   Gemini {model}: {str(e)[:150]}")
                        fails[model] += 1
                    self.sleep(self.switch)
            warn(f"Every Gemini {gname} model failed {limit} times" + (" - switching to Flash-Lite" if gname == "flash" else ""))
        return None

    # -- optional backups ------------------------------------------------------------------
    def openai_like(self, name: str, secret: str, base: str, prefs: list[str], defaults: list[str],
                    system: str, user: str, as_json: bool, max_out: int, validate=None):
        key = env(secret)
        if not key:
            return None
        hdr = {"Authorization": f"Bearer {key}"}
        if name == "OpenRouter":
            hdr.update({"HTTP-Referer": "https://github.com", "X-Title": "Flat Studio"})
        if name not in self.listed:
            models: list[str] = []
            try:
                data = http_json(base + "/models", headers=hdr, timeout=30)
                ids = [m.get("id", "") for m in data.get("data", []) if isinstance(m, dict)]
                for pat in prefs:
                    models += [i for i in ids if re.search(pat, i) and i not in models]
            except urllib.error.HTTPError as e:
                self.note(name, "(list models)", False, f"HTTP {e.code} {e.read().decode(errors='ignore')[:200]}")
                if e.code in (401, 403):
                    self.listed[name] = []
                    return None
            except Exception as e:
                self.note(name, "(list models)", False, str(e))
            forced = env(secret.replace("_API_KEY", "_MODEL"))
            self.listed[name] = ([forced] if forced else []) + [m for m in (models[:3] or defaults) if m != forced]
        for model in self.listed[name]:
            json_mode = as_json
            for _ in range(2):
                try:
                    log(f"   {name} {model}")
                    payload = {"model": model, "temperature": 0.85, "max_tokens": max_out,
                               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
                    if json_mode:
                        payload["response_format"] = {"type": "json_object"}
                    data = http_json(base + "/chat/completions", payload, headers=hdr)
                    text = data["choices"][0]["message"].get("content") or ""
                    if not text.strip():
                        raise ValueError("empty answer")
                    out = parse_json_loose(text) if as_json else text
                    if validate is not None and validate(out) is not True:
                        raise Rejected(str(validate(out)))
                    self.used.append(f"{name} {model}")
                    self.note(name, model, True)
                    return out
                except urllib.error.HTTPError as e:
                    body = e.read().decode(errors="ignore")[:400]
                    self.note(name, model, False, f"HTTP {e.code} {body}")
                    if e.code in (401, 403):
                        return None
                    if e.code == 400 and json_mode:
                        json_mode = False
                        continue
                    break
                except Exception as e:
                    self.note(name, model, False, str(e)[:300])
                    break
                finally:
                    self.sleep(self.switch)
        return None

    # -- public ---------------------------------------------------------------------------
    def ask(self, system: str, user: str, schema=None, example: str = "", search: bool = False, max_out: int = 16000,
            validate=None, quick: bool = False):
        """schema truthy = a JSON object is wanted. validate(answer) -> True or a short reason why it is not good enough.
        quick=True (small helper jobs like fact sheets): only 2 tries per model."""
        as_json = bool(schema)
        if as_json and example:
            user += f"\n\nReturn ONLY one JSON object shaped like this example:\n{example}"
        out = self.gemini_rounds(system, user, as_json, search, max_out, validate, quick) if self.key else None
        if out is None and not search:
            for name, secret, base, prefs, defaults in OPENAI_LIKE:
                out = self.openai_like(name, secret, base, prefs, defaults, system, user, as_json, min(max_out, 8000), validate)
                if out is not None:
                    break
        if as_json and out is not None and not isinstance(out, dict):
            out = {"items": out} if isinstance(out, list) else None
        return out
