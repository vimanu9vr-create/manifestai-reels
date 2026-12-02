#!/usr/bin/env python3
"""ManifestAI long-form YouTube session (16:9, ~10-12 min): a guided affirmation session.

  python3 tools/build_session.py longform/YYYY-MM-DD/session.json

session.json:
{
 "name": "ManifestAI_Session_2026-12-06",
 "thumb": ["MORNING", "AFFIRMATIONS"], "thumb_badge": "10 MIN", "thumb_year": "2027",
 "outfit": "yoga",
 "parts": [
   {"title": "Welcome", "scene": "room_morning",
    "lines": [{"say": "Good morning.", "mood": "happy", "pause": 1.0}]},          # narrated line, then a pause (s)
   {"title": "Confidence", "scene": "mirror", "mood": "happy",
    "affirmations": ["I am ...", "..."]}                                            # each: said, 1.2 s, said again, repeat pause
 ]
}
Left: Asha in one of the reel scenes (same drawing code as build_toon.py). Right: the line in large type.
Each affirmation is spoken twice, then a pause (default 4.5 s, "repeat_pause") with "Your turn" on screen.
A soft ambient pad generated in code runs under the voice (no third-party music).
Every frame is drawn (like the reels): Asha's lips follow the voice, she blinks and breathes, the camera drifts slowly.
Writes <name>.mp4 (1920x1080, 30 fps), <name>_Thumb.jpg (1280x720), _build_session/contact.jpg, chapters.txt.
"""
import json, math, os, random, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_toon as T
from build_story import ensure_kokoro, tts_text
cairo = T.cairo

CW, CH = 1920, 1080
FPS = 30
SR = T.SR
SPEED = 0.88
PLUM, PLUM2, GOLD, BLUSH = (0.20, 0.08, 0.26), (0.36, 0.14, 0.38), (1, 0.86, 0.18), (0.98, 0.86, 0.90)

_scene_cache = {}
def scene(name):
    if name not in _scene_cache: _scene_cache[name] = T.SCENES[name](random.Random(hash(name) % 1000))
    return _scene_cache[name]

def panel(name, mood, mouth, outfit, pose="down", t=0.0):
    """Render one 1080x1920 reel-style frame of Asha in a scene (no captions)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, T.W, T.H); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    sc = scene(name)
    for layer, _ in sc["back"]: c.set_source_surface(layer, -160, 0); c.paint()
    cx, cy, cs = sc["char"]
    T.draw_char(c, cx, cy, cs, t, mood, mouth, False, pose, None, outfit)
    for layer, _ in sc["front"]: c.set_source_surface(layer, -160, 0); c.paint()
    return s

def wrap(c, s, size, maxw, font):
    c.select_font_face(font); c.set_font_size(size)
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if c.text_extents(t).x_advance > maxw and cur: out.append(cur); cur = w
        else: cur = t
    if cur: out.append(cur)
    return out

def bg(c):
    g = cairo.LinearGradient(0, 0, CW, CH); g.add_color_stop_rgb(0, *PLUM); g.add_color_stop_rgb(1, *PLUM2)
    c.set_source(g); c.paint()
    rnd = random.Random(5)
    for _ in range(40): T.star4(c, rnd.uniform(700, CW - 40), rnd.uniform(30, CH - 30), rnd.uniform(4, 10), (1, 1, 1), 0.18)

def frame(part_title, body, label, hint, pnl, big=True):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, CW, CH); c = cairo.Context(s); bg(c)
    # left panel: the scene, scaled 0.5 with rounded corners
    c.save(); T.rr(c, 70, 60, 540, 960, 36); c.clip(); c.translate(70, 60); c.scale(0.5, 0.5)
    c.set_source_surface(pnl, 0, 0); c.paint(); c.restore()
    T.rr(c, 70, 60, 540, 960, 36); T.rgb(c, GOLD, 0.9); c.set_line_width(5); c.stroke()
    x0, x1 = 700, 1840; mid = (x0 + x1) / 2
    T.text(c, part_title.upper(), mid, 120, 44, GOLD, font=T.UI_FONT, bold=True)
    if label: T.text(c, label, mid, 185, 34, BLUSH, font=T.UI_FONT)
    size = 76 if big else 58
    lines = wrap(c, body, size, x1 - x0 - 40, T.CAP_FONT if big else T.UI_FONT)
    while len(lines) > 5 and size > 40:
        size -= 6; lines = wrap(c, body, size, x1 - x0 - 40, T.CAP_FONT if big else T.UI_FONT)
    lh = size * 1.25; y = 560 - (len(lines) - 1) * lh / 2
    for i, ln in enumerate(lines):
        if big: T.text(c, ln, mid, y + i * lh, size, (1, 1, 1), sw=10)
        else: T.text(c, ln, mid, y + i * lh, size, (1, 1, 1), font=T.UI_FONT)
    if hint: T.text(c, hint, mid, 900, 40, GOLD, font=T.UI_FONT, bold=True)
    T.text(c, "ManifestAI", x1 - 10, 1020, 30, BLUSH, font=T.UI_FONT, bold=True, align="l" if False else "c")
    return s

def text_layer(c, part_title, body, label, hint, big=True):
    """Right-hand text for one segment (transparent layer, drawn once per segment and cached)."""
    x0, x1 = 700, 1840; mid = (x0 + x1) / 2
    T.text(c, part_title.upper(), mid, 120, 44, GOLD, font=T.UI_FONT, bold=True)
    if label: T.text(c, label, mid, 185, 34, BLUSH, font=T.UI_FONT)
    font = T.CAP_FONT if big else T.UI_FONT; size = 76 if big else 58
    lines = wrap(c, body, size, x1 - x0 - 40, font)
    while len(lines) > 5 and size > 40:
        size -= 6; lines = wrap(c, body, size, x1 - x0 - 40, font)
    lh = size * 1.25; y = 560 - (len(lines) - 1) * lh / 2
    for i, ln in enumerate(lines):
        if big: T.text(c, ln, mid, y + i * lh, size, (1, 1, 1), sw=10)
        else: T.text(c, ln, mid, y + i * lh, size, (1, 1, 1), font=T.UI_FONT)
    if hint: T.text(c, hint, mid, 900, 40, GOLD, font=T.UI_FONT, bold=True)
    T.text(c, "ManifestAI", x1 - 10, 1020, 30, BLUSH, font=T.UI_FONT, bold=True)

def pad(n):
    """Soft ambient pad: slow detuned chord + filtered noise, very quiet."""
    t = np.arange(n) / SR
    chord = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((110, 0), (110.4, 1), (164.8, 2), (220.3, 3), (277.2, 4)))
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / 11.0)
    noise = np.convolve(np.random.default_rng(3).standard_normal(n), np.ones(200) / 200, "same")
    out = chord / 5 * lfo * 0.035 + noise * 0.08
    fade = int(3 * SR); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return out.astype(np.float32)

def main():
    path = sys.argv[1]; d = os.path.dirname(path) or "."; cfg = json.load(open(path))
    T.ensure_font()
    try: T.ensure_app_fonts()
    except Exception: pass
    bdir = os.path.join(d, "_build_session"); os.makedirs(bdir, exist_ok=True)
    k = ensure_kokoro(); outfit = cfg.get("outfit", "kurta_teal")
    say = lambda s: k.create(tts_text(s), voice="af_heart", speed=SPEED, lang="en-us")[0]
    sil = lambda sec: np.zeros(int(sec * SR), dtype=np.float32)
    segs = []  # dicts: audio + what to draw
    chapters = []; t = 0.0; n_aff = sum(len(p.get("affirmations", [])) for p in cfg["parts"]); ai = 0
    for pi, p in enumerate(cfg["parts"]):
        chapters.append((t, p["title"]))
        sc_name = p.get("scene", "room_morning"); o = p.get("outfit", outfit)
        breathe = p["title"].lower().startswith("breath")
        for ln in p.get("lines", []):
            a = np.concatenate([say(ln["say"]), sil(ln.get("pause", 1.0))])
            segs.append(dict(a=a, scene=sc_name, outfit=o, mood=ln.get("mood", p.get("mood", "calm")), pose=ln.get("pose", "down"),
                             title=p["title"], body=ln["say"], label="", hint=ln.get("hint", ""), big=False, rings=breathe or bool(ln.get("hint"))))
            t += len(a) / SR
        for aff in p.get("affirmations", []):
            ai += 1; lab = f"Affirmation {ai} of {n_aff}"
            v = say(aff)
            a1 = np.concatenate([v, sil(1.2), v, sil(0.6)]); a2 = sil(p.get("repeat_pause", 4.5))
            base = dict(scene=sc_name, outfit=o, pose=p.get("pose", "namaste"), title=p["title"], body=aff, label=lab, big=True, rings=False)
            segs.append(dict(base, a=a1, mood=p.get("mood", "happy"), hint="Listen", sparkle=True))
            segs.append(dict(base, a=a2, mood="calm", hint="Your turn: say it out loud", rings=True))
            t += (len(a1) + len(a2)) / SR
    voice = np.concatenate([g["a"] for g in segs]).astype(np.float32)
    mix = voice + pad(len(voice))
    sf.write(os.path.join(bdir, "audio.wav"), mix / max(1, np.abs(mix).max() / 0.95), SR)
    # mouth follows the actual voice: RMS envelope per video frame (same as build_toon)
    hop = SR // FPS; env = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, len(voice), hop)])
    env = np.convolve(env / (np.percentile(env[env > 1e-4], 95) + 1e-6), [0.25, 0.5, 0.25], "same").clip(0, 1)
    t0s = np.cumsum([0] + [len(g["a"]) for g in segs]) / SR
    total = len(voice) / SR; nfr = int(total * FPS)
    rnd = random.Random(11); blinks = sorted(rnd.uniform(0, total) for _ in range(int(total / 3.2)))
    bgs = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); bg(cairo.Context(bgs))
    overlays = {}
    def overlay(g):
        key = (g["title"], g["body"], g["label"], g["hint"], g["big"])
        if key not in overlays:
            o = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); text_layer(cairo.Context(o), *key); overlays[key] = o
        return overlays[key]
    out = os.path.join(d, cfg["name"] + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{CW}x{CH}", "-r", str(FPS), "-i", "-",
                           "-i", os.path.join(bdir, "audio.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fr = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); shots = []; si = 0
    for fi in range(nfr):
        tt = fi / FPS
        while si + 1 < len(segs) and t0s[si + 1] <= tt: si += 1
        g = segs[si]; lt = tt - t0s[si]; f = lt / max(1e-6, len(g["a"]) / SR)
        c = cairo.Context(fr); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_surface(bgs, 0, 0); c.paint()
        sc = scene(g["scene"]); cx, cy, cs = sc["char"]
        pan = 40 * math.sin(tt / 9.0); z = 1.03 + 0.03 * math.sin(tt / 13.0)
        c.save(); T.rr(c, 70, 60, 540, 960, 36); c.clip(); c.translate(70, 60); c.scale(0.5, 0.5)
        c.translate(T.W / 2, T.H * 0.6); c.scale(z, z); c.translate(-T.W / 2, -T.H * 0.6)
        for layer, par in sc["back"]: c.set_source_surface(layer, -160 + pan * par, 0); c.paint()
        if g.get("rings"): T.prop_rings(c, cx + pan, cy, tt, f)
        mouth = float(env[min(fi, len(env) - 1)])
        blink = any(0 <= tt - b < 0.13 for b in blinks)
        T.draw_char(c, cx + pan, cy, cs, tt, g["mood"], mouth, blink, g["pose"], None, g["outfit"])
        for layer, par in sc["front"]: c.set_source_surface(layer, -160 + pan * par, 0); c.paint()
        if g.get("sparkle"): T.prop_sparkles(c, tt)
        c.restore()
        T.rr(c, 70, 60, 540, 960, 36); T.rgb(c, GOLD, 0.9); c.set_line_width(5); c.stroke()
        c.set_source_surface(overlay(g), 0, 0); c.paint_with_alpha(min(1.0, lt / 0.35) if g["hint"] != "Your turn: say it out loud" else 1.0)
        fr.flush(); ff.stdin.write(bytes(fr.get_data()))
        if fi % max(1, nfr // 15) == nfr // 30 and len(shots) < 15:
            p_ = os.path.join(bdir, f"frame{len(shots):02d}.png"); fr.write_to_png(p_); shots.append(p_)
    ff.stdin.close(); ff.wait()
    # thumbnail 1280x720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, CW, CH); c = cairo.Context(s); bg(c)
    p0 = cfg["parts"][cfg.get("thumb_part", 0)]
    pnl = panel(p0.get("scene", "room_morning"), "happy", 0.0, p0.get("outfit", outfit), "namaste")
    c.save(); T.rr(c, 50, 40, 560, 1000, 40); c.clip(); c.translate(50, 40); c.scale(0.55, 0.55)
    c.set_source_surface(pnl, -20, -80); c.paint(); c.restore()
    T.rr(c, 50, 40, 560, 1000, 40); T.rgb(c, GOLD); c.set_line_width(8); c.stroke()
    words = cfg.get("thumb", ["AFFIRMATIONS"]); y = 300
    for w in words: T.text(c, w, 1250, y, 150 if len(w) < 9 else 120, (1, 1, 1), sw=18); y += 170
    if cfg.get("thumb_year"): T.text(c, cfg["thumb_year"], 1250, y + 20, 190, GOLD, sw=20)
    if cfg.get("thumb_badge"):
        T.rr(c, 1500, 40, 380, 130, 40); T.rgb(c, GOLD); c.fill(); T.text(c, cfg["thumb_badge"], 1690, 105, 90, PLUM)
    s.write_to_png(os.path.join(bdir, "thumb.png"))
    from PIL import Image
    Image.open(os.path.join(bdir, "thumb.png")).convert("RGB").resize((1280, 720)).save(os.path.join(d, cfg["name"] + "_Thumb.jpg"), quality=88)
    ims = [Image.open(fn).convert("RGB").resize((384, 216)) for fn in shots]
    sheet = Image.new("RGB", (384 * 5, 216 * ((len(ims) + 4) // 5)))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 5) * 384, (i // 5) * 216))
    sheet.save(os.path.join(bdir, "contact.jpg"), quality=85)
    with open(os.path.join(d, "chapters.txt"), "w") as f:
        for tt, title in chapters: f.write(f"{int(tt // 60)}:{int(tt % 60):02d} {title}\n")
    print(out, round(total, 1), "s", f"{os.path.getsize(out) / 1e6:.1f} MB")

if __name__ == "__main__":
    main()
