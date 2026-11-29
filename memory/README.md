# Memory

The studio fills this folder by itself after every video and saves it in your repository.

* `characters.json` - every character ever used: name, other names (aliases), look and the voice they had in each
  language. When a name appears again (in your topic, your script or an AI plan) the character comes back with the
  same face, body and voice. You can edit it: rename someone, add an alias, change a voice, or add `"locked": true`
  so the studio never changes that character.
* `series/<name>.json` - one file per series: premise, main cast, home places, running jokes and a short summary +
  cliffhanger of every episode. Type the same series name in the form and the next episode continues the story.

* `assets.json` - objects, clothes and hats the studio designed itself because it had no drawing for them (for
  example "an old leather wallet" or "a legal notice"). Each design is reused in later videos. Delete an entry to have
  it designed again.

Placeholder names such as "Hero" or "Friend" are never remembered (an older version saved them by mistake; they are
removed automatically). Delete a file to make the studio forget it.
