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
Seasonal now (Dec–Jan): `new year affirmations` (best Short of W49, 1,365 views), `manifest 2027`, `new year manifestation`, `2027 goals`, `vision board 2027`.

Order updated 2026-12-07 (reports/2026-W49.md), by YouTube Shorts views since the Shorts feed picked us up on 1 Dec (median 939/Short).
Feelings everyone knows at a specific moment won (anxiety 1,287, self love 1,248, love 1,017, sleep 939); money (209, 221) and career (396) were the weakest — money only as a specific story/identity moment, not a list. Early signals: 1–3 Shorts per cluster.

| cluster | primary keywords | niche hashtags |
|---|---|---|
| anxiety / calm (new, W49 #2) | affirmations for anxiety, calm affirmations, overthinking affirmations, sunday scaries | #anxietyrelief #overthinking #calmmind |
| self-love / confidence | self love affirmations, people pleaser affirmations, confidence affirmations, mirror affirmations | #selflove #confidence #mirrorwork |
| love | love affirmations, self worth affirmations, manifest love | #loveaffirmations #selfworth #manifestlove |
| methods | 369 method, future self, scripting manifestation, 55x5 method, how to manifest, manifestation techniques | #369method #scripting #manifestationtips |
| sleep / night | sleep affirmations, night affirmations, affirmations before bed | #sleepaffirmations #nightroutine |
| affirmations (highest volume) | affirmations, daily affirmations, positive affirmations, affirmations that actually work | #affirmations #dailyaffirmations #positiveaffirmations |
| habits | 21 day challenge, morning routine affirmations, consistency | #21daychallenge #morningroutine |
| money (story only this week) | wealth mindset, money affirmations, abundance affirmations, manifest money | #moneyaffirmations #abundancemindset #manifestmoney |
| career | manifest dream job, career affirmations, affirmations for success | #careergoals #successmindset |
| law of attraction | law of attraction, manifestation for beginners, manifesting tips | #lawofattraction #manifestation #manifesting |
| app | manifestation app, affirmation app, AI affirmations | #manifestai #manifestationapp |

## 5. Check before posting
`python3 tools/seo_check.py daily/YYYY-MM-DD/<slot>/post.json` must print OK (it checks hashtag count, keyword placement,
title length/#shorts, description length). Fix and re-run until it passes.
post.json must include `"keyword"` and `"secondary_keywords"`.
