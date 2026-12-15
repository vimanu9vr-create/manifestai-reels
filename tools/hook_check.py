#!/usr/bin/env python3
"""Hook scorer + first-3-seconds / retention check for ManifestAI reels and carousels.

  python3 tools/hook_check.py hooks daily/.../hooks.txt          # score candidate hooks (one per line), best first
  python3 tools/hook_check.py script daily/.../script.json        # check a reel script (+ hook audio length if built)
  python3 tools/hook_check.py carousel daily/.../carousel.json    # check a carousel's cover slide

Rubric (0-100), calibrated on this account's known hooks (see manifestai-hooks skill):
  claim-first 20 · stakes/cost 20 · specificity 20 · pattern-interrupt 15 · "you"-addressed 10 · length 15
Dealbreakers (score capped at 40): opens with "stop scrolling"/"POV"/"hey"/"did you know"/"in this video",
  a question with no stakes, or a promise of guaranteed results.
Script check also enforces the story rules (DAILY.md §3 / TOON.md): 20-30 s, 5-7 beats of <=14 words,
  beat 1 adds a new detail, turn by beat 2, a `story` spine whose payoff lands by ~60%.
A hook must score >= 75 to be used. Write more from different formulas instead of polishing a weak one.
"""
import json, os, re, sys

BANNED_OPENERS = ("stop scrolling", "pov", "hey", "did you know", "in this video", "today i", "welcome", "watch till")
GUARANTEE = ("guaranteed", "will make you rich", "100% works", "instantly manifest", "overnight")
STAKES = ("quit", "fail", "lie", "lying", "broke", "wrong", "never", "waste", "lose", "losing", "stuck", "again",
          "every time", "nobody", "no one", "won't", "doesn't", "don't", "isn't", "not working", "behind", "rejecting",
          "ignored", "starting over", "restart", "numb", "fake", "forget", "gave up", "give up", "said no", "lasted",
          "costs", "still", "only", "screenshot", "knows", "doesn't believe", "rejected")
INTERRUPT = ("stop", "not", "never", "wrong", "lie", "nobody", "no one", "actually", "secretly", "quietly", "the real",
             "unpopular", "truth", "worst", "mistake", "why your", "don't")
WEAK_START = ("so ", "and ", "but ", "i think", "maybe", "here are", "here's how", "let me", "want to", "do you want")
NUM = re.compile(r"(\d|₹|\bone\b|\btwo\b|\bthree\b|\bfour\b|\bfive\b|\bseven\b|\bten\b|\b21\b|monday|friday|sunday|morning|night|day \d|weeks?|days?|lakh|crore)", re.I)

def score(h):
    t = h.strip(); low = t.lower(); words = re.findall(r"[\w'₹]+", low); n = len(words)
    notes = []; s = 0
    # claim-first: starts with a statement, not filler / a soft question
    if not low.startswith(WEAK_START) and not low.endswith("?"): s += 20
    elif low.endswith("?") and any(k in low for k in STAKES): s += 12; notes.append("question hook (ok only with stakes)")
    else: notes.append("not claim-first")
    st = sum(k in low for k in STAKES)
    s += 20 if st >= 2 else 13 if st == 1 else 0
    if st == 0: notes.append("no stakes/cost in the hook")
    sp = len(NUM.findall(low)) + (1 if ('"' in t or "“" in t or re.search(r"\bi am a?\b", low)) else 0)
    s += 20 if sp >= 2 else 14 if sp == 1 else 0
    if sp == 0: notes.append("no number/date/quote (specificity)")
    s += 15 if any(k in low for k in INTERRUPT) else 0
    s += 10 if re.search(r"\byou(r|'re|rs)?\b", low) else 0
    s += 15 if 5 <= n <= 12 else 8 if n <= 16 else 0
    if n > 12: notes.append(f"{n} words: too long to read in <2s (split: first clause on screen, rest = beat 1)")
    if low.startswith(BANNED_OPENERS): s = min(s, 40); notes.append("dealbreaker opener")
    if any(g in low for g in GUARANTEE): s = min(s, 40); notes.append("guarantee claim — not allowed")
    return min(100, s), notes

def hooks(path):
    hs = [l.strip() for l in open(path) if l.strip() and not l.startswith("#")]
    res = sorted(((score(h), h) for h in hs), key=lambda x: -x[0][0])
    for (sc, notes), h in res: print(f"{sc:5.1f}  {h}" + (f"   <- {'; '.join(notes)}" if notes else ""))
    best = res[0][0][0] if res else 0
    if len(hs) < 8: print(f"FAIL: only {len(hs)} hooks, write at least 8 from different formulas"); sys.exit(1)
    if best < 75: print("FAIL: best hook < 75 — write another round from different formulas"); sys.exit(1)
    print("HOOK OK")

def script_affirmations(path, s):
    """Affirmation-list reel (owner's format since 2026-12-02): hook -> "repeat these" -> 5 affirmations -> CTA."""
    errs = []; hook = s["hook"]["text"]; low = hook.lower(); beats = s["beats"]
    if len(hook.split()) > 12: errs.append(f"hook is {len(hook.split())} words (<=12, readable in ~2s)")
    if any(g in low for g in GUARANTEE): errs.append("hook promises a guaranteed result (not allowed)")
    if low.startswith(BANNED_OPENERS): errs.append("hook opens with a banned opener")
    if len(beats) != 7: errs.append(f"{len(beats)} beats: want 7 (repeat line + 5 affirmations + CTA)")
    else:
        if not re.search(r"repeat|say|read|write", beats[0]["text"].lower()): errs.append("beat 1 should tell them to repeat the affirmations")
        for i, b in enumerate(beats[1:6], 1):
            t = b["text"]; tl = t.lower()
            if len(t.split()) > 14: errs.append(f"affirmation {i} is {len(t.split())} words (<=14)")
            if not re.match(r"^(\d+\.\s*)?(i\b|i'm\b|my\b|every\b|today\b|money\b|millions\b|love\b|wealth\b|abundance\b)", tl): errs.append(f"affirmation {i} should be first person / present tense: {t!r}")
            if any(g in tl for g in GUARANTEE): errs.append(f"affirmation {i} promises a guaranteed result")
        last = beats[6]["text"].lower()
        if "manifestai" not in last.replace(" ", ""): errs.append("CTA must name ManifestAI")
        if not re.search(r"download|link in bio|try|type|comment|save|send", last): errs.append("CTA has no action")
    cj = os.path.join(os.path.dirname(path), "clips.json")
    if os.path.exists(cj):
        c = json.load(open(cj)); hs = c.get("hook_seconds"); d = c.get("duration", 0)
        if hs is not None and hs > 4.5: errs.append(f"hook takes {hs:.1f}s to say (<=4.5s)")
        if d and not 20 <= d <= 40: errs.append(f"duration {d}s (want 20-40s)")
    if errs: print("SCRIPT FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print("SCRIPT OK  (affirmations format)")

def script_story_affirmations(path, s, toon):
    """Hybrid reel (owner, 2026-12-02): hook -> short story -> "so I said these affirmations" -> 3 cards -> payoff -> CTA."""
    errs = []; hook = s["hook"]["text"]; beats = s["beats"]; shots = toon["shots"]
    sc, notes = score(hook)
    if sc < 75: errs.append(f"hook scores {sc} (<75): {'; '.join(notes)}")
    if len(hook.split()) > 12: errs.append(f"hook is {len(hook.split())} words (<=12)")
    if not 7 <= len(beats) <= 9: errs.append(f"{len(beats)} beats: want 7-9 (2-3 story, 3 affirmations, payoff, CTA)")
    for i, b in enumerate(beats, 1):
        if len(b["text"].split()) > 14: errs.append(f"beat {i} is {len(b['text'].split())} words (<=14)")
    cards = [i for i, sh in enumerate(shots) if any(p.get("type") == "card" for p in sh.get("props", []))]
    if len(cards) < 3: errs.append(f"only {len(cards)} affirmation card shots (want 3)")
    elif cards != list(range(cards[0], cards[0] + len(cards))): errs.append("affirmation cards must be consecutive shots")
    else:
        before = " ".join(sh["text"].lower() for sh in shots[1:cards[0]])
        if "manifestai" not in before: errs.append("ManifestAI must enter the story before the affirmations (she types her goal)")
        if not 3 <= cards[0] <= 5: errs.append(f"affirmations start at shot {cards[0]}: want shot 3-5 (story first, but short)")
        for i in cards:
            t = shots[i]["text"].lower()
            if any(g in t for g in GUARANTEE): errs.append(f"affirmation at shot {i} promises a guaranteed result")
    if "manifestai" not in beats[-1]["text"].lower(): errs.append("CTA must name ManifestAI")
    if not re.search(r"download|link in bio|try|type|comment|save|send", beats[-1]["text"].lower()): errs.append("CTA has no action")
    if not (toon.get("story") or {}).get("moment"): errs.append("story.moment missing (the one moment the hook drops us into)")
    cj = os.path.join(os.path.dirname(path), "clips.json")
    if os.path.exists(cj):
        c = json.load(open(cj)); hs = c.get("hook_seconds"); d = c.get("duration", 0)
        if hs is not None and hs > 3.5: errs.append(f"hook takes {hs:.1f}s to say (<=3.5s)")
        if d and not 25 <= d <= 45: errs.append(f"duration {d}s (want 25-45s)")
    if errs: print("SCRIPT FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print(f"SCRIPT OK  hook={sc} (story_affirmations format)")

GOAL_CTA = {"saves": r"\bsave\b", "shares": r"\b(send|share|tag)\b", "comments": r"\b(comment|tell me|which|what's your|what is your)\b",
            "leads": r"manifestai|link in bio"}

def script_tips(path, s, toon):
    """Tips reel (owner's framework, 2026-12-03): HOOK -> VALUE (problem/mistake) -> SOLUTION (steps/example on cards) -> ONE CTA matching the reel's goal."""
    errs = []; hook = s["hook"]["text"]; low = hook.lower(); beats = s["beats"]
    sc, notes = score(hook)
    if sc < 75: errs.append(f"hook scores {sc} (<75): {'; '.join(notes)}")
    if len(hook.split()) > 12: errs.append(f"hook is {len(hook.split())} words (<=12)")
    if any(g in low for g in GUARANTEE): errs.append("hook promises a guaranteed result")
    if not 4 <= len(beats) <= 7: errs.append(f"{len(beats)} beats (want 4-7: value 1-2, solution 2-3, CTA 1)")
    for i, b in enumerate(beats, 1):
        if len(b["text"].split()) > 16: errs.append(f"beat {i} is {len(b['text'].split())} words (<=16)")
        if any(g in b["text"].lower() for g in GUARANTEE): errs.append(f"beat {i} promises a guaranteed result")
    goal = toon.get("goal")
    if goal not in GOAL_CTA: errs.append('toon.json needs "goal": saves | shares | comments | leads')
    else:
        last = beats[-1]["text"].lower()
        if not re.search(GOAL_CTA[goal], last): errs.append(f"last beat must be ONE CTA matching goal '{goal}'")
        if goal != "leads" and "manifestai" in last.replace(" ", ""): errs.append("goal isn't leads: keep the app out of the spoken CTA (caption only)")
    shots = toon.get("shots", [])
    first_card = next((i for i, sh in enumerate(shots) if any(p.get("type") == "card" and p.get("label") for p in sh.get("props", []))), None)
    if first_card is None or first_card > round(0.6 * len(shots)): errs.append("the solution must be on screen (a labelled card) by ~60% of the shots")
    cj = os.path.join(os.path.dirname(path), "clips.json")
    if os.path.exists(cj):
        c = json.load(open(cj)); hs = c.get("hook_seconds"); d = c.get("duration", 0)
        if hs is not None and hs > 3.2: errs.append(f"hook takes {hs:.1f}s to say (<=3s)")
        if d and not 15 <= d <= 32: errs.append(f"duration {d}s (want 15-32s)")
    if errs: print("SCRIPT FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print(f"SCRIPT OK  hook={sc} (tips format, goal={goal})")

# ---- Million-view formats (owner, 2026-12-15: "copy those format as it is"). See DAILY.md "MILLION-VIEW FORMATS".
def _dur_check(path, lo, hi, hook_max, errs):
    cj = os.path.join(os.path.dirname(path), "clips.json")
    if os.path.exists(cj):
        c = json.load(open(cj)); hs = c.get("hook_seconds"); d = c.get("duration", 0)
        if hs is not None and hs > hook_max: errs.append(f"hook takes {hs:.1f}s to say (<={hook_max}s)")
        if d and not lo <= d <= hi: errs.append(f"duration {d}s (want {lo}-{hi}s)")

def _common(s, errs, max_hook_words=12, max_beat_words=16):
    hook = s["hook"]["text"]; low = hook.lower()
    if len(hook.split()) > max_hook_words: errs.append(f"hook is {len(hook.split())} words (<={max_hook_words})")
    if low.startswith(BANNED_OPENERS): errs.append("hook opens with a banned opener")
    for i, b in enumerate([s["hook"]] + s["beats"]):
        t = b["text"].lower()
        if any(g in t for g in GUARANTEE): errs.append(f"line {i} promises a guaranteed result")
        if i and len(b["text"].split()) > max_beat_words: errs.append(f"beat {i} is {len(b['text'].split())} words (<={max_beat_words})")

def _done(errs, name):
    if errs: print("SCRIPT FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print(f"SCRIPT OK  ({name} format)")

def script_send_this(path, s):
    """INAFISH 'send this to that person!!' (6.3M, 12 s) / 'im Jane doe' (7.3M, 15 s): a tiny, warm message made to be SENT."""
    errs = []; _common(s, errs, 10, 14); beats = s["beats"]; hook = s["hook"]["text"].lower()
    if not re.search(r"\b(send|share|tag)\b", hook): errs.append("hook must say 'send this to…' (the whole point is the share)")
    if not 1 <= len(beats) <= 3: errs.append(f"{len(beats)} beats (want 1-3: it's a 12-18 s reel)")
    if beats and not re.search(r"\b(send|share|tag)\b", beats[-1]["text"].lower()): errs.append("last beat must repeat the send/tag ask")
    _dur_check(path, 9, 18, 3.6, errs); _done(errs, "send_this")

def script_steps(path, s):
    """EXTRACTS 'The 7-Step Affirmation Routine That Actually Works' (7.8M, 344K likes, 59 s): numbered how-to."""
    errs = []; _common(s, errs, 12, 18); beats = s["beats"]
    if not re.search(r"\d+[- ]step|\b(three|four|five|six|seven)[- ]step", s["hook"]["text"].lower()): errs.append("hook must name the number of steps ('The 5-step … routine')")
    steps = [b for b in beats if re.match(r"^step \d+", b["text"].lower())]
    if not 3 <= len(steps) <= 7: errs.append(f"{len(steps)} 'Step N:' beats (want 3-7, each starting 'Step 1:' …)")
    if not re.search(r"\b(save|send|share|comment|link in bio)\b", beats[-1]["text"].lower()): errs.append("last beat needs a save/send CTA")
    _dur_check(path, 28, 60, 4.0, errs); _done(errs, "steps")

def script_one_idea(path, s):
    """StikSpire 'This is why your words become your reality' (5.1M, 17 s): one idea, explained fast, ends on a line to say."""
    errs = []; _common(s, errs, 10, 16); beats = s["beats"]
    if not s["hook"]["text"].lower().startswith(("this is why", "here's why", "this is how", "the reason")): errs.append("hook must start 'This is why…' / 'This is how…'")
    if not 2 <= len(beats) <= 4: errs.append(f"{len(beats)} beats (want 2-4: a 14-22 s reel)")
    if not any(re.search(r"\b(say|tell yourself|repeat)\b", b["text"].lower()) for b in beats): errs.append("must end with a line for them to say ('So say: …')")
    _dur_check(path, 10, 24, 3.2, errs); _done(errs, "one_idea")

def script_one_affirmation(path, s):
    """'Say this POWERFUL affirmation' (Innertune 2.0-2.5M) / 'Everything Works Out In My Favor! ONE AFFIRMATION' (2.2M): one line, repeated."""
    errs = []; _common(s, errs, 12, 16); beats = s["beats"]
    if not re.search(r"\b(say|repeat)\b", s["hook"]["text"].lower()): errs.append("hook must tell them to say/repeat the affirmation")
    aff = s.get("affirmation", "").strip().lower().rstrip(".!")
    if not aff: errs.append('script.json needs "affirmation": the one line')
    else:
        reps = sum(aff in b["text"].lower() for b in beats)
        if reps < 3: errs.append(f"the affirmation is said {reps}x (want >=3, it's the whole reel)")
        if not re.match(r"^(i\b|i'm\b|my\b|everything\b|every\b|life\b)", aff): errs.append("the affirmation must be first person / present tense")
    if not re.search(r"\b(save|send|share|comment|link in bio)\b", beats[-1]["text"].lower()): errs.append("last beat needs a save/send CTA")
    _dur_check(path, 12, 45, 3.5, errs); _done(errs, "one_affirmation")

def script(path):
    s = json.load(open(path)); errs = []
    tj = os.path.join(os.path.dirname(path), "toon.json")
    toon = json.load(open(tj)) if os.path.exists(tj) else {}
    fmt = s.get("format") or toon.get("format")
    if fmt == "affirmations": return script_affirmations(path, s)
    if fmt == "story_affirmations": return script_story_affirmations(path, s, toon)
    if fmt == "tips": return script_tips(path, s, toon)
    if fmt == "send_this": return script_send_this(path, s)
    if fmt == "steps": return script_steps(path, s)
    if fmt == "one_idea": return script_one_idea(path, s)
    if fmt == "one_affirmation": return script_one_affirmation(path, s)
    hook = s["hook"]["text"]; sc, notes = score(hook)
    if sc < 75: errs.append(f"hook scores {sc} (<75): {'; '.join(notes)}")
    hw = len(hook.split())
    if hw > 12: errs.append(f"on-screen hook is {hw} words; must be readable in ~2s (<=12)")
    beats = s["beats"]
    if not 5 <= len(beats) <= 7: errs.append(f"{len(beats)} beats (want 5-7: a 20-30 s story)")
    for i, b in enumerate(beats, 1):
        w = len(b["text"].split())
        if w > 14: errs.append(f"beat {i} is {w} words (<=14: one sentence, ~3s, picture changes every beat)")
    # beat 1 must move the story on, not re-explain the hook (viewers left at 5-14 s when it did)
    cw = lambda t: {x for x in re.findall(r"[\w'₹]+", t.lower()) if len(x) > 3}
    hk = cw(hook); b1 = cw(beats[0]["text"])
    if hk and b1 and len(hk & b1) / len(b1) > 0.5: errs.append("beat 1 repeats the hook's words: add a NEW detail of the story instead")
    first = beats[0]["text"].lower()
    if any(first.startswith(x) for x in ("so ", "today", "hi", "hey", "in this")): errs.append("beat 1 wastes time — it must escalate the hook")
    allt = " ".join(b["text"].lower() for b in beats[:2])
    if not re.search(r"\b(but|and every time|that's why|here's the thing|the problem|it wasn't|it isn't|not because|actually|until)\b", allt):
        errs.append("no turn in beats 1-2 (a 'but…'/'the problem…' by ~7 s, or they swipe)")
    # story spine (TOON.md): the hook must open a story whose payoff lands by ~60% of the shots
    story = s.get("story")
    tj = os.path.join(os.path.dirname(path), "toon.json")
    if story is None and os.path.exists(tj): story = json.load(open(tj)).get("story")
    if not story: errs.append("no story spine: add \"story\" {moment, want, stakes, loop, payoff_shot} to toon.json (TOON.md)")
    else:
        for k in ("moment", "want", "stakes", "loop", "payoff_shot"):
            if not story.get(k) and story.get(k) != 0: errs.append(f"story.{k} missing")
        ps = story.get("payoff_shot"); n = len(beats) + 1
        if isinstance(ps, int) and not 2 <= ps <= round(0.6 * n): errs.append(f"payoff at shot {ps} of {n}: must land by shot {round(0.6*n)} (~60%), after the turn")
        # the app must be the story's turning point, not an ad at the end (owner, 2026-11-30)
        at = story.get("app_turn")
        if not isinstance(at, int): errs.append("story.app_turn missing: index of the shot where she starts using ManifestAI")
        elif not 2 <= at <= round(0.45 * n): errs.append(f"app enters at shot {at} of {n}: it must turn the story by shot {round(0.45*n)}")
        appish = sum(1 for b in beats if re.search(r"manifestai|streak|coach|five minutes|5-minute|journal|21-day|her line|own line|typed", b["text"].lower()))
        if appish < 3: errs.append(f"only {appish} beats show the app doing something; show >=3 (typed goal -> her own line -> daily practice/streak/coach)")
        md = set(re.findall(r"\d+|₹\d+|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|day \d+)\b", str(story.get("moment", "")).lower()))
        hd = set(re.findall(r"\d+|₹\d+|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|day \d+)\b", hook.lower()))
        if md and not (md & hd) and '"' not in hook: errs.append("hook doesn't carry a detail from story.moment (its number/day or a quoted line)")
    last = beats[-1]["text"].lower()
    if not re.search(r"(comment|save|send|share|follow|link in bio|try|write|tag)", last): errs.append("last beat has no CTA / comment trigger")
    # measured audio: hook must be fully spoken inside 3 s
    cj = os.path.join(os.path.dirname(path), "clips.json")
    if os.path.exists(cj):
        c = json.load(open(cj)); hs = c.get("hook_seconds")
        if hs is not None and hs > 3.2: errs.append(f"hook takes {hs:.1f}s to say (must finish within ~3s: shorten it)")
        d = c.get("duration", 0)
        if d and not 20 <= d <= 35: errs.append(f"duration {d}s (want 20-35s: viewers left at 5-14 s on longer reels)")
    if errs: print("SCRIPT FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print(f"SCRIPT OK  hook={sc}")

def carousel(path):
    c = json.load(open(path)); t = c["slides"][0]["title"]; sc, notes = score(t); errs = []
    if sc < 70: errs.append(f"cover slide scores {sc} (<70): {'; '.join(notes)}")
    if len(t.split()) > 9: errs.append("cover title > 9 words")
    if errs: print("CAROUSEL FAIL:\n- " + "\n- ".join(errs)); sys.exit(1)
    print(f"CAROUSEL OK  cover={sc}")

if __name__ == "__main__":
    {"hooks": hooks, "script": script, "carousel": carousel}[sys.argv[1]](sys.argv[2])
