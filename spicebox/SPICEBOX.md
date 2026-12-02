# SpiceBox daily reel agent: runbook

SpiceBox is an Indian smart-kitchen app still being built: it tracks what's at home (ration, masala dabba),
says what you can cook right now, plans the family's week (dal with rice, sabzi with roti, no repeats),
writes the shopping list, handles each family member's diet/allergies, and lets the household cook mark meals cooked.
Right now the only goal is to **grow Instagram + YouTube and fill the waitlist** to test demand.

- Waitlist: https://spicebox-waitlist-ai-finovaedge.vercel.app (signups in Supabase project `nbxfpfdijiiajdrfggon`, table `kitchen_waitlist`)
- Instagram: @spicebox.app (Business). YouTube: the SpiceBox channel (Shorts).
- Everything for SpiceBox lives in `spicebox/`. **Never touch ManifestAI files, log.json at the repo root, or its Zapier defaults.**

## Audience and voice
Indian households, mostly the person who decides meals (25–45, any gender), English with everyday Hindi food words
(dal, sabzi, jeera, haldi, kirana, dabba, tiffin). Warm, relatable, a little funny. One idea per reel.

## Hard rules
- No health, weight-loss or medical claims. No calorie numbers. No "doctor says". No fake stats, surveys or testimonials.
- Do not claim features the app doesn't have. Allowed: cook-from-what-you-have, weekly plan, shopping list, family diets/allergies, cook role, regional cuisines.
- Planned price: ₹199/month (a free version will exist). Only mention price if the reel is about pricing; never promise a launch date.
- The app is NOT launched. CTA is always the free early-access list ("link in bio" on Instagram, the link in the YouTube description).
- Never promise DMs (nobody answers them). Comment prompts must be answerable in a comment ("comment 1, 2 or 3").
- No emoji inside reel text or props (the fonts can't draw them). Emoji are fine in captions.
- Post once per platform per day. Never post twice: check spicebox/log.json for today first.

## Each run
1. Date = today in Asia/Kolkata. If `spicebox/log.json` has an entry with this date, stop quietly.
2. **Pick the reel.** Every reel is a **2D cartoon with Kokoro voice** (our own character Meera, mustard kurta + braid,
   in drawn Indian scenes; voice `af_heart`; big word-by-word captions). If `spicebox/queue/` has a folder, use the
   lowest-numbered one (toon.json, post.json and reel.mp4 are ready). Otherwise write a new one: take the next unused idea
   from `spicebox/PLAN.md` (check `log.json` hooks so you don't repeat), and write `spicebox/daily/YYYY-MM-DD/toon.json`
   + `post.json` in the same shape as `spicebox/docs/example-toon.json` and the queued/past folders.
   - toon.json follows the repo's `TOON.md` (read it: scenes, moods, poses, props, story rules), with these SpiceBox changes:
     `"name": "reel"`; character defaults to Meera (don't set ManifestAI outfits like kurta_teal); app shots use
     `{"type": "app", "screen": "cook" | "dabba" | "plan" | "shopping" | "cta"}` (see the header of
     `spicebox/tools/build_spicebox_toon.py`), never ManifestAI's screens or `phone_ui`; the LAST shot is always
     `scene: phone` + `screen: cta` + a line ending "Link in bio."; best scenes: kitchen, street (kirana/commute),
     terrace, room_night, cafe, desk, park, phone. 6–7 shots, each ONE sentence ≤ 14 words, 22–32 s total.
   - Thought bubbles: put them at `"x": 840, "y": 620` so they don't cover the title.
   - Build: `python3 spicebox/tools/build_spicebox_toon.py spicebox/daily/YYYY-MM-DD/toon.json` (about 1 min; needs
     `pip install --break-system-packages -q kokoro-onnx soundfile pycairo`; it downloads Kokoro and fonts itself).
     LOOK at `_build_toon/contact.jpg` (one frame per shot): nothing covering her face or the title, app text readable,
     scene fits the line. Fix and rebuild until clean. Never commit `_build_toon/`.
3. If you used a queue folder, `git mv` it to `spicebox/daily/YYYY-MM-DD/`. Commit + push (identity "ManifestAI reels bot" / reels-bot@users.noreply.github.com).
   Video URL = `https://raw.githubusercontent.com/vimanu9vr-create/manifestai-reels/<commit sha>/spicebox/daily/YYYY-MM-DD/reel.mp4`; `curl -sI` it, expect 200.
4. **Publish with Zapier, always passing the SpiceBox connection_id / account explicitly** (the defaults belong to ManifestAI):
   - Instagram: `instagram_for_business_publish_video`, connection_id = the value in `spicebox/accounts.json` `instagram.connection_id`,
     instagramPageId = `instagram.page_id`, video = URL, caption = post.json `instagram_caption`.
     "Still processing" → wait 3 min, check the account's newest media, retry once only if today's reel isn't there.
   - YouTube: `youtube_upload_video`, connection_id = `youtube.connection_id`, title/description/tags from post.json,
     privacy_status public, made_for_kids false, notify_subscribers true, default_language en.
   - If accounts.json has empty ids, or an id now points to a ManifestAI account, DO NOT post. Try to find the SpiceBox
     ones (list Zapier connections; Instagram page list must show SpiceBox; YouTube find_channel with that connection must show SpiceBox),
     save them to accounts.json and continue. If you can't find them, skip publishing and tell the owner exactly what to connect.
5. Append to `spicebox/log.json`: {date, hook, folder, instagram_media_id, youtube_id, published:[...], notes}. Push.
6. Waitlist check: `select count(*), count(*) filter (where created_at > now() - interval '1 day') from public.kitchen_waitlist`
   (Supabase project nbxfpfdijiiajdrfggon; exclude source 'test'). Read-only.
7. Send the owner a short summary (≤8 lines): today's hook, both links, waitlist total + last 24 h, anything that failed and the exact fix.
   On Mondays add one line: add a trending sound in the Instagram app to boost reach.
