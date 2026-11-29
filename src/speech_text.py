"""
Speech text cleaning: makes a line easy for a voice to read correctly.

Bangla:
  * numbers, money, percentages and years are written out as words the way people say them
    ২৫,০০,০০০ টাকা -> পঁচিশ লাখ টাকা,  ১৯৭১ সালে -> উনিশশো একাত্তর সালে,  ৫০% -> পঞ্চাশ শতাংশ,  ৩.৫ -> তিন দশমিক পাঁচ
  * symbols the voice would spell out (&, %, ৳, /, emoji, quote marks, long ... chains) are replaced or removed
All languages: emoji and stage directions are removed, dashes and ellipses become natural pauses.
"""
from __future__ import annotations

import re

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
BN_0_99 = ("শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয় দশ এগারো বারো তেরো চৌদ্দ পনেরো ষোলো সতেরো আঠারো উনিশ বিশ "
           "একুশ বাইশ তেইশ চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আটাশ উনত্রিশ ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ পঁয়ত্রিশ ছত্রিশ "
           "সাঁইত্রিশ আটত্রিশ উনচল্লিশ চল্লিশ একচল্লিশ বিয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ ছেচল্লিশ সাতচল্লিশ আটচল্লিশ "
           "উনপঞ্চাশ পঞ্চাশ একান্ন বায়ান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন সাতান্ন আটান্ন উনষাট ষাট একষট্টি বাষট্টি তেষট্টি "
           "চৌষট্টি পঁয়ষট্টি ছেষট্টি সাতষট্টি আটষট্টি উনসত্তর সত্তর একাত্তর বাহাত্তর তিয়াত্তর চুয়াত্তর পঁচাত্তর ছিয়াত্তর সাতাত্তর "
           "আটাত্তর উনআশি আশি একাশি বিরাশি তিরাশি চুরাশি পঁচাশি ছিয়াশি সাতাশি আটাশি উননব্বই নব্বই একানব্বই বিরানব্বই তিরানব্বই "
           "চুরানব্বই পঁচানব্বই ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই").split()
assert len(BN_0_99) == 100
BN_HUNDREDS = {1: "একশো", 2: "দুইশো", 3: "তিনশো", 4: "চারশো", 5: "পাঁচশো", 6: "ছয়শো", 7: "সাতশো", 8: "আটশো", 9: "নয়শো"}
BULLET = re.compile(r"(^|(?<=[.!?।:;,\n]))\s*(?:[•●▪◦■□➤►✓✔✗✘☐☑\-–*]\s+|(?:step|ধাপ)\s*[\d০-৯]+\s*[:.)।-]\s*|[\d০-৯]{1,2}\s*[.)।:]\s+(?=[^\d\s০-৯]))", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0000FE0F]")


def bn_number(n: int) -> str:
    """Integer -> spoken Bangla (Indian grouping: হাজার, লাখ, কোটি)."""
    if n < 0:
        return "মাইনাস " + bn_number(-n)
    if n < 100:
        return BN_0_99[n]
    parts = []
    crore, n = divmod(n, 10_000_000)
    if crore:
        parts.append(bn_number(crore) + " কোটি")
    lakh, n = divmod(n, 100_000)
    if lakh:
        parts.append(BN_0_99[lakh] + " লাখ")
    thousand, n = divmod(n, 1000)
    if thousand:
        parts.append(BN_0_99[thousand] + " হাজার")
    hundred, n = divmod(n, 100)
    if hundred:
        parts.append(BN_HUNDREDS[hundred])
    if n:
        parts.append(BN_0_99[n])
    return " ".join(parts)


def bn_year(n: int) -> str:
    """1971 -> উনিশশো একাত্তর; 2025 -> দুই হাজার পঁচিশ."""
    if 1100 <= n <= 1999:
        hi, lo = divmod(n, 100)
        return BN_0_99[hi] + "শো" + (" " + BN_0_99[lo] if lo else "")
    return bn_number(n)


def _bn_num_token(m: re.Match) -> str:
    raw = m.group(0)
    after = m.string[m.end():m.end() + 12]
    s = raw.translate(BN_DIGITS).replace(",", "")
    if "." in s:
        a, b = s.split(".", 1)
        return bn_number(int(a or 0)) + " দশমিক " + " ".join(BN_0_99[int(d)] for d in b if d.isdigit())
    n = int(s)
    if len(s) == 4 and "," not in raw and re.match(r"\s*(সাল|সালে|সালের|খ্রি|শতাব্দ|এর|-এ)", after):
        return bn_year(n)
    if len(s) == 4 and "," not in raw and 1100 <= n <= 2099 and not re.match(r"\s*(টাকা|জন|টি|টা|কোটি|লাখ|হাজার|কিলো|মিটার)", after):
        return bn_year(n)
    return bn_number(n)


def strip_numbering(text: str) -> str:
    """'1. Keep it simple' -> 'Keep it simple'; '• point' -> 'point'. Used for list items on screen, so the voice never says
    'one, one, keep it simple' (the narration adds its own 'One, ...' / 'Step one ...')."""
    t = str(text or "").strip()
    for _ in range(2):
        t = re.sub(r"^\s*(?:[•●▪◦■□➤►✓✔✗✘☐☑\-–*]\s*|(?:step|ধাপ)\s*[\d০-৯]+\s*[:.)।-]?\s*|[\d০-৯]{1,2}\s*[.)।:-]\s*|\(?[a-e]\)\s+)", "", t, flags=re.I)
    return t.strip()


def clean(text: str, language: str = "") -> str:
    t = EMOJI.sub("", str(text or ""))
    lang0 = (language or "").lower()
    bn0 = lang0.startswith(("bangla", "bengali", "বাংলা")) or bool(re.search(r"[ঀ-৿]", t))
    # list numbers and bullets are for the eyes, not the ears: "One, 1. Keep it simple" -> "One, Keep it simple"
    t = BULLET.sub(lambda m: m.group(1) + " ", t)
    t = re.sub(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|first|second|third|fourth|fifth|"
               r"এক|দুই|তিন|চার|পাঁচ|ছয়|সাত|আট|নয়|দশ|প্রথম|দ্বিতীয়|তৃতীয়)([,:.।]?)\s+[\d০-৯]{1,2}\s*[.)।:]\s+", r"\1\2 ", t, flags=re.I)
    # "A vs B" is read as "v s" by most voices
    t = re.sub(r"(?i)(?<![A-Za-z])(?:vs\.?|v/s|v\.s\.)(?![A-Za-z])", " বনাম " if bn0 else " versus ", t)
    if not bn0:
        t = re.sub(r"(?i)\be\.g\.,?", "for example,", t)
        t = re.sub(r"(?i)\bi\.e\.,?", "that is,", t)
        t = re.sub(r"(?i)\betc\.", "and so on.", t)
        t = re.sub(r"\s&\s", " and ", t)
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]|\*[^*]*\*", " ", t)          # stage directions
    t = re.sub(r"[\"“”„«»]|(?<!\w)['‘’]|['‘’](?!\w)", "", t)        # quote marks (keep apostrophes inside words)
    t = re.sub(r"\.{4,}|…+", "...", t)
    t = re.sub(r"(\.\.\.\s*){2,}", "... ", t)
    t = re.sub(r"\s*[—–]\s*", ", ", t)
    lang = (language or "").lower()
    if lang.startswith(("bangla", "bengali", "বাংলা")) or re.search(r"[ঀ-৿]", t):
        t = t.replace("৳", " টাকা ").replace("Tk.", "টাকা").replace("Tk", "টাকা")
        t = re.sub(r"([০-৯\d][০-৯\d,]*(?:\.[০-৯\d]+)?)\s*%", r"\1 শতাংশ", t)
        t = t.replace("&", " এবং ").replace("/", " ")
        t = re.sub(r"[০-৯\d][০-৯\d,]*(?:\.[০-৯\d]+)?", _bn_num_token, t)
        t = re.sub(r"\s*\.\s*(?=[ঀ-৿])", "। ", t)           # an English full stop inside Bangla
        t = re.sub(r"!{2,}", "!", t)
        t = re.sub(r"\?{2,}", "?", t)
    t = re.sub(r"\s+([,।!?.])", r"\1", t)
    t = re.sub(r"([,।!?])(?=[^\s,।!?.])", r"\1 ", t)
    return re.sub(r"\s+", " ", t).strip(" ,")


if __name__ == "__main__":
    for x in ["জমিদারের কাছে পাওনা ২৫,০০,০০০ টাকা!", "১৯৭১ সালে যুদ্ধ শুরু হয়।", "আজ ২০২৫ সালের ৩ তারিখ।", "সুদ ১২.৫% — বেশি!!",
              "\"রাফি চুপ।\" (পাশ থেকে)", "He paid $500... in 1999.", "Logic vs. emotion. One, 1. Keep it simple. Two, 2) Be loud.",
              "• Requires effort vs Feels instant", "যুক্তি vs আবেগ। ১. সহজ রাখো।", "In 1999. 2 people came."]:
        print(x, "->", clean(x, "Bangla" if re.search(r"[ঀ-৿]", x) else "English"))
