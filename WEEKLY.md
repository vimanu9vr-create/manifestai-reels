# Weekly long-form YouTube session (10–12 min) — runbook

One guided affirmation session a week on YouTube (not Instagram). Folder: `weekly/YYYY-MM-DD/`.
Built with `tools/build_session.py` (16:9, Asha's scene on the left, the line in big type on the right, Kokoro `af_heart`
at 0.88 speed, a soft pad made in code, no third-party music). First one: `weekly/2026-12-02/` (morning affirmations 2027).

## 1. Pick the theme
Rotate, never repeat the last 3 sessions (check `log.json` entries with `"slot": "weekly"`). Evergreen search themes:
morning affirmations · sleep affirmations (night, calm, lie down; scenes room_night/terrace, `pajamas`) · money &
abundance affirmations · self-love / confidence · exam & study affirmations (students, `student` outfit, classroom/desk) ·
career / dream job · love & relationships · gratitude · anxiety & calm (non-medical) · new year / vision board (Dec–Jan).
Title shape: "10 Minute <Theme> Affirmations | <benefit>, <benefit> & <benefit>" (≤ 70 chars, keyword first).

## 2. Write `session.json` (copy `weekly/2026-12-02/session.json` and change the words)
- Welcome (4 lines) → Breathe (3 slow breaths, `hint` "Breathe in"/"Breathe out", 3–4 s pauses) → 3 parts × 12
  affirmations (`repeat_pause` 6) → Visualise (5–6 lines, 3–5 s pauses) → Close (save it, ManifestAI line, goodbye).
- Affirmations: first person, present tense, ≤ 14 words, believable, India-friendly (₹, exams, family) where it fits.
  No promises of results or cures (MARKETING.md §5); sleep/anxiety sessions say they are not medical advice in the description.
- Each part its own scene + mood; change outfit only when the scene changes. `thumb` = 2 words, `thumb_badge` "10 MIN".
- Target 10:00–12:00. If short, add affirmations (≈ 15 s each) rather than longer silences.

## 3. Build + QC
`python3 tools/build_session.py weekly/YYYY-MM-DD/session.json` (~3–4 min). Check: ffprobe 1920x1080 30 fps h264+aac,
600–720 s, file < 95 MB (GitHub raw limit 100 MB); look at `_build_session/contact.jpg` and the `_Thumb.jpg`
(text readable at phone size, her face friendly, nothing cut off).

## 4. Publish
`post.json`: `keyword`, `youtube_title`, `youtube_description` (keyword in sentence 1, 150–300 words, the chapters from
`chapters.txt` starting 0:00, ManifestAI line + link, 2–3 hashtags), `youtube_tags` (8–12).
Commit + push (never commit `_build_session/`), then Zapier YouTube "Upload Video": raw.githubusercontent URL pinned to the
commit SHA for `video` and `thumbnail`, privacy public, made_for_kids false, notify_subscribers true, language en.
Log in `log.json`: `{"date", "slot": "weekly", "type": "long-form", "keyword", "title", "duration", "youtube_id", "folder"}`.
Tell the owner the link and remind them (once) to set this session as the "Related video" on that week's Shorts in YouTube Studio.
