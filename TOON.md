# Cartoon reels (reel-1 and reel-2)

Both daily reels are cartoon reels built with `tools/build_toon.py`: our own character **Asha** (teal kurta, pink dupatta,
hair bun) in drawn scenes, Kokoro `af_heart` narration, and big 1–2 word captions that pop in time with the voice
(key words in yellow). Everything is drawn in code: no stock footage, no AI video, no cost, and never anyone else's characters.

## toon.json
Write `daily/YYYY-MM-DD/<slot>/toon.json`. The builder renders it and also writes `script.json` + `clips.json`,
so `hook_check.py script` and `seo_check.py` work exactly as before.

```json
{
 "name": "ManifestAI_YYYY-MM-DD_reel-1",
 "title": "YOU QUIT ON\nDAY 4",
 "shots": [
  {"text": "hook line (shot 1 = the hook)", "scene": "path", "mood": ["happy", "tired"], "pose": "down",
   "props": [{"type": "calendar", "text": ["DAY 1", "DAY 4"], "switch": 0.5, "x": 900, "y": 560}], "emph": ["quit"]},
  {"text": "beat 1 ...", "scene": "desk", "mood": "tired", "pose": "hold", "props": [{"type": "notebook"}]}
 ]
}
```
- `title`: the hook boiled down to ≤ 6 words (use `\n` for a line break). It stays on screen during the whole hook, so the reel works with the sound off.
- `shots`: shot 1 = hook, then 5–8 beats. Every line is narrated and captioned word by word. Same writing rules as DAILY.md §3.
- `emph`: words to colour yellow (numbers are yellow automatically). Pick 1–3 per line: the stakes word, the keyword.

## Vocabulary
| field | values |
|---|---|
| `scene` | `path` (outdoor dusk forest path) · `desk` (study desk, desk in front of her) · `room_night` (bedroom at night, fairy lights) · `room_morning` (sunny room, yoga mat) · `office` (interview / career, city window, table in front) · `balcony` (night city skyline, money / home dreams) · `phone` (app close-up, she waves from the corner) |
| `mood` | `happy` · `sad` · `tired` · `calm` (eyes closed) · `think` · `determined` · `surprised`; a list `[a, b]` switches halfway through the line |
| `pose` | `down` · `hold` (holds a notebook if a `notebook` prop is set) · `wave` · `phone` (small phone in hand) · `namaste` · `think` (hand on chin) |

Props (`props` list; x/y are optional pixel positions in the 1080×1920 frame):
- `calendar` — `text: ["DAY 1", "DAY 4"]`, `switch: 0.5` flips to the 2nd label at that fraction of the line (with a sparkle burst)
- `notebook` — held at chest with `pose: hold`
- `thought` — bubble with `text` (`\n` for 2 lines, ≤ 10 chars a line); `faded: true` crosses it out halfway (for "the generic affirmation")
- `icons` — `items` from `book` (EXAM), `rupee` (₹ jar), `briefcase`; they pop in one by one
- `crossdays` — 7-day tracker: days 1–3 ticked, then ✗s appear (skipping / quitting)
- `rings` — glowing rings + orbiting stars around her (breathing, calm, the 5-minute practice)
- `sparkles` — twinkles over the scene (excitement, day 1)
- `zzz` — floating Z's (sleep, skipped nights)
- `phone_ui` — big ManifestAI app screen: `lines` (2–3 short lines of the personalised affirmation, ≤ 22 chars each), `streak` (a number of days). Use with `scene: phone`, normally the app beat.
- `comment` — speech bubble with `text` (e.g. `"DAY ?"`, `"YOUR LINE?"`), for the last CTA beat

## Rules
- Every shot must ACT OUT its line: the scene, mood and prop should show what is being said, readable with the sound off.
- Use at least 4 different scenes per reel. Don't open on the same scene as the other reel of the day (check log.json `scenes`).
- Don't put two big props in one shot (thought + icons, say). They overlap the title or her head.
- The app beat uses `scene: phone` + `phone_ui`, and its lines must be a believable, specific affirmation (no results claimed).
- Text in props: no emoji (the font can't draw them). Keep it ≤ 10 characters a line.
- Build: `python3 tools/build_toon.py daily/YYYY-MM-DD/<slot>/toon.json` (about 1½ min). It installs pycairo and the
  Luckiest Guy font by itself if they're missing. Open `_build_toon/contact.jpg` (one frame per shot) and LOOK:
  props not covering her face, captions readable, the scene fits the line. Fix `toon.json` and rebuild if not.
