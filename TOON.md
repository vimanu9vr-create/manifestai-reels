# Cartoon reels — RETIRED for daily reels (owner, 2026-12-11)
**Daily reels are B-roll now (see the top of DAILY.md). Keep this file only for reference; don't build daily reels with build_toon.py.**

Both daily reels are cartoon reels built with `tools/build_toon.py`: our own character **Asha** (teal kurta, pink dupatta,
hair bun) in drawn scenes, Kokoro `af_heart` narration, and big 1–2 word captions that pop in time with the voice
(key words in yellow). Everything is drawn in code: no stock footage, no AI video, no cost, and never anyone else's characters.

## Formats (DAILY.md top): `story`, `affirmations`, `story_affirmations` (rotate daily)
For `story_affirmations` add `"format": "story_affirmations"` and a short `story` {moment, want}; see
`docs/example-story-affirmations-toon.json`. Its 3 affirmation shots use the same `card` prop as below.

### Affirmation-list reels
Add `"format": "affirmations"` (no `story` needed). Shots: hook question → "Repeat these 5 affirmations…" → 5 affirmations →
CTA. Each affirmation shot gets `{"type": "card", "label": "1 / 5", "text": "<the full affirmation>"}`: a plum card with a
yellow border in the upper third showing the whole line (optional `size`, default 64; `y`, default 190). Don't add a
second big prop to a card shot. Working example: `docs/example-affirmations-toon.json`.

## Creator-style bedtime reels (format E in DAILY.md, owner 2026-12-04)
Reel-level options: `"motion": "calm"` (one slow push-in over the whole reel, no zoom punch or pan at cuts), `"whoosh": false`
(no whoosh at cuts), `"speed"` (0.95 for calm), `"voice"` (Kokoro voice id, default `af_heart`).
Shot option `"video": "<repo-relative path to a 1080x1920 clip>"` shows real footage (looped) instead of the drawn scene;
props and captions still draw on top; `"cap_y"` sets the caption height (1730 for the app recording, so the caption sits
below the card text). Here the "≥ 4 scenes / something changes every 2–3 s" rules below do NOT apply: one calm scene is the point.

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
- `story` (required): the spine the hook opens, written BEFORE the hooks. `hook_check.py script` reads it from toon.json.
  ```json
  "story": {"moment": "20th of the month, 11 PM, Asha checks her account: almost nothing left",
            "want": "to stop running out before payday",
            "stakes": "same panic every month; borrows from her brother again",
            "loop": "what does she do differently on the 1st?",
            "payoff_shot": 4, "app_turn": 3}
  ```
  `payoff_shot` = index of the shot (hook = 0) where the loop is answered on screen (her new action + the exact new line).
  It must land by ~60% of the shots. The hook must contain a detail from `moment` (a number, day or quoted line).
- `shots`: shot 1 = hook, then 5–7 beats of ONE sentence each (≤ 14 words). 20–30 s total. Every line is narrated and
  captioned word by word. The shots tell ONE continuous story (same person, same goal, time moving forward); see DAILY.md §3.
- `emph`: words to colour yellow (numbers are yellow automatically). Pick 1–3 per line: the stakes word, the keyword.

## Vocabulary
| field | values |
|---|---|
| `scene` | `path` (outdoor dusk forest path: journeys, quitting, reflection) · `desk` (study desk: studying, writing, planning) · `room_night` (bedroom at night: skipping, overthinking, sleep) · `room_morning` (sunny room + yoga mat: routines, breathing, fresh start) · `office` (interview, salary, boss, career) · `balcony` (night city skyline: money, own home, big dreams) · `mirror` (bathroom mirror + sticky notes: mirror affirmations, self-talk, confidence) · `classroom` (chalkboard "EXAM 9 AM": exams, results, students) · `kitchen` (Indian home kitchen: family, parents, everyday life) · `cafe` (friends, dating, love, comparison, weekend) · `street` (city street + auto-rickshaw: commute, Mumbai/Bengaluru hustle, job hunt) · `park` (morning park + bench: walks, health, slow reflection) · `terrace` (sunset rooftop, water tank, clothes line: evening thoughts, family, goals for the year) · `phone` (app close-up, she waves from the corner) |
| `outfit` | `kurta_teal` · `kurta_mustard` · `kurta_maroon` · `office` (blazer, trousers, glasses) · `casual` (tee + jeans) · `student` (hoodie + jeans, glasses) · `pajamas` · `yoga` · `saree` · `festive` (lehenga). Set a reel-level `"outfit"` and override per shot with `"outfit"` when the story moves. Or a dict to recolour: `{"preset": "casual", "c1": [0.3, 0.6, 0.9], "hair": "open", "glasses": true}` (hair: bun · ponytail · braid · open) |
| `mood` | `happy` · `sad` · `tired` · `calm` (eyes closed) · `think` · `determined` · `surprised`; a list `[a, b]` switches halfway through the line |
| `pose` | `down` · `hold` (holds a notebook if a `notebook` prop is set) · `wave` · `phone` (small phone in hand) · `namaste` · `think` (hand on chin) |

Props (`props` list; x/y are optional pixel positions in the 1080×1920 frame):
- `calendar` — `text: ["DAY 1", "DAY 4"]`, `switch: 0.5` flips to the 2nd label at that fraction of the line (with a sparkle burst)
- `notebook` — held at chest with `pose: hold`
- `thought` — bubble with `text` (`\n` for 2 lines, ≤ 10 chars a line); `faded: true` crosses it out halfway (for "the generic affirmation")
- `icons` — `items` from `book` (EXAM), `rupee` (₹ jar: avoid for the worldwide audience; use `briefcase`/`book` or sparkles), `briefcase`; they pop in one by one
- `crossdays` — 7-day tracker: days 1–3 ticked, then ✗s appear (skipping / quitting)
- `rings` — glowing rings + orbiting stars around her (breathing, calm, the 5-minute practice)
- `sparkles` — twinkles over the scene (excitement, day 1)
- `zzz` — floating Z's (sleep, skipped nights)
- `phone_ui` — big ManifestAI app screen: `lines` (2–3 short lines of the personalised affirmation, ≤ 22 chars each), `streak` (a number of days). Use with `scene: phone`, normally the app beat.
- `app` — the REAL ManifestAI screens (same plum/blush colours, Playfair serif and copy as the app). Use with `scene: phone`, one screen per shot, 3–5 app shots per reel:
  - `{"type": "app", "screen": "type", "typed": "her goal in her own words"}` — Home: "Asha, what do you want to manifest?", the goal being typed, ↑ button, then "Writing these from your own words..."
  - `{"type": "app", "screen": "anchor", "line": "her personalised anchor line", "more": ["2-3 short extra affirmations"]}` — the "SAY THIS ONE" card (the aha moment: a line about HER life)
  - `{"type": "app", "screen": "practice", "days": 3}` — "Your daily practice · 5 minutes, 7 steps", streak, the 7 steps ticking off
  - `{"type": "app", "screen": "coach", "ask": "...", "reply": "...", "action": "..."}` — AI coach chat; every reply ends with ONE NEXT ACTION
  - `{"type": "app", "screen": "done", "days": 5, "action": "..."}` — "That's today done. 5 minutes, N days in a row." + "Still waiting on you"
  `phone_ui` is the old generic card: don't use it for new reels.
- `comment` — speech bubble with `text` (e.g. `"DAY ?"`, `"YOUR LINE?"`), for the last CTA beat

## Rules
- **Story first.** The picture must move the story forward every shot (new scene, mood switch or prop), so something
  changes every 2–3 s. Don't spend two shots on the same idea. The payoff shot shows her DOING the new thing.
- **Scene and outfit follow the script.** Dress her for where she is and what's happening: interview/salary → `office` in
  `office`; exam → `student` in `classroom`/`desk`; night, skipping, sleep → `pajamas` in `room_night`; breathing / morning
  routine → `yoga` in `room_morning`/`park`; family, parents, functions → `saree`/kurta in `kitchen`/`terrace`;
  Diwali/wedding/new year → `festive`; friends, love, weekend → `casual` in `cafe`/`street`.
  Change outfit only when the scene or the moment changes (same place = same clothes), at most 3 outfits per reel.
- Don't reuse yesterday's reel-level outfit or the other reel of the day's (check log.json `outfits`).
- Every shot must ACT OUT its line: the scene, mood and prop should show what is being said, readable with the sound off.
- Use at least 4 different scenes per reel. Don't open on the same scene as the other reel of the day (check log.json `scenes`).
- Don't put two big props in one shot (thought + icons, say). They overlap the title or her head.
- The app beat uses `scene: phone` + `phone_ui`, and its lines must be a believable, specific affirmation (no results claimed).
- Text in props: no emoji (the font can't draw them). Keep it ≤ 10 characters a line.
- Build: `python3 tools/build_toon.py daily/YYYY-MM-DD/<slot>/toon.json` (about 1½ min). It installs pycairo and the
  Luckiest Guy font by itself if they're missing. Open `_build_toon/contact.jpg` (one frame per shot) and LOOK:
  props not covering her face, captions readable, the scene fits the line. Fix `toon.json` and rebuild if not.
