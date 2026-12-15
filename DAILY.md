# Daily ManifestAI content — runbook

## 🏆 MILLION-VIEW FORMATS — the reel FORMAT rotation (owner, 2026-12-15: "copy those format as it is")
Each format copies the structure of a YouTube Short with 1M+ views (checked 15 Dec 2026). Copy the STRUCTURE, length and
title shape exactly; the words, footage (Pexels) and voice (Kokoro af_bella, speed 1.08, bright true, two "queries" per
line) are ours. Never reupload their video, never use a celebrity's name, voice or clip, never copy their script word for
word. All the upbeat rules below still apply. Set `"format"` in script.json to the format id; `hook_check.py script`
checks each one. Log `"reel_format": "<id>"`.
**Rotation:** continue from the last reel's `reel_format` in log.json (both slots share one cycle, so reel-1 and reel-2
are never the same format on a day): `send_this` → `steps` → `one_idea` → `one_affirmation` → `affirmations` → repeat.
Example scripts that pass QC: `docs/format-samples/<id>.json`.

1. **`send_this`** — copies INAFISH "send this to that person!!😁" (6.3M views, 12 s) and "im Jane doe🫂" (7.3M, 15 s).
   10–18 s. Hook (≤ 10 words) = "Send this to the friend who …" (warm, specific, upbeat). 1–3 beats: one short, lovely
   message to that person (a compliment / "2027 is your year, together"). Last beat repeats "Send it now. Tag your person."
   No ManifestAI in the voice (caption only). Title: "send this to <person>!! <emoji> #shorts". Caption: one line + tag ask.
2. **`steps`** — copies EXTRACTS "The 7-Step Affirmation Routine That Actually Works" (7.8M, 344K likes, 59 s).
   30–60 s (aim 45–55 s with 6–7 steps). Hook = "The <N>-step <keyword> routine that …" (never "guaranteed").
   Each beat starts "Step 1: …" (≤ 18 words, a concrete, doable, happy action). ManifestAI may be the last step or in the
   CTA. Last beat: "Save this for tomorrow morning. … ManifestAI, link in bio." Title: "The <N>-Step <Keyword> Routine …".
3. **`one_idea`** — copies StikSpire "This is why your words become your reality" (5.1M, 17 s). 10–24 s.
   Hook starts "This is why …" / "This is how …". 2–4 beats explain ONE idea honestly (what you say shapes what you notice
   and act on — never "the universe will deliver"), last beat gives a line to say: "So say it out loud: …".
4. **`one_affirmation`** — copies "Say this POWERFUL affirmation" (Innertune, 2.0–2.5M, 38–53 s) and "Everything Works Out
   In My Favor! ONE AFFIRMATION" (2.2M). 12–45 s. script.json gets `"affirmation": "<one first-person line>"`.
   Hook = "Say this one affirmation …". The same line is said ≥ 3 times (normal → "slower now" → "once more, like you know
   it"), then "Save this and say it tonight." Title: "Say This ONE Affirmation <emoji> | <keyword>".
5. **`affirmations`** — the 5-line list (copies "Attract wealth | money affirmations", 2.0M, 57 s, and our own best
   "If you see this, it's your sign"): the existing shape in the next sections.
Not copyable with our setup (don't try): the magic-trick reel (9M), celebrity-voice reels, real-person-on-camera
(BK Shivani 2.9M) and affirmation songs (5.8–7.3M) — the owner may decide to add a face or an original song later.
The DAILY VIRAL CHECK below still runs every reel: use its winner for the TOPIC and title wording inside today's format.

## 🔥 DAILY VIRAL CHECK — do this FIRST in every reel run (owner, 2026-12-15)
Owner: "check in web daily and post what went viral". Each reel uses the TOPIC/title of something that went viral this
week, inside today's MILLION-VIEW FORMAT above (hook wording, list length, structure, CTA, on-screen text). Never reupload or copy someone else's video,
footage, voice or exact script: we make our own version with our own words, Pexels b-roll and Kokoro. All the
upbeat rules in the next section still apply (a viral reel that is sad, fear-based or promises results is skipped).
1. **YouTube (real numbers, via Zapier `youtube_make_api_get_request`):** GET `https://www.googleapis.com/youtube/v3/search`
   with `part=snippet, type=video, videoDuration=short, order=viewCount, publishedAfter=<today − 7 days>T00:00:00Z,
   maxResults=15, relevanceLanguage=en`, once each for q = `affirmations #shorts`, `manifestation #shorts`, and today's
   desire (e.g. `money affirmations`). Then GET `/youtube/v3/videos?part=statistics,snippet&id=<ids>` for view counts.
   Keep English, on-niche Shorts (drop prayers, zodiac, memes, other languages). Viral = ≥ 10,000 views in ≤ 7 days.
2. **Web (Instagram/TikTok trends):** 1–2 WebSearch calls (e.g. "viral affirmation reel this week", "manifestation
   trend TikTok December 2026"). Instagram view counts aren't available to us, so use these only for named trends/formats.
3. **Pick ONE winner** that fits the upbeat rules and isn't the shape we used in the last 2 reels. Write down what to
   copy: hook pattern, number of lines, how the list is shown, CTA, title wording. Use its title pattern for our
   YouTube title too (keyword still first).
4. **Log it:** add `"viral_ref": {"url", "title", "channel", "views", "days_old", "copied": "<what we copied>"}` to the
   reel's log.json entry, and name it in the owner summary ("Inspired by: <title>, <views> views in <n> days").
5. If nothing on-niche passes 10K views this week, fall back to our own best performer (the "If you see this, it's
   your sign" shape) and say so in the summary.
First check (15 Dec): "Life-Changing Affirmations 🔥" (CoachBSR) 213K views in 6 days; "12:12 Affirmations ✨" (CoachBSR)
44K in 3 days; "SAY THESE EVERY DAY IN DECEMBER ❄️ Short Gratitude Affirmations" (Wake Me Up) 18.6K, 828 likes, 100
comments in 5 days; "The Most Powerful Way To Start Your Morning 🙏" 10.9K in 5 days. Pattern: short title + one
emoji, a time hook (this month / 12:12 / morning), "say these every day".

## ⚠️ BOTH REELS: UPBEAT B-ROLL (owner, 2026-12-11) — overrides EVERYTHING below about format, tone, hooks and Asha
Why: the owner said the reels "feel depressed", "no one is watching", "even I'm not watching", and followers are unfollowing
(Instagram 109 → 104 in a week). Almost every hook since November opened on failure ("Rejected again", "You quit on day 4",
"Broke by the 20th", "Left on read", "Do you feel behind again?"). The cartoon was retired the same day. The owner approved
the upbeat style below and the first one posted: `daily/2026-12-11/reel-3/` (money affirmations, "rich era").
- **Tone: hopeful, happy, aspirational, high energy.** Never open on pain, failure, loneliness, money stress, "you're doing it
  wrong", "again", or a sad moment. No Asha stories, no lecturing. The older "drop them into the painful moment" hook advice
  in §3 and the "stakes" rule NO LONGER APPLY. Every line should feel good to hear.
- **Hooks (≤ 10 words), e.g.:** "This is your sign: 2027 is your year." · "Say this if you're ready for your rich era." ·
  "Want to feel like the luckiest girl you know?" · "Your glow-up era starts tonight." Keyword spoken in the hook or line 2.
- **Shape (`"format": "affirmations"`):** hook → "Five <keyword>. Say them out loud, like you already believe them." →
  five first-person lines, each STARTING with "I" (checker requires it), ≤ 12 words, upbeat identity/feeling lines →
  CTA naming ManifestAI + save/send ("Save this and say it every morning. Want yours personalised? ManifestAI, link in bio.").
  25–32 s. No promises of results from the account ("this WILL make you rich"); first-person affirmations are fine.
- **Build with `tools/build_story.py`** (not build_toon.py). Reel-level `"voice": "af_bella"`, `"speed": 1.08`, `"bright": true`.
  Every line uses `"queries": [two searches]` so the picture changes every ~1.5 s. Queries describe what is VISIBLE and
  BRIGHT: smiling/laughing women, friends, sunshine, travel, pools, celebrations, getting ready, cafés. Avoid night, beds,
  sleeping, dark rooms, backs of heads, silhouettes, empty landscapes, hands-only shots.
  Example script: `daily/2026-12-11/reel-3/script.json`. Needs `PEXELS_API_KEY` in the env (never commit it).
- **Look at the build:** `ffmpeg -i <mp4> -vf "fps=16/<dur>,scale=216:384,tile=8x2" -frames:v 1 _build/contact16.jpg`, then
  view it. Every frame bright, a happy face where possible, hook frame shows a face, picture fits the line. To fix one clip,
  change that query in script.json and rebuild (the builder re-fetches only changed queries). Expect 1–3 fix rounds.
- Rotate the desire daily (never the same two days or within the same day): money / rich era, lucky girl, new year 2027,
  glow-up / confidence, self-love, love, dream job / success, travel / dream life, health & energy, gratitude.
- Caption: keyword in the first line, the 5 lines listed, save + send line, 3–5 hashtags. QC unchanged: `hook_check.py script`
  (SCRIPT OK) + `seo_check.py` (SEO OK). Log `"format": "b-roll upbeat (build_story + Kokoro af_bella)"`, `clips` from clips.json.
- **Pre-built b-roll reel:** if `daily/YYYY-MM-DD/<slot>/` already holds a built `.mp4` + `script.json` + `post.json`
  (made in a live session with the owner), do NOT write a new reel: re-run `hook_check.py script` and `seo_check.py`,
  and if both pass publish it as-is with its `post.json`. Planned: `2026-12-13/reel-1` (new year "sign" format) is pre-built,
  so no other reel on 2026-12-12/13 should use the new year desire.
- **What's working now (YouTube search, 12 Dec 2026, views vs the channel's own average):** "IF YOU SEE THIS, IT'S YOUR
  SIGN" (faceless, 13K-sub channel, 292K views, ~37x its average, 16.6K comments) · "3 POWERFUL manifestation
  affirmations" (one woman on camera, 27K subs, 686K views, ~27x) · "Short positive affirmations, REPEAT DAILY"
  (presenter, 264K, ~4x). Pattern: speak to "you" as a sign/message, a number, one face where possible, send-to-a-friend
  CTA, end by echoing the hook ("This was your sign"). Rotate these shapes; keep every line upbeat.
- Do NOT suggest trending sounds or songs to the owner (owner, 2026-12-12: "it doesn't work"). Voice-only reels are fine.

**AUDIENCE: everyone worldwide, not only India (owner, 2026-12-02). See the Audience line below.**

## What's working (updated 2026-12-14)
From reports/2026-W50.md. YouTube Shorts median fell to 223 views (W49: 942); ~95% of views are US. Instagram: 11 likes on 22 posts, followers 104. Early signals, 1–5 reels per group. The upbeat b-roll rule above still applies; these notes are how to make it work.
- **Repeat the "If you see this…, it's your sign" shape.** It is the only upbeat b-roll reel YouTube pushed (805 views in day 1, 15 likes, a real fan). The other b-roll reels got 5–66 views: avoid "Want to…?" / "Do you feel…?" question hooks.
- **Hook = keyword + time marker + "sign"**, e.g. "If you see this before 2027…", "…with 16 days left in 2026", "…this week, your lucky girl era starts." End by echoing it: "This was your sign."
- **Frame 1 must be a smiling face close-up**, plus on-screen text of the hook from frame 1 (the glow-up reel opened on generic footage and held 16%).
- **Topics that win:** new year / 2027 (3 of the top 4), vision board 2027 (1,212), lucky girl (1,059, best like rate). Use them in ≥5 of the 14 reels this week. Weak: glow up, dream life, confidence, future self, self worth (7–222) — secondary keywords only.
- **Money:** weak on YouTube (209–255) but the "rich era" b-roll was the best Instagram reel (4 likes). Keep ≥2×/week as identity, and upload it to YouTube too.
- **Post every reel to both Instagram and YouTube**, and post every slot (10 Dec reel-1 never went out; 11 Dec reel-3 skipped YouTube).
- Keep reel-1 at ~00:40 UTC (US evening): all four ~1,000-view Shorts went out then.
- Carousels: 5 of 7 got 0 likes. Only list versions of this week's winning topics (new year, vision board, lucky girl). Long-form: 12 sessions, ~17 views — unchanged until the owner decides (see report §6).

## ⏸ FORMAT E `asha_bedtime` — ON HOLD (owner did not like the sample on 2026-12-04; do NOT use it until a new direction is agreed)
Why: four months, no viral reel. Our reels hold people ~5 s (IG avg watch 5 s of 30). The owner's reference reel
(@hothighpriestess × the app "Stella", ~9.9M views, 129K likes, 118K sends, 197K saves) is a plain affirmation list said
slowly to camera, with the app shown only at the end. Our 2026-12-03 reel had nearly the same words; what was wrong was
the delivery (scene cuts every 3 s, fast voice, whooshes, app pitched in line 3, lecturing "you're doing it wrong").
Owner's decision: keep **Asha only** (no real person, no AI avatar), but copy that reel's structure:
1. **Hook (0–3 s):** a question naming the desire, said like a friend: "What's the fastest way to become the luckiest girl you know?"
2. **"Say these … every night, and notice what changes."** (primary keyword spoken here; never "watch what happens to your bank account")
3–7. **Five affirmations**, one per shot, each a `card` ("1 / 5"…), first person, warm, ≤ 12 words, things a person would
   love to believe about herself. Identity and feeling, not budgeting tips.
8. **App shot = REAL footage:** `"video": "docs/app-footage/affirmation_cards_money_1080.mp4"` (or a newer recording there),
   `"cap_y": 1730`, line: "Want to fall asleep listening to these? They're on ManifestAI. Save this for tonight."
toon.json: `"format": "affirmations"`, `"motion": "calm"`, `"whoosh": false`, `"speed": 0.95`, ONE scene for shots 1–7
(`room_night` + `pajamas` for bedtime; `room_morning` for morning sets), moods `calm`/`happy`, poses `namaste`/`down`.
Worked example (passes QC): `daily/2026-12-05/reel-1/`. QC as format B (`hook_check.py script`, `seo_check.py`), 20–40 s.
Rotate the desire daily, never the same two days running: lucky girl / good news, money & millionaire mindset, love
("someone obsessed with you" → self-worth), confidence / becoming her, sleep & calm, self-love, 2027 / new year.
**Comment CTA:** once the owner confirms a ManyChat (or Instagram auto-reply) flow is live for a keyword, end the line with
"Comment <WORD> and I'll send it to you" (this real keyword→DM is allowed; bare "comment YES" bait still isn't). Until then: "link in bio".
**How to write (the owner said the scripts weren't nice):** sound like a confident, warm friend talking to "you", never a
teacher correcting "you". No stuffed numbers/"day 4" details, no fake-specific stories, no app before the last shot,
no promises of money/results. Read it aloud: if it wouldn't feel good to hear at 11 PM in bed, rewrite it.
Judge each reel on IG average watch time (target > 50% of length), saves and sends, not likes. After 2026-12-18, compare
with the older formats in reports/ and ask the owner which to keep.

## ⚠️ REEL FORMATS (owner, 2026-12-02): rotate THREE formats, one per day
Rotate in this order, continuing from the last reel's `reel_format` in log.json (entries without it were `story`):
**`story_affirmations` → `affirmations` → `story` → `story_affirmations` → …** Log `"reel_format"` on every reel.
Never the same topic two days running, whatever the format.

### A. `story_affirmations` (the owner's idea: hook → story → "so I said these affirmations" → affirmations → CTA)
Narrated in FIRST PERSON as Asha ("I"). Working example: `docs/example-story-affirmations-toon.json`. 9 shots, 30–40 s:
1. Hook = the first line of her story, with a specific detail (day, number, time): "Broke by the 20th. Every single month, again."
   Must score ≥ 75 on `hook_check.py hooks` (same as story reels).
2. One story beat that makes it worse, with the turn: "But I kept saying money affirmations like 'I am a money magnet.'"
   (primary keyword spoken here).
3. "So I typed my real goal into ManifestAI." (`app` type screen)
4. "It wrote three affirmations about my life. I said them every morning:" (`app` anchor screen)
5–7. Three affirmations, one per shot, each a `card` prop ("1 / 3"…"3 / 3"), first person, specific to her goal.
8. The payoff: what SHE did and what changed ("Next payday? My savings are still there. I moved them myself."). Her action,
   never "the affirmations made money appear".
9. CTA naming ManifestAI ("Want affirmations written for your life? Download ManifestAI. Link in bio.").
QC: `hook_check.py script` detects `"format": "story_affirmations"` (needs `story.moment`, 3 consecutive card shots
starting at shot 3–5, ManifestAI before the cards, hook ≤ 3.5 s, 25–45 s).

### B. `affirmations` (pure list)
Built with `tools/build_toon.py` using `"format": "affirmations"` in toon.json. Template the owner gave (copy its shape exactly;
full working toon.json in `docs/example-affirmations-toon.json`):
1. **HOOK (0–3 s)** — a direct question naming the desire: "Do you want to manifest millions and attract financial abundance?"
2. **REPEAT (3–5 s)** — "Repeat these 5 affirmations for the next 7 days!"
3. **5 AFFIRMATIONS (5–25 s)** — five first-person, present-tense lines, ≤ 14 words each, e.g. "I am a magnet for money,
   wealth and abundance." / "Millions are possible for me, and I believe in my potential." / "I attract opportunities that
   help me grow financially." / "I am worthy of living a life of financial freedom." / "Every day, I am becoming more
   confident, successful and abundant." Each one is on screen as a `card` prop (label "1 / 5" … "5 / 5") so it can be read
   and screenshotted, and narrated.
4. **CTA (last shot)** — "Stop just dreaming about X. Start building your daily Y mindset. Download ManifestAI and make your
   manifestation journey personal!" (`scene: phone`, `app` type screen with the goal typed in).
- Topic rotates daily, never the same two days running (check log.json `keyword`): money/abundance, self-love/confidence,
  love, career/dream job, health/glow-up, sleep/calm, new year 2027, gratitude, exams/students. Keep it universal (worldwide audience).
- One shot per line, a new scene per affirmation (≥ 5 different scenes), one reel-level outfit that fits the topic.
- Hooks: write ≥ 5 options in hooks.txt in the owner's style (a "Do you want to…?" question, or "Repeat this if…"),
  pick the clearest. The 75-point hook score is NOT required for this format.
- Still not allowed (ASCI/CCPA, MARKETING.md §5): the account itself promising results ("this WILL make you rich",
  "guaranteed", "in 7 days you'll get…"). First-person affirmations ("I am a magnet for money") are fine.
- QC: `python3 tools/hook_check.py script .../script.json` (auto-detects the format: 7 beats, first-person affirmations,
  CTA names ManifestAI, hook ≤ 4.5 s, 20–40 s) and `seo_check.py` (primary keyword spoken in the hook or first 2 beats,
  e.g. "money affirmations", "abundance", "self love affirmations"). Then build → look at contact.jpg → publish as before.
- Caption: keyword in the first line, the 5 affirmations listed, "Save this and repeat it for 7 days", 3–5 hashtags.
- The story-reel rules below (§3 story spine, turn by beat 2, payoff by 60%) don't apply to format B.

### C. `story` (Asha story reel, as before)
Follow §3 below and TOON.md exactly (story spine, app as the turning point, 20–30 s). Example: `docs/example-story-toon.json`.

## What's working (owner approved, 2026-12-06) — READ FIRST, overrides older notes below where they differ
Data: reports/competitors-2026-12-06.md (our YouTube Shorts + @hothighpriestess, the Stella app's creator, via Instaloader).
- **Specific story beats generic list.** Our YouTube Shorts: "6 plans, zero nos" story 1,249 views, love story 1,016,
  369 tips 1,035, but the generic "manifest millions" money list only 220. Instagram is stuck at ~20–30 views, 0–3 likes.
- **Strongest niche topic = money / becoming a millionaire as an IDENTITY.** Her 199K-like reel: "What affirmations did you
  use to manifest millions?". Do money as who she is becoming (how a millionaire thinks, talks, spends a Tuesday), never
  "this will make you rich". Use it at least twice a week.
- **New angle to rotate in: "act as if" / LARP your future self** (her 123K-like reel, caption "LARP LARP LARP"). Asha story:
  she spends one day living like the woman she wants to be (how she walks in, what she orders, what she says no to) → the
  line ManifestAI wrote her → her own small action. Hook drops into that day ("Today I'm acting like I already have it.").
- **Hits are rare even at 1.5M followers (3 in 80 posts).** When one of ours beats the others by 2x+, remake it within 3 days
  with a new moment (same structure, new story). Check log.json + YouTube views for our best before choosing the topic.
- **Captions short.** Her biggest reels have one-word captions; the video does the work. Instagram caption = keyword sentence
  (SEO.md first line) + at most 2 short lines + the send/save line + 3–5 hashtags. No long explanations, no listing the script.
- **Comment keyword = her biggest comment driver** ("Comment LUCKY" → 914 comments on 11K likes, ~8x her normal rate).
  Still ONLY once the owner confirms a ManyChat / auto-DM flow is live (rule in format E above). Until then: send/save CTAs.

### Standing rules (moved from the 2026-11-30 section, still valid)
- Read MARKETING.md first. Instagram's top signal for non-followers is sends per reach: every reel needs a moment people send to a friend.
- Asha is a recurring character with a life people follow; prefer story arcs that can continue.
- Two reels a day since 2026-12-06 (owner), each with a different topic, hook family and CTA. Never post the carousel within 30 min of a reel; keep it at ~11 PM IST.
- Shorts description links are NOT clickable; see SEO.md §3.

**Posting times since 2026-12-03 (worldwide audience): reel-1 ~6:30 AM IST, long-form YouTube session ~6:30 PM IST (LONGFORM.md), reel-2 ~7:30 PM IST, carousel ~11 PM IST.**
Each post is made by its own scheduled run. Every run is told its SLOT:

| slot | goes live (IST) | what | where | folder |
|---|---|---|---|---|
| `reel-1` | ~6:30 AM IST (= 8 PM New York, 5 PM LA, prev. day) | cartoon reel (see TOON.md) | Instagram Reels + YouTube Shorts | `daily/YYYY-MM-DD/reel-1/` |
| `carousel` | ~11:00 PM IST (= 12:30 PM New York, 5:30 PM London) | 6–10 slide carousel | Instagram only | `daily/YYYY-MM-DD/carousel/` |
| `reel-2` | ~7:30 PM IST | cartoon reel, different angle from reel-1 (resumed 2026-12-06, owner) | Instagram Reels + YouTube Shorts | `daily/YYYY-MM-DD/reel-2/` |

**Audience: EVERYONE, worldwide (owner, 2026-12-02), not India-first.** Write in simple, neutral English anyone can follow (US, UK, India, Philippines, Nigeria, Canada, Australia…). Use universal situations (payday, rent, savings, a job interview, exams, a breakup, family, Monday mornings) and no country-specific money, slang or places: no ₹/lakh/crore, no "Mummy", no Bengaluru/Mumbai. If a number helps, use a plain one ("200 in savings", "day 4", "10 AM") without a currency symbol. Asha stays our character.

Instagram account: @try_manifestation, page id 17841438571126703 ("ManifestAI | Manifestation App" — never the personal account).
If `log.json` already has an entry with today's date AND this slot, stop: it is already posted.
**Pre-built reel (owner, 2026-12-03):** if `daily/YYYY-MM-DD/<slot>/` already holds a built `.mp4` + `toon.json` + `post.json`
(made in a live session with the owner), do NOT write a new reel. Re-run `hook_check.py script` and `seo_check.py` on it; if both
pass, publish it as-is (§5) with the captions/titles/tags from its `post.json`, and log `reel_format` and `goal` from its `toon.json`.
Only if QC fails, write a new one as usual.
**Format D `tips` (owner's framework, 2026-12-03):** HOOK → VALUE (the mistake, make them feel understood) → SOLUTION (steps or a
before→after example on labelled `card`s, on screen by ~60%) → ONE CTA matching `"goal"` in toon.json (saves | shares | comments |
leads; app named in the spoken CTA only when goal = leads). 15–32 s. Checker: `hook_check.py script` (detects `"format": "tips"`).
Example: `daily/2026-12-04/reel-2/` (369 method mistake, goal saves).
Variety rule: read today's and yesterday's log entries first. Never reuse a hook family, topic or CTA from the last 3 posts.
Reel 2 must differ from reel 1 in angle (e.g. reel 1 = generic-affirmation problem, reel 2 = a specific goal like a job, money, confidence, consistency/day-4 quitting, a 55x5 / scripting / future-self technique done properly).
The carousel should be save- and send-worthy: a list, a framework, a before→after rewrite, a "5 X that…". Slide 1 is a
curiosity hook, every slide moves the story on, and the app appears around slide 4–6 as the tool that makes it easy,
**never on the first or last slide** (the last slide is the save/send line).
Style (since 2026-11-30, the owner's choice): **both reels are cartoon reels** — our own character Asha in drawn scenes,
one scene/prop per line that acts the line out, a ≤ 6-word title on screen during the hook, big word-by-word pop captions,
Kokoro `af_heart` narration reading every line, ~35–50 s. Read **TOON.md** before writing. `tools/build_story.py` (Pexels
story-voice) is kept only as a fallback if `build_toon.py` itself breaks; say so in the report if you had to use it.

## 0. Setup (fresh machine)
```
pip install --break-system-packages -q kokoro-onnx soundfile
git config user.name "ManifestAI reels bot"; git config user.email "reels-bot@users.noreply.github.com"
```
`tools/build_toon.py` installs pycairo + the Luckiest Guy font itself if missing, and reuses build_story.py's Kokoro
download (GitHub releases, first run). Reels don't need Pexels any more (the carousel and blog still do).

## 1. Learn from what already ran
- Read `log.json` (every past post, its hook, format, CTA, clips).
- Pull the last 7 Instagram posts (Zapier "Instagram for Business → New Media", account above): likes + comments per post.
- Pull YouTube stats for the logged `youtube_id`s (Zapier YouTube find_video / get_report) where available.
- Note which hook family / CTA / topic / keyword cluster did best. **Early on ignore raw views; compare against the account's own median.**
- Never repeat yesterday's CTA. Never reuse a Pexels clip id already in `log.json` (the builder enforces this).

## 2. Research (mandatory, web search, last 7 → 30 days first)
Several varied queries: Reels/Shorts ranking signals now; manifestation / affirmation / future-self formats trending;
what manifestation audiences complain about (Reddit, comments); saturated angles; one adjacent viral format worth adapting.
Honesty: you cannot see other accounts' view counts. Never state a view count, trend name or statistic you didn't verify.

## 3. Write — the first 3 seconds decide everything
- Write at least 8 hooks from DIFFERENT formulas into `daily/YYYY-MM-DD/<slot>/hooks.txt` and run
  `python3 tools/hook_check.py hooks daily/YYYY-MM-DD/<slot>/hooks.txt`. Use the top hook only if it scores ≥ 75.
  If none does, write a second round from different formulas (don't polish a weak one). Expect two rounds.
- Strong-hook formulas that work for this niche: name the exact thing they've been doing ("\"I am abundant\" for 3 weeks…");
  the day/moment they fail ("Day 4 is when you quit."); a cost in money/time ("Three years saving for a home you still can't picture…");
  contradiction of common advice ("Stop writing new affirmations."); the hidden reason ("Your brain is quietly rejecting…");
  best for retention: drop them INTO the moment of the story ("It's the 20th and you're broke again." scored 85).
  (Older India-specific examples below show the STRUCTURE only; write new ones for a worldwide audience.)
  Worked example that passes every check (31.9 s, 8 shots, app_turn 2, payoff 3; full toon.json in
  docs/example-story-toon.json): "Broke on the 20th, and you told Mummy 'all good'." → "Every night: 'I am a money
  magnet.' Nothing changes." → "But this time, you type what you really want into ManifestAI." [app type] → "And it
  writes a line about your life. Not someone else's." [app anchor = the aha] → "Five minutes each morning: breathe,
  say it, one small action." [app practice] → "Day 4, you want to quit. The coach gives you one tiny step." [app coach]
  → "Day 5, still going. On the 1st, 2000 rupees went to savings." [app done] → "Type your one sentence into
  ManifestAI. Link in bio."
- The hook must carry its own STAKES (what they lose / keep failing at) and a SPECIFIC detail (number, day, quoted line).
  Never open with "stop scrolling", "POV", "hey", "did you know". Never promise results.
- First 3 seconds: the hook is on screen from frame 0, readable with sound off (≤ 12 words; the builder centres it in the
  upper third), fully SPOKEN within ~3 s (the checker measures this from the real audio), over footage that is already
  moving and visually matches the claim (a person mid-action, not a slow landscape).
- **ManifestAI is the turning point of the story, not an ad at the end (owner, 2026-11-30).** A viewer must finish the
  reel knowing why they'd download it. Shape: her problem (hook + 1 beat) → she types her REAL goal into ManifestAI (by
  ~40%) → the app does things she couldn't do alone, each its own shot: writes HER line from that sentence, the 5-minute
  morning practice (7 steps), day-4 streak / AI coach when she'd normally quit, journal,
  21-day journey → the moment it paid off (her own action, never "the app made money appear") → CTA to try the app
  (alternate with a comment CTA no more than 1 in 3 reels). Story spine needs `app_turn` (shot index she opens the app).
- **The hook opens a STORY, not a lecture (owner's rule, 2026-11-30).** People only stay past the hook if it drops them
  into a story they need to see finish. So before writing hooks, write the story spine (toon.json `story`, see TOON.md):
  ONE moment in Asha's life (a day, a place, a number), what she wants, what it costs her if it fails again, and the
  question the hook leaves open. The hook is the FIRST LINE OF THAT STORY, said to the viewer ("It's the 20th. Your
  account is almost empty. Again."), never a general claim about affirmations that the rest of the reel then explains.
  Every beat after it continues the SAME story (same person, same day/goal, time moving forward), never switches to advice.
- **Retention (YouTube data, 2026-11-30): viewers stayed for the first ~5 s, then half were gone by 8 s and 80% by 14 s**,
  during beats 1–2, which re-explained the hook while the fix only came at 20–30 s. So, with timings:
  0–3 s hook (opens the loop) → 3–7 s beat 1 makes it worse INSIDE the story (new detail, never repeat the hook)
  → by beat 2 the turn ("But…", "The problem…", "It wasn't…") → by ~60% of the reel the payoff: SHOW what she does
  differently and the exact new line → app beat (1 line) → CTA (1 short line, ideally echoing the hook so a replay flows).
  Stop the moment the loop closes: nothing after the CTA. A new micro-question every ~5–7 s ("…and then the 21st came").
- Script = hook + 5–7 beats, each ONE short sentence (≤ 14 words, ~3 s). The picture changes every beat (new scene,
  mood or prop) so something moves every 2–3 s. **20–30 s total** (the checker fails anything over 32 s).
  Every line is narrated AND shown.
- The emotion must BE the app's argument: build the problem (generic affirmations aren't yours → you quit by day 2–4),
  and the app is the answer (ManifestAI writes your affirmations from the one sentence you type about your own goal).
- Each shot's `scene` + `mood` + `props` must SHOW the line (see TOON.md), not just decorate it.
- Brand facts only: personalised affirmations from one typed goal, 5-minute daily practice in 7 steps (breathe, intention, affirmation, visualise, write, gratitude, today's action),
  21-day journey, vision boards, sleep tracks, meditations, journal, habits & streaks, AI coach.
  Don't state app prices (they differ by country). Never claim affirmations cause money/jobs/houses.
  No fake testimonials, user counts, results or guarantees. No URL on screen ("link in bio").
- Write `daily/YYYY-MM-DD/<slot>/toon.json` (TOON.md; the builder generates `script.json` from it) and `daily/YYYY-MM-DD/<slot>/post.json`
  following **SEO.md** (`keyword`, `secondary_keywords`, `instagram_caption` with 3–5 hashtags, `youtube_title`, `youtube_description`, `youtube_tags`).
- Read SEO.md BEFORE writing the script: the primary keyword has to be spoken in the hook or first 2 beats and shown on screen.
- Run `python3 tools/seo_check.py daily/YYYY-MM-DD/<slot>/post.json daily/YYYY-MM-DD/<slot>/script.json` — must print SEO OK before posting.

## 4. Build + QC
```
python3 tools/build_toon.py daily/YYYY-MM-DD/<slot>/toon.json
```
Open `daily/YYYY-MM-DD/<slot>/_build_toon/contact.jpg` (one frame per shot) and LOOK at it: captions readable, props not
covering her face or the title, the scene/prop matches the line, hook frame works with sound off.
If a shot is wrong, change its scene/mood/pose/props in toon.json and rebuild.
Run `python3 tools/seo_check.py` with the generated `script.json` AFTER building.
ffprobe: 1080x1920, 30 fps, h264 + aac, 20–50 s.
Run `python3 tools/hook_check.py script daily/YYYY-MM-DD/<slot>/script.json` AFTER building (it reads the measured hook audio length) — must print SCRIPT OK.
Carousel: `python3 tools/hook_check.py carousel .../carousel.json` must print CAROUSEL OK (cover slide is the hook).
If QC fails twice, do NOT post — report instead.

## 5. Publish
1. Commit + push the day folder. Video URL = `https://raw.githubusercontent.com/vimanu9vr-create/manifestai-reels/<commit sha>/daily/YYYY-MM-DD/<slot>/<name>.mp4` — curl -I it, expect 200.
2. Instagram: Zapier `instagram_for_business_publish_video` with instagramPageId 17841438571126703, video URL, caption.
   If it returns "Video is still processing", wait 3 min, then check "New Media" — only retry if today's post is NOT there (no duplicates).
3. YouTube: Zapier `youtube_upload_video`, privacy_status public, made_for_kids false, notify_subscribers true, tags, default_language en.
4. Append to `log.json` (date, slot, keyword, type, folder, hook, format `"cartoon (build_toon + Kokoro af_heart)"`, cta, duration,
   instagram_media_id, youtube_id, `scenes` = the scene of each shot in order, `outfits` = the outfit of each shot, `clips: []`) and push.

## 5b. Carousel slot (instead of steps 4–5)
Write `daily/YYYY-MM-DD/carousel/carousel.json` (see header of `tools/build_carousel.py`): slide 1 = hook (≤8 words),
middle slides = one idea each (title ≤6 words + body ≤25 words), last slide = app CTA. No emoji in slide text (the font can't draw them; captions can have emoji).
`python3 tools/build_carousel.py daily/YYYY-MM-DD/carousel/carousel.json` → look at `_build/contact.jpg` (readable? photo fits the line?).
Commit, push, then Zapier `instagram_for_business_publish_photo_s` with `media` = list of raw.githubusercontent URLs (pinned to the commit SHA, in slide order) and the caption.
Carousel post.json needs `keyword`, `secondary_keywords`, `instagram_caption` (3–5 hashtags); run `python3 tools/seo_check.py .../carousel/post.json .../carousel/carousel.json` until SEO OK.
Log it with `"slot": "carousel"`, `"keyword"`, `"type": "carousel"`, and `"photos"` from clips.json (the builder avoids reusing photo ids).

## 6. Report
Send the user a short summary: hook, what yesterday's numbers suggested, links to both posts, anything that failed.
Never suggest adding trending sounds or songs (owner, 2026-12-12).
