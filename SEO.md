# SEO rules — every post

Search on both apps matches the words people type against your caption / title / description, the text on screen,
and what is spoken (both apps transcribe audio). So the keyword must appear in the words AND in the video.

## 1. Pick ONE primary keyword per post (from the bank below) + 1–2 secondary keywords
- Rotate clusters; don't use the same primary keyword two posts running. Log it in `log.json` as `"keyword"`.
- The hook may stay emotional, but the primary keyword must be SPOKEN in the first 2 beats and appear in on-screen text at least once
  (carousel: on slide 1 or 2).

## 2. Instagram caption (reels + carousels)
- First line (first ~125 chars, shown before "more"): contains the primary keyword, written as a natural sentence, not a list.
- Body: 1–2 secondary keywords used naturally. No keyword stuffing, no list of keywords.
- **Exactly 3–5 hashtags, never more** (Instagram capped posts/Reels at 5 in Dec 2025; more can suppress reach).
  Mix: 1 broad (#affirmations / #manifestation), 2–3 niche matching the topic (#moneyaffirmations, #369method …), 1 brand (#manifestai).
  Put them at the end of the caption, not in a comment.

## 3. YouTube Shorts
- Title: makes people curious first (most Shorts views come from the feed, not search), with the primary keyword in it,
  ideally near the start; ≤ 70 chars, ends with `#shorts`. e.g. `Money Affirmations Die by the 20th (Here's the Fix) #shorts`
- **Links in Shorts descriptions and comments are NOT clickable** (YouTube Help 13748639). Keep the URL in the
  description for desktop viewers, but the CTA spoken in the video is "link in bio / on our channel". If a ManifestAI
  walkthrough video exists on the channel, set it as the Short's Related video (owner sets this up once).
- Description: first sentence repeats the primary keyword; 120–250 words total in plain sentences explaining the idea;
  secondary keywords used naturally; app link; then 2–3 hashtags on the last line (#shorts #affirmations #manifestation).
- Tags: 5–10 — the primary + secondary keywords and close variants/misspellings ("manifest", "manifesting", "affirmation").
  Tags matter little; the title, description and spoken words matter most.

## 4. Keyword bank (refresh with research; seasonal first)
Seasonal now (Dec–Jan): `new year affirmations` (3 of the top 4 Shorts in W50: 1,027 · 805 in 1 day · W49 1,365), `vision board 2027` (new, 1,212), `manifest 2027`, `new year manifestation`, `2027 goals`, `winter solstice manifestation` (21 Dec only).

Order updated 2026-12-14 (reports/2026-W50.md), by YouTube Shorts views over W49 + W50 (W50 median 223/Short, W49 942).
Seasonal new year / vision board and the identity desire "lucky girl" won (1,059, best like rate). Feelings at a specific moment still work (anxiety 1,294, self love 1,252, love 1,018).
Weak in W50: confidence 87, future self 58, self worth 222, glow up 7, dream life 66 — use them only as secondary keywords. Money: 209–255 on YouTube but the best Instagram reel (rich era, 4 likes) — keep ≥2×/week as identity, never a list. Early signals: 1–4 Shorts per cluster.

| cluster | primary keywords | niche hashtags |
|---|---|---|
| new year / 2027 (seasonal, #1) | new year affirmations, manifest 2027, vision board 2027, new year manifestation, 2027 goals | #newyearaffirmations #manifest2027 #visionboard |
| lucky girl (new, W50 #2) | lucky girl affirmations, lucky girl syndrome, it's your sign (secondary: glow up affirmations, dream life affirmations) | #luckygirlsyndrome #luckygirl #itsyoursign |
| anxiety / calm | affirmations for anxiety, calm affirmations, overthinking affirmations | #anxietyrelief #overthinking #calmmind |
| self-love | self love affirmations, people pleaser affirmations, mirror affirmations (secondary: confidence, self worth) | #selflove #selfloveaffirmations #mirrorwork |
| love | love affirmations, manifest love | #loveaffirmations #manifestlove |
| methods | 369 method, scripting manifestation, 55x5 method, how to manifest (future self only as secondary) | #369method #scripting #manifestationtips |
| sleep / night | sleep affirmations, night affirmations, affirmations before bed | #sleepaffirmations #nightroutine |
| affirmations (highest volume) | affirmations, daily affirmations, positive affirmations, gratitude affirmations | #affirmations #dailyaffirmations #positiveaffirmations |
| money (identity / "rich era" only) | money affirmations, wealth mindset, abundance affirmations, rich era | #moneyaffirmations #abundancemindset #manifestmoney |
| habits | morning routine affirmations, 21 day challenge, consistency | #21daychallenge #morningroutine |
| career / confidence (weak, W49+W50) | manifest dream job, career affirmations, confidence affirmations | #careergoals #successmindset #confidence |
| law of attraction | law of attraction, manifestation for beginners, manifesting tips | #lawofattraction #manifestation #manifesting |
| app | manifestation app, affirmation app, AI affirmations | #manifestai #manifestationapp |

## 5. Check before posting
`python3 tools/seo_check.py daily/YYYY-MM-DD/<slot>/post.json` must print OK (it checks hashtag count, keyword placement,
title length/#shorts, description length). Fix and re-run until it passes.
post.json must include `"keyword"` and `"secondary_keywords"`.
