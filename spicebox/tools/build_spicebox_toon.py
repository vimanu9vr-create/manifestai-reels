#!/usr/bin/env python3
"""SpiceBox cartoon reel: the shared 2D cartoon engine (tools/build_toon.py) + Kokoro voice,
with SpiceBox's own app screens, end card and default look. ManifestAI's files are imported, never changed.

  python3 spicebox/tools/build_spicebox_toon.py spicebox/daily/YYYY-MM-DD/toon.json

toon.json = same shape as TOON.md (title, shots[text, scene, mood, pose, props, emph, outfit]) plus:
  "name": "reel"               -> writes reel.mp4 + reel_Cover.jpg next to toon.json, contact sheet in _build_toon/
  "voice": "af_heart"          -> Kokoro voice (default af_heart); "speed": 1.0
  "outfit": default {"preset": "kurta_mustard", "hair": "braid"} (SpiceBox's character, Meera)
SpiceBox props (use with "scene": "phone"):
  {"type": "app", "screen": "cook", "dishes": [{"name": "Dal tadka + rice", "have": true}, {"name": "Palak paneer", "missing": "paneer"}]}
  {"type": "app", "screen": "dabba", "low": ["Haldi", "Jeera"]}            masala dabba with stock levels
  {"type": "app", "screen": "plan", "days": [["Mon", "Rajma chawal"], ...]}  week plan, rows tick in
  {"type": "app", "screen": "shopping", "items": ["Paneer 200 g", "Dhaniya"]}
  {"type": "app", "screen": "cta"}                                         logo + "Early access: link in bio" (last shot)
Never use ManifestAI screens (type/anchor/practice/coach/done) or phone_ui here.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_toon as T
import build_story as S
cairo = T.cairo
rr, rgb, fs, text, utext, wrap, glow, pop = T.rr, T.rgb, T.fs, T.text, T.utext, T.wrap, T.glow, T.pop

STEEL0, STEEL50, STEEL100, STEEL200, STEEL500 = (1, 1, 1), (0.933, 0.945, 0.949), (0.882, 0.902, 0.910), (0.788, 0.820, 0.831), (0.337, 0.396, 0.420)
INK, TURM, TURM_SOFT, TURM_INK = (0.114, 0.165, 0.180), (0.890, 0.635, 0.102), (0.984, 0.937, 0.824), (0.478, 0.310, 0.0)
LEAF, LEAF_SOFT, CHILLI, CHILLI_SOFT = (0.184, 0.420, 0.227), (0.882, 0.937, 0.886), (0.702, 0.149, 0.118), (0.973, 0.882, 0.875)
def ensure_mukta():
    for fn in ("Mukta-Regular.ttf", "Mukta-Bold.ttf"):
        p = os.path.expanduser("~/.fonts/" + fn)
        if not os.path.exists(p) or os.path.getsize(p) < 10000:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            os.system(f"curl -sL -o '{p}' https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/{fn}")
    os.system("fc-cache -f >/dev/null 2>&1")
ensure_mukta()
SANS = "Mukta" if os.system("fc-list | grep -qi mukta") == 0 else "DejaVu Sans"

def logo(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); rr(c, -32, -32, 64, 64, 14); rgb(c, INK); c.fill()
    c.new_path(); c.arc(0, 0, 22, 0, T.TAU); rgb(c, STEEL200); c.fill()
    for k in range(6):
        a = -math.pi / 2 + k * T.TAU / 6; c.new_path(); c.arc(14 * math.cos(a), 14 * math.sin(a), 6, 0, T.TAU); rgb(c, STEEL50); c.fill()
    c.new_path(); c.arc(0, 0, 7, 0, T.TAU); rgb(c, TURM); c.fill(); c.restore()

def phone(c, t, f):
    k = pop(f * 4)
    c.translate(560, 760 + 8 * math.sin(t * 2)); c.scale(k, k)
    rr(c, -310, -600, 620, 1200, 74); fs(c, (0.10, 0.12, 0.13), 10)
    rr(c, -282, -570, 564, 1140, 54); rgb(c, STEEL50); c.fill()
    glow(c, 200, -420, 260, TURM, .10)
    rr(c, -70, -556, 140, 30, 15); rgb(c, (0.10, 0.12, 0.13)); c.fill()
    logo(c, -215, -470, 0.8); utext(c, "SpiceBox", -178, -456, 36, INK, font=SANS, bold=True)

def tag(c, x, y, s, fg, bg, a):
    c.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    w = c.text_extents(s).x_advance + 32
    rr(c, x, y - 28, w, 40, 20); rgb(c, bg, a); c.fill(); utext(c, s, x + 16, y, 24, fg, font=SANS, bold=True, a=a)

def appear(f, i, start=.12, step=.16): return max(0.0, min(1.0, (f - start - i * step) * 6))

def screen_cook(c, pr, t, f):
    utext(c, "TONIGHT", -240, -370, 24, STEEL500, font=SANS, bold=True)
    utext(c, pr.get("heading", "You can cook"), -240, -318, 46, INK, font=SANS, bold=True)
    for i, d in enumerate(pr.get("dishes", [])[:4]):
        a = appear(f, i); y = -260 + i * 190
        if not a: continue
        c.save(); c.translate(-30 * (1 - a), 0)
        c.new_path(); rr(c, -250, y, 500, 165, 26); rgb(c, STEEL0, a); c.fill()
        for j, ln in enumerate(wrap(c, d["name"], 36, 440, font=SANS, bold=True)[:2]): utext(c, ln, -222, y + 52 + j * 40, 36, INK, font=SANS, bold=True, a=a)
        if d.get("missing"): tag(c, -222, y + 135, "Missing: " + d["missing"], CHILLI, CHILLI_SOFT, a)
        else: tag(c, -222, y + 135, "Everything at home", LEAF, LEAF_SOFT, a)
        c.restore()

def screen_dabba(c, pr, t, f):
    utext(c, "YOUR MASALA DABBA", -240, -370, 24, STEEL500, font=SANS, bold=True)
    low = [s.lower() for s in pr.get("low", [])]
    names = pr.get("spices", ["Haldi", "Jeera", "Rai", "Mirchi", "Dhaniya", "Garam masala"])[:6]
    c.new_path(); cx, cy = 0, -40; c.arc(cx, cy, 230, 0, T.TAU); fs(c, STEEL200, 8)
    for k, n in enumerate(names):
        a = -math.pi / 2 + k * T.TAU / 6; x, y = cx + 140 * math.cos(a), cy + 140 * math.sin(a)
        c.new_path(); c.arc(x, y, 70, 0, T.TAU); fs(c, STEEL50, 6)
        lvl = 0.2 if n.lower() in low else 0.85
        shown = min(1, f * 3) * lvl
        c.save(); c.new_path(); c.arc(x, y, 62, 0, T.TAU); c.clip(); c.rectangle(x - 62, y + 62 - 124 * shown, 124, 124 * shown)
        rgb(c, CHILLI if n.lower() in low else TURM, .85); c.fill(); c.restore()
        utext(c, n if len(n) < 9 else n.split()[0], x, y + 10, 30, INK, font=SANS, bold=True, align="c")
    c.new_path(); c.arc(cx, cy, 36, 0, T.TAU); rgb(c, TURM); c.fill()
    if low and f > .45:
        a = min(1, (f - .45) * 6)
        rr(c, -250, 250, 500, 110, 26); rgb(c, CHILLI_SOFT, a); c.fill()
        utext(c, "Running low:", -222, 296, 30, CHILLI, font=SANS, bold=True, a=a)
        utext(c, ", ".join(pr["low"])[:28], -222, 338, 30, INK, font=SANS, bold=True, a=a)

def screen_plan(c, pr, t, f):
    utext(c, "THIS WEEK", -240, -370, 24, STEEL500, font=SANS, bold=True)
    utext(c, "Dinner plan", -240, -318, 46, INK, font=SANS, bold=True)
    for i, (day, dish) in enumerate(pr.get("days", [])[:7]):
        a = appear(f, i, .1, .09); y = -270 + i * 112
        if not a: continue
        c.new_path(); rr(c, -250, y, 500, 96, 22); rgb(c, STEEL0, a); c.fill()
        utext(c, day, -224, y + 60, 30, TURM_INK, font=SANS, bold=True, a=a)
        utext(c, dish[:22], -130, y + 60, 32, INK, font=SANS, bold=True, a=a)

def screen_shopping(c, pr, t, f):
    utext(c, "SHOPPING LIST", -240, -370, 24, STEEL500, font=SANS, bold=True)
    utext(c, "Only what you need", -240, -318, 46, INK, font=SANS, bold=True)
    for i, it in enumerate(pr.get("items", [])[:6]):
        a = appear(f, i, .1, .12); y = -270 + i * 112
        if not a: continue
        c.new_path(); rr(c, -250, y, 500, 96, 22); rgb(c, STEEL0, a); c.fill()
        c.new_path(); rr(c, -224, y + 28, 40, 40, 10); fs(c, LEAF_SOFT, 4, a)
        if f > .3 + i * .12 + .15:
            c.move_to(-214, y + 48); c.line_to(-204, y + 58); c.line_to(-190, y + 36); rgb(c, LEAF, a); c.set_line_width(6); c.stroke()
        utext(c, it[:24], -164, y + 60, 32, INK, font=SANS, bold=True, a=a)

def screen_cta(c, pr, t, f):
    logo(c, 0, -230, 3.2)
    utext(c, "SpiceBox", 0, -20, 74, INK, font=SANS, bold=True, align="c")
    utext(c, pr.get("line", "What should we cook today?"), 0, 40, 30, STEEL500, font=SANS, align="c")
    if f > .3:
        a = min(1, (f - .3) * 6); k = pop((f - .3) * 4)
        c.save(); c.translate(0, 190); c.scale(k, k)
        rr(c, -230, -50, 460, 100, 26); rgb(c, TURM, a); c.fill()
        utext(c, pr.get("button", "Early access: link in bio"), 0, 12, 32, INK, font=SANS, bold=True, align="c", a=a)
        c.restore()
        utext(c, "Free to join", 0, 300, 28, STEEL500, font=SANS, align="c", a=a)

def scene_phone(rnd):
    far, c = T.surf()
    T.vgrad(c, 0, T.H, [(0, (0.114, 0.165, 0.180)), (0.65, (0.20, 0.27, 0.29)), (1, (0.55, 0.42, 0.16))])
    for _ in range(22):
        glow(c, rnd.uniform(-150, T.W + 150), rnd.uniform(0, T.H), rnd.uniform(40, 130), rnd.choice([TURM, (1, .85, .5), STEEL200]), .22)
    return dict(back=[(far, .4)], front=[], char=(190, 1940, 0.8), cap_y=1560)

SCREENS = dict(cook=screen_cook, dabba=screen_dabba, plan=screen_plan, shopping=screen_shopping, cta=screen_cta)

def prop_app(c, pr, t, f):
    scr = pr.get("screen", "cook")
    if scr not in SCREENS: raise SystemExit(f"SpiceBox reel used unknown app screen '{scr}' (allowed: {', '.join(SCREENS)})")
    c.save(); phone(c, t, f); SCREENS[scr](c, pr, t, f); c.restore()

def prop_phone_ui(c, pr, t, f):
    raise SystemExit("phone_ui shows ManifestAI branding: use {'type': 'app', 'screen': 'cook'|'dabba'|'plan'|'shopping'|'cta'}")

# ---- plug into the shared engine (only in this process)
T.prop_app = prop_app
T.SCENES['phone'] = scene_phone
T.prop_phone_ui = prop_phone_ui
_orig_tts = S.tts_text
S.tts_text = lambda s: _orig_tts(s).replace("SpiceBox", "Spice Box").replace("kirana", "kiraana")

class VoiceKokoro:
    def __init__(self, k, voice, speed): self.k, self.voice, self.speed = k, voice, speed
    def create(self, txt, voice=None, speed=1.0, lang="en-us"): return self.k.create(txt, voice=self.voice, speed=self.speed, lang=lang)

def main():
    import json
    path = sys.argv[1]; cfg = json.load(open(path))
    for sh in cfg["shots"]:
        for pr in sh.get("props", []):
            if pr.get("type") == "phone_ui": prop_phone_ui(None, pr, 0, 0)
            if pr.get("type") == "app" and pr.get("screen", "cook") not in SCREENS: prop_app(None, pr, 0, 0)
    cfg.setdefault("name", "reel"); cfg.setdefault("outfit", {"preset": "kurta_mustard", "hair": "braid"})
    voice, speed = cfg.get("voice", "af_heart"), float(cfg.get("speed", 1.0))
    orig = S.ensure_kokoro
    S.ensure_kokoro = lambda: VoiceKokoro(orig(), voice, speed)
    tmp = path + ".resolved.json"; json.dump(cfg, open(tmp, "w"), ensure_ascii=False)
    sys.argv = [sys.argv[0], tmp]
    try: T.main()
    finally: os.remove(tmp)

if __name__ == "__main__":
    main()
