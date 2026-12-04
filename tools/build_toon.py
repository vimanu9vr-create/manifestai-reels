#!/usr/bin/env python3
"""ManifestAI cartoon reel: original 2D character + painted scenes + Kokoro voice + word-by-word pop captions.

  python3 tools/build_toon.py daily/YYYY-MM-DD/<slot>/toon.json

toon.json:
{
 "name": "ManifestAI_..._toon",
 "title": "YOU QUIT ON DAY 4",              # sound-off title shown during the hook (<= 6 words)
 "shots": [
   {"text": "line narrated + captioned", "scene": "path|room_night|desk|room_morning|phone",
    "mood": "happy|sad|tired|calm|think|determined|surprised" or [mood_a, mood_b] (switches mid-shot),
    "pose": "down|hold|wave|phone|namaste|think",
    "props": [{"type": "calendar", "text": ["DAY 1", "DAY 4"], "switch": 0.6}, ...],
    "emph": ["words", "to", "colour", "yellow"]}
 ]
}
Scenes also: office (interview/career, desk in front), balcony (night city view, money/home dreams).
Writes <name>.mp4, <name>_Cover.jpg, script.json + clips.json (for hook_check.py / seo_check.py), _build_toon/contact.jpg.
Prop types: calendar, notebook, thought (text / faded), icons (book, rupee, briefcase), rings, sparkles, zzz,
crossdays, phone_ui (lines), comment (text),
app (real ManifestAI screens: screen=type{typed} | anchor{line, more} | practice{days} | done{days, action} | coach{ask, reply, action}).
Everything is drawn in code (no stock or AI footage), so it costs nothing and never reuses anyone's characters.
Needs: pycairo, kokoro-onnx, soundfile, ffmpeg, the "Luckiest Guy" font installed for fontconfig.
"""
import json, math, os, random, re, subprocess, sys
import numpy as np, soundfile as sf
try:
    import cairo
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "--break-system-packages", "-q", "pycairo"], check=True); import cairo

def ensure_font():
    p = os.path.expanduser("~/.fonts/LuckiestGuy.ttf")
    if not os.path.exists(p) or os.path.getsize(p) < 10000:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run(["curl", "-sL", "-o", p, "https://raw.githubusercontent.com/google/fonts/main/apache/luckiestguy/LuckiestGuy-Regular.ttf"], check=True)
        subprocess.run(["fc-cache", "-f"], check=False)

W, H, FPS = 1080, 1920, 30
SR = 24000
PAD, LEAD = 0.35, 0.10
CAP_FONT, UI_FONT = "Luckiest Guy", "Poppins"
OUT = (0.16, 0.09, 0.08)
TAU = 2 * math.pi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- drawing helpers
def rgb(c, col, a=1.0): c.set_source_rgba(col[0], col[1], col[2], a)

def fs(c, col, lw=6, a=1.0, out=OUT):
    """fill with colour, then cartoon outline"""
    rgb(c, col, a); c.fill_preserve()
    if lw: rgb(c, out, a); c.set_line_width(lw); c.stroke()
    else: c.new_path()

def ell(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(max(rx, 0.01), max(ry, 0.01)); c.new_sub_path(); c.arc(0, 0, 1, 0, TAU); c.restore()

def rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -TAU / 4, 0); c.arc(x + w - r, y + h - r, r, 0, TAU / 4)
    c.arc(x + r, y + h - r, r, TAU / 4, TAU / 2); c.arc(x + r, y + r, r, TAU / 2, 3 * TAU / 4); c.close_path()

def text(c, s, x, y, size, fill=(1, 1, 1), stroke=OUT, sw=0, font=CAP_FONT, align="c", a=1.0, bold=False):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    tx = x - (e.width / 2 + e.x_bearing) if align == "c" else x
    ty = y - (e.height / 2 + e.y_bearing)
    c.move_to(tx, ty); c.text_path(s)
    if sw:
        rgb(c, stroke, a); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    rgb(c, fill, a); c.fill()
    return e

def star4(c, x, y, r, col, a=1.0):
    c.move_to(x, y - r)
    for k in range(4):
        ang = -TAU / 4 + k * TAU / 4
        c.curve_to(x + 0.12 * r * math.cos(ang + TAU / 8) * 1.2, y + 0.12 * r * math.sin(ang + TAU / 8) * 1.2,
                   x + 0.12 * r * math.cos(ang + TAU / 8), y + 0.12 * r * math.sin(ang + TAU / 8),
                   x + r * math.cos(ang + TAU / 4), y + r * math.sin(ang + TAU / 4))
    c.close_path(); rgb(c, col, a); c.fill()

def glow(c, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g); c.arc(x, y, r, 0, TAU); c.fill()

def surf(w=W + 320, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.translate(160, 0)  # layer is 160 px wider on each side for parallax
    return s, c

def vgrad(c, y0, y1, stops, x0=-160, x1=W + 160):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for p, col in stops: g.add_color_stop_rgb(p, *col)
    c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()

# ---------------------------------------------------------------- scenes (cached layers)
CANOPY = [(0.86, 0.27, 0.27), (0.96, 0.76, 0.22), (0.33, 0.66, 0.30), (0.16, 0.48, 0.27), (0.62, 0.36, 0.62), (0.93, 0.55, 0.25)]

def tree(c, x, base, top, r, col, rnd):
    c.rectangle(x - 16, top, 32, base - top); fs(c, (0.45, 0.28, 0.18), 5)
    blobs = [(x + rnd.uniform(-r * .5, r * .5), top + rnd.uniform(-r * .4, r * .2), r * rnd.uniform(.55, .8)) for _ in range(4)]
    for bx, by, br in blobs: c.arc(bx, by, br, 0, TAU); fs(c, col, 5)
    for bx, by, br in blobs[:2]: c.arc(bx - br * .3, by - br * .3, br * .35, 0, TAU); rgb(c, (1, 1, 1), .13); c.fill()

def scene_path(rnd):
    far, c = surf()
    vgrad(c, 0, 1000, [(0, (0.50, 0.33, 0.72)), (0.55, (0.97, 0.60, 0.58)), (1, (1.0, 0.86, 0.62))])
    glow(c, 720, 800, 320, (1, .95, .7), .8); c.arc(720, 800, 85, 0, TAU); rgb(c, (1, .96, .8)); c.fill()
    for i in range(7): ell(c, rnd.uniform(-100, 1150), rnd.uniform(120, 420), rnd.uniform(70, 130), 28); rgb(c, (1, 1, 1), .35); c.fill()
    for k, (yb, col) in enumerate([(880, (0.56, 0.40, 0.66)), (930, (0.44, 0.32, 0.58))]):
        c.move_to(-160, 1100); xs = np.linspace(-160, W + 160, 40)
        for x in xs: c.line_to(x, yb - 60 * math.sin(x / (170 + 60 * k) + k) - 30 * math.sin(x / 70))
        c.line_to(W + 160, 1100); c.close_path(); rgb(c, col); c.fill()
    mid, c = surf()
    for i in range(11):
        x = -120 + i * 125 + rnd.uniform(-30, 30)
        tree(c, x, 1030, rnd.uniform(620, 760), rnd.uniform(120, 170), rnd.choice(CANOPY), rnd)
    near, c = surf()
    vgrad(c, 990, H, [(0, (0.42, 0.74, 0.32)), (1, (0.26, 0.58, 0.22))])
    c.move_to(470, 995); c.curve_to(420, 1200, 120, 1450, -40, H); c.line_to(1120, H); c.curve_to(900, 1450, 640, 1200, 600, 995); c.close_path()
    fs(c, (0.88, 0.58, 0.32), 0)
    for _ in range(70):
        yy = rnd.uniform(1050, H); half = 60 + (yy - 1000) * 0.6
        ell(c, 540 + rnd.uniform(-half, half) * 0.8, yy, rnd.uniform(5, 14), rnd.uniform(3, 7)); rgb(c, (0.70, 0.43, 0.24), .7); c.fill()
    for _ in range(45):
        x, y = rnd.uniform(-150, W + 150), rnd.uniform(1010, H)
        if abs(x - 540) < 80 + (y - 1000) * 0.55: continue
        for k in range(3):
            c.move_to(x + k * 8, y); c.line_to(x + k * 8 + rnd.uniform(-10, 10), y - rnd.uniform(25, 45))
        rgb(c, (0.20, 0.50, 0.18)); c.set_line_width(5); c.stroke()
        if rnd.random() < .35: c.arc(x + 8, y - 48, 8, 0, TAU); fs(c, rnd.choice([(1, .4, .5), (1, .9, .3), (1, 1, 1)]), 3)
    return dict(back=[(far, .3), (mid, .6), (near, 1.0)], front=[], char=(560, 1610, 1.2), cap_y=1250)

def scene_room_night(rnd):
    far, c = surf()
    vgrad(c, 0, 1400, [(0, (0.17, 0.18, 0.38)), (1, (0.27, 0.24, 0.47))])
    for _ in range(90): c.arc(rnd.uniform(-160, W + 160), rnd.uniform(0, 1350), 4, 0, TAU); rgb(c, (1, 1, 1), .05); c.fill()
    rr(c, 610, 300, 360, 470, 20); fs(c, (0.06, 0.08, 0.22), 10, out=(0.95, 0.92, 0.85))
    for _ in range(25): star4(c, rnd.uniform(630, 950), rnd.uniform(320, 750), rnd.uniform(6, 13), (1, 1, .85), .9)
    glow(c, 860, 420, 150, (1, 1, .8), .4); c.arc(860, 420, 58, 0, TAU); rgb(c, (1, .97, .82)); c.fill()
    c.arc(890, 405, 52, 0, TAU); rgb(c, (0.06, 0.08, 0.22)); c.fill()
    c.move_to(790, 300); c.line_to(790, 770); c.move_to(610, 535); c.line_to(970, 535); rgb(c, (0.95, 0.92, 0.85)); c.set_line_width(10); c.stroke()
    for x0, d in ((560, 1), (1020, -1)):
        c.move_to(x0, 250); c.curve_to(x0 + 60 * d, 500, x0 + 10 * d, 700, x0 + 70 * d, 860); c.line_to(x0 - 30 * d, 860); c.line_to(x0 - 30 * d, 250); c.close_path(); fs(c, (0.55, 0.28, 0.55), 5)
    for i in range(14):  # fairy lights
        x = -100 + i * 95; y = 160 + 40 * math.sin(i * 1.3)
        glow(c, x, y, 40, (1, .85, .4), .5); c.arc(x, y, 9, 0, TAU); rgb(c, (1, .9, .5)); c.fill()
    mid, c = surf()
    rr(c, -120, 900, 520, 330, 40); fs(c, (0.42, 0.26, 0.34), 7)          # headboard
    rr(c, -140, 1120, 620, 300, 30); fs(c, (0.95, 0.92, 0.95), 7)          # mattress
    c.move_to(-140, 1180); c.curve_to(100, 1130, 300, 1230, 480, 1160); c.line_to(480, 1420); c.line_to(-140, 1420); c.close_path(); fs(c, (0.85, 0.45, 0.62), 7)
    ell(c, 120, 1120, 120, 50); fs(c, (1, 1, 1), 6)
    rr(c, 880, 1100, 200, 260, 14); fs(c, (0.50, 0.32, 0.24), 6)         # side table + lamp
    glow(c, 980, 960, 260, (1, .8, .45), .55)
    c.move_to(920, 1000); c.line_to(1040, 1000); c.line_to(1010, 900); c.line_to(950, 900); c.close_path(); fs(c, (1, .86, .55), 5)
    c.rectangle(972, 1000, 16, 100); fs(c, (0.3, 0.2, 0.15), 4)
    near, c = surf()
    vgrad(c, 1400, H, [(0, (0.34, 0.24, 0.30)), (1, (0.24, 0.16, 0.22))])
    ell(c, 560, 1600, 430, 120); fs(c, (0.50, 0.36, 0.62), 6)
    return dict(back=[(far, .3), (mid, .6), (near, 1.0)], front=[], char=(600, 1690, 1.15), cap_y=1250)

def scene_desk(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.98, 0.86, 0.70)), (1, (0.92, 0.74, 0.58))])
    for i in range(-2, 14): c.rectangle(i * 90, 0, 40, H); rgb(c, (1, 1, 1), .06); c.fill()
    c.rectangle(-120, 520, 560, 28); fs(c, (0.55, 0.35, 0.22), 5)        # shelf with books
    x = -100
    for k in range(9):
        w, h = rnd.uniform(34, 52), rnd.uniform(120, 175)
        c.rectangle(x, 520 - h, w, h); fs(c, rnd.choice(CANOPY), 5); x += w + 4
    c.arc(870, 330, 95, 0, TAU); fs(c, (1, 1, 1), 9); c.move_to(870, 330); c.line_to(870, 270); c.move_to(870, 330); c.line_to(915, 345)
    rgb(c, OUT); c.set_line_width(8); c.stroke()
    rr(c, 640, 560, 300, 230, 12); fs(c, (0.98, 0.97, 0.93), 8)          # poster: mountain + sun
    c.move_to(660, 770); c.line_to(760, 640); c.line_to(820, 700); c.line_to(870, 620); c.line_to(920, 770); c.close_path(); fs(c, (0.4, 0.62, 0.78), 5)
    c.arc(700, 620, 22, 0, TAU); rgb(c, (1, .7, .3)); c.fill()
    glow(c, 190, 1150, 380, (1, .85, .5), .45)
    front, c = surf()
    rr(c, -160, 1360, W + 320, 90, 10); fs(c, (0.62, 0.40, 0.25), 8)       # desk
    vgrad(c, 1450, H, [(0, (0.50, 0.31, 0.19)), (1, (0.38, 0.23, 0.14))])
    c.move_to(80, 1365); c.line_to(150, 1190); rgb(c, (0.25, 0.25, 0.3)); c.set_line_width(14); c.stroke()   # lamp
    c.move_to(90, 1210); c.line_to(250, 1210); c.line_to(210, 1130); c.line_to(130, 1130); c.close_path(); fs(c, (0.96, 0.45, 0.35), 6)
    for k, col in enumerate([(0.3, .5, .8), (.95, .75, .25), (.85, .3, .3)]):
        rr(c, 820 + k * 6, 1330 - k * 40, 200, 40, 6); fs(c, col, 5)
    rr(c, 300, 1280, 70, 80, 10); fs(c, (1, 1, 1), 6)                        # mug
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(560, 1760, 1.18), cap_y=1200)

def scene_room_morning(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (1.0, 0.91, 0.82)), (1, (0.98, 0.82, 0.72))])
    rr(c, 300, 250, 520, 640, 24); fs(c, (0.62, 0.84, 0.98), 12, out=(1, 1, 1))
    c.arc(690, 420, 70, 0, TAU); rgb(c, (1, .9, .4)); c.fill(); glow(c, 690, 420, 200, (1, .95, .6), .6)
    for cx, cy in ((420, 380), (560, 600), (700, 720)):
        for dx in (-40, 0, 40): c.arc(cx + dx, cy, 38, 0, TAU)
        rgb(c, (1, 1, 1), .95); c.fill()
    c.move_to(560, 250); c.line_to(560, 890); c.move_to(300, 570); c.line_to(820, 570); rgb(c, (1, 1, 1)); c.set_line_width(12); c.stroke()
    c.move_to(320, 890); c.line_to(820, 890); c.line_to(1100, 1600); c.line_to(150, 1600); c.close_path(); rgb(c, (1, 1, .85), .18); c.fill()
    rr(c, -60, 1120, 170, 190, 20); fs(c, (0.85, 0.5, 0.35), 6)            # plant
    for k in range(7):
        ang = -TAU / 4 + (k - 3) * 0.35; c.save(); c.translate(25, 1120); c.rotate(ang + TAU / 4)
        ell(c, 0, -110, 34, 110); fs(c, (0.25, 0.6, 0.3), 5); c.restore()
    near, c = surf()
    vgrad(c, 1380, H, [(0, (0.84, 0.64, 0.46)), (1, (0.70, 0.50, 0.34))])
    for k in range(6): c.move_to(-160, 1420 + k * 90); c.line_to(W + 160, 1420 + k * 90); rgb(c, OUT, .15); c.set_line_width(4); c.stroke()
    c.move_to(260, 1520); c.line_to(820, 1520); c.line_to(900, 1700); c.line_to(180, 1700); c.close_path(); fs(c, (0.55, 0.40, 0.75), 6)
    return dict(back=[(far, .3), (near, 1.0)], front=[], char=(540, 1680, 1.15), cap_y=1250)

def scene_phone(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.42, 0.17, 0.33)), (0.6, (0.62, 0.30, 0.45)), (1, (0.86, 0.50, 0.48))])
    for _ in range(26):
        glow(c, rnd.uniform(-150, W + 150), rnd.uniform(0, H), rnd.uniform(40, 130), rnd.choice([(1, .8, .6), (1, .6, .8), (.7, .7, 1)]), .35)
    return dict(back=[(far, .4)], front=[], char=(190, 1940, 0.8), cap_y=1560)

def scene_office(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.80, 0.88, 0.95)), (1, (0.68, 0.78, 0.88))])
    rr(c, 80, 260, 920, 560, 20); fs(c, (0.55, 0.75, 0.95), 10, out=(0.95, 0.97, 1))
    for k in range(14):                                                    # skyline
        x = 90 + k * 66; h = rnd.uniform(150, 420)
        c.rectangle(x, 810 - h, 58, h); fs(c, rnd.choice([(0.38, 0.45, 0.62), (0.45, 0.52, 0.70), (0.32, 0.38, 0.55)]), 0)
        for wy in range(int(810 - h + 20), 790, 40):
            for wx in (x + 10, x + 34): c.rectangle(wx, wy, 14, 18); rgb(c, (1, .95, .7), .7); c.fill()
    c.move_to(540, 260); c.line_to(540, 820); rgb(c, (0.95, 0.97, 1)); c.set_line_width(12); c.stroke()
    rr(c, -120, 900, 260, 200, 12); fs(c, (1, 1, 1), 7)                   # whiteboard with chart
    c.move_to(-90, 1060); c.line_to(-30, 1000); c.line_to(20, 1030); c.line_to(100, 940); rgb(c, (0.2, 0.7, 0.4)); c.set_line_width(9); c.stroke()
    rr(c, 900, 1050, 150, 170, 18); fs(c, (0.9, 0.55, 0.35), 6)
    for k in range(6):
        c.save(); c.translate(975, 1050); c.rotate(-0.9 + k * 0.36); ell(c, 0, -90, 28, 90); fs(c, (0.25, 0.6, 0.3), 5); c.restore()
    front, c = surf()
    rr(c, -160, 1400, W + 320, 80, 10); fs(c, (0.85, 0.87, 0.92), 8)       # glass table
    vgrad(c, 1480, H, [(0, (0.40, 0.44, 0.55)), (1, (0.30, 0.33, 0.42))])
    rr(c, 700, 1290, 230, 115, 10); fs(c, (0.25, 0.27, 0.33), 6); rr(c, 790, 1395, 50, 10, 4); fs(c, (0.25, 0.27, 0.33), 4)  # laptop
    rr(c, 150, 1340, 180, 60, 6); fs(c, (1, 1, 1), 5)                       # papers
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(520, 1780, 1.18), cap_y=1200)

def scene_balcony(rnd):
    far, c = surf()
    vgrad(c, 0, 1200, [(0, (0.10, 0.10, 0.30)), (1, (0.45, 0.25, 0.50))])
    for _ in range(40): star4(c, rnd.uniform(-150, W + 150), rnd.uniform(40, 600), rnd.uniform(5, 11), (1, 1, .9), .8)
    glow(c, 820, 330, 170, (1, 1, .85), .35); c.arc(820, 330, 70, 0, TAU); rgb(c, (1, .97, .85)); c.fill()
    for k, (col, top) in enumerate([((0.22, 0.20, 0.42), 700), ((0.15, 0.13, 0.30), 820)]):
        x = -160
        while x < W + 160:
            w = rnd.uniform(70, 140); h = rnd.uniform(150, 420)
            c.rectangle(x, top + 300 - h, w, h + 600); rgb(c, col); c.fill()
            for wy in range(int(top + 320 - h), int(top + 280), 36):
                for wx in range(int(x + 12), int(x + w - 18), 30):
                    if rnd.random() < .45: c.rectangle(wx, wy, 14, 18); rgb(c, (1, .85, .45), .85); c.fill()
            x += w + 8
    vgrad(c, 1300, H, [(0, (0.55, 0.42, 0.40)), (1, (0.42, 0.30, 0.30))])
    front, c = surf()
    c.rectangle(-160, 1330, W + 320, 26); fs(c, (0.30, 0.22, 0.20), 6)     # railing
    for k in range(-2, 15): c.rectangle(k * 80, 1356, 14, 250); fs(c, (0.30, 0.22, 0.20), 4)
    c.rectangle(-160, 1600, W + 320, 30); fs(c, (0.30, 0.22, 0.20), 6)
    vgrad(c, 1630, H, [(0, (0.50, 0.38, 0.36)), (1, (0.40, 0.29, 0.28))])
    for k in range(10):                                                    # string of diyas/lights on railing
        x = -60 + k * 125; glow(c, x, 1320, 50, (1, .75, .3), .6); c.arc(x, 1320, 10, 0, TAU); rgb(c, (1, .85, .4)); c.fill()
    return dict(back=[(far, .4)], front=[(front, 1.0)], char=(560, 1700, 1.15), cap_y=1200)

def scene_mirror(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.80, 0.93, 0.92)), (1, (0.66, 0.84, 0.84))])
    for x in range(-160, W + 160, 90): c.move_to(x, 0); c.line_to(x, 1350)
    for y in range(0, 1350, 90): c.move_to(-160, y); c.line_to(W + 160, y)
    rgb(c, (1, 1, 1), .45); c.set_line_width(4); c.stroke()
    ell(c, 230, 620, 240, 330); fs(c, (0.86, 0.95, 1.0), 14, out=(0.85, 0.62, 0.30))     # mirror
    for k in range(3): c.move_to(110 + k * 45, 430); c.line_to(200 + k * 45, 330); rgb(c, (1, 1, 1), .8); c.set_line_width(10); c.stroke()
    for k, (dx, dy) in enumerate([(-80, 560), (60, 640), (-40, 760)]):                   # sticky notes
        c.save(); c.translate(230 + dx, dy); c.rotate((k - 1) * 0.12); rr(c, -55, -50, 110, 100, 6); fs(c, [(1, .9, .4), (1, .7, .75), (.7, .95, .7)][k], 4)
        for j in range(3): c.move_to(-35, -20 + j * 20); c.line_to(35, -20 + j * 20)
        rgb(c, OUT, .5); c.set_line_width(4); c.stroke(); c.restore()
    for k in range(6): c.arc(900 + (k % 3) * 60, 330 + (k // 3) * 60, 22, 0, TAU); glow(c, 900 + (k % 3) * 60, 330 + (k // 3) * 60, 60, (1, .95, .7), .5)
    front, c = surf()
    rr(c, -160, 1330, 620, 70, 14); fs(c, (0.98, 0.98, 1.0), 7)                          # basin counter (left)
    vgrad(c, 1400, H, [(0, (0.62, 0.78, 0.80)), (1, (0.50, 0.66, 0.70))], x1=460)
    rr(c, 250, 1250, 60, 85, 10); fs(c, (0.6, 0.8, 1.0), 5)
    for k in range(2): c.move_to(265 + k * 22, 1250); c.line_to(258 + k * 30, 1190); rgb(c, [(.95, .4, .5), (.3, .6, .9)][k]); c.set_line_width(9); c.stroke()
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(660, 1720, 1.15), cap_y=1230)

def scene_classroom(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.98, 0.93, 0.80)), (1, (0.92, 0.82, 0.66))])
    rr(c, 60, 260, 960, 520, 16); fs(c, (0.20, 0.40, 0.32), 14, out=(0.55, 0.36, 0.20))   # chalkboard
    for txt, x, y, sz in (("a² + b² = c²", 330, 380, 56), ("EXAM", 760, 360, 64), ("9 AM", 760, 440, 56)):
        text(c, txt, x, y, sz, (0.95, 0.97, 0.92), font=UI_FONT)
    c.move_to(140, 560); c.curve_to(260, 470, 380, 650, 520, 560); rgb(c, (1, 1, .9), .8); c.set_line_width(5); c.stroke()
    c.arc(900, 140, 70, 0, TAU); fs(c, (1, 1, 1), 8)
    front, c = surf()
    for row, (y, sc) in enumerate(((1430, 1.0),)):
        for k in range(-1, 3):
            x = k * 520 - 60
            rr(c, x, y, 460, 60, 10); fs(c, (0.80, 0.58, 0.36), 7)
            c.rectangle(x + 30, y + 60, 26, 500); fs(c, (0.40, 0.40, 0.45), 5); c.rectangle(x + 404, y + 60, 26, 500); fs(c, (0.40, 0.40, 0.45), 5)
    rr(c, 660, 1380, 230, 56, 6); fs(c, (1, 1, 1), 5); c.move_to(690, 1395); c.line_to(860, 1395); c.move_to(690, 1415); c.line_to(820, 1415); rgb(c, (0.5, 0.6, 0.85)); c.set_line_width(4); c.stroke()
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(540, 1790, 1.18), cap_y=1220)

def scene_kitchen(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (1.0, 0.94, 0.86)), (1, (0.96, 0.86, 0.74))])
    for k in range(-1, 6): rr(c, k * 230 - 60, 120, 210, 300, 14); fs(c, (0.95, 0.62, 0.40), 6); c.arc(k * 230 + 120, 380, 10, 0, TAU); fs(c, (0.9, 0.8, 0.5), 3)
    for x in range(-160, W + 160, 70):
        for y in range(560, 1080, 70): rr(c, x + 3, y + 3, 64, 64, 6); rgb(c, (0.70, 0.86, 0.90) if (x // 70 + y // 70) % 2 else (0.96, 0.97, 0.97)); c.fill()
    rr(c, 700, 600, 260, 260, 14); fs(c, (0.70, 0.88, 1.0), 10, out=(1, 1, 1)); c.arc(780, 690, 40, 0, TAU); rgb(c, (1, .9, .5)); c.fill()
    front, c = surf()
    rr(c, -160, 1300, W + 320, 60, 8); fs(c, (0.45, 0.40, 0.42), 7)                          # granite counter
    vgrad(c, 1360, H, [(0, (0.93, 0.68, 0.44)), (1, (0.80, 0.55, 0.34))])
    for k in range(-1, 6): rr(c, k * 230 - 50, 1400, 200, 420, 12); fs(c, (0.95, 0.70, 0.48), 5)
    rr(c, 60, 1180, 150, 120, 30); fs(c, (0.82, 0.84, 0.88), 6); rr(c, 95, 1150, 80, 34, 12); fs(c, (0.25, 0.25, 0.3), 5)   # pressure cooker
    c.rectangle(130, 1110, 12, 44); fs(c, (0.25, 0.25, 0.3), 3)
    for k in range(3): ell(c, 860 + k * 70, 1280, 34, 18); fs(c, (0.85, 0.87, 0.92), 5)        # steel katoris
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(560, 1720, 1.15), cap_y=1200)

def scene_cafe(rnd):
    far, c = surf()
    vgrad(c, 0, H, [(0, (0.52, 0.34, 0.26)), (1, (0.40, 0.25, 0.20))])
    for x in range(-160, W + 160, 60): c.move_to(x, 0); c.line_to(x, H)
    rgb(c, (0, 0, 0), .08); c.set_line_width(20); c.stroke()
    rr(c, 600, 260, 380, 440, 16); fs(c, (0.15, 0.17, 0.16), 12, out=(0.70, 0.50, 0.30))        # menu board
    text(c, "MENU", 790, 330, 56, (1, 1, 1))
    for k, ln in enumerate(("Chai", "Cold coffee", "Maggi", "Sandwich")):
        text(c, ln, 640, 410 + k * 66, 38, (0.95, 0.92, 0.85), font=UI_FONT, align="l")
    for x in (180, 470, 900):
        c.move_to(x, 0); c.line_to(x, 150); rgb(c, OUT); c.set_line_width(4); c.stroke()
        glow(c, x, 190, 200, (1, .85, .5), .45); c.move_to(x - 60, 200); c.line_to(x + 60, 200); c.line_to(x + 30, 150); c.line_to(x - 30, 150); c.close_path(); fs(c, (0.20, 0.45, 0.40), 5)
    rr(c, -100, 820, 220, 260, 16); fs(c, (0.30, 0.55, 0.35), 0)
    front, c = surf()
    ell(c, 540, 1420, 620, 90); fs(c, (0.78, 0.55, 0.36), 8)                                  # round table
    vgrad(c, 1500, H, [(0, (0.30, 0.20, 0.16)), (1, (0.22, 0.14, 0.12))])
    for k, x in enumerate((300, 760)):
        rr(c, x - 45, 1300, 90, 100, 16); fs(c, [(1, 1, 1), (0.95, 0.85, 0.65)][k], 6)
        for j in range(2): c.move_to(x - 15 + j * 25, 1285); c.curve_to(x - 30 + j * 25, 1250, x + j * 25, 1230, x - 15 + j * 25, 1195)
        rgb(c, (1, 1, 1), .6); c.set_line_width(5); c.stroke()
    return dict(back=[(far, .35)], front=[(front, 1.0)], char=(540, 1720, 1.15), cap_y=1200)

def scene_street(rnd):
    far, c = surf()
    vgrad(c, 0, 900, [(0, (0.55, 0.80, 0.98)), (1, (0.90, 0.95, 1.0))])
    for _ in range(5): ell(c, rnd.uniform(-100, 1150), rnd.uniform(100, 380), rnd.uniform(80, 140), 34); rgb(c, (1, 1, 1), .9); c.fill()
    x = -160
    while x < W + 160:                                                                       # colourful buildings
        w = rnd.uniform(170, 260); h = rnd.uniform(420, 720); col = rnd.choice([(0.98, 0.75, 0.50), (0.75, 0.85, 0.65), (0.95, 0.62, 0.62), (0.70, 0.75, 0.95), (0.98, 0.90, 0.55)])
        c.rectangle(x, 1150 - h, w, h); fs(c, col, 6)
        for wy in range(int(1180 - h), 1080, 110):
            for wx in range(int(x + 25), int(x + w - 50), 70): rr(c, wx, wy, 44, 60, 6); fs(c, (0.55, 0.75, 0.92), 4)
        rr(c, x + 15, 1150 - h + 30, w - 30, 0, 0)
        x += w + 6
    near, c = surf()
    c.rectangle(-160, 1150, W + 320, 330); fs(c, (0.78, 0.76, 0.74), 0)                          # footpath
    for x in range(-160, W + 160, 120): c.move_to(x, 1150); c.line_to(x - 40, 1480)
    rgb(c, OUT, .15); c.set_line_width(4); c.stroke()
    c.rectangle(-160, 1480, W + 320, 30); fs(c, (0.95, 0.85, 0.30), 0)
    vgrad(c, 1510, H, [(0, (0.36, 0.36, 0.40)), (1, (0.28, 0.28, 0.32))])
    for x in range(-100, W + 160, 260): c.rectangle(x, 1700, 140, 18); rgb(c, (1, 1, 1), .8); c.fill()
    ax, ay = 870, 1560                                                                       # auto-rickshaw
    c.move_to(ax - 150, ay); c.line_to(ax - 150, ay - 210); c.curve_to(ax - 120, ay - 280, ax + 60, ay - 290, ax + 140, ay - 200); c.line_to(ax + 180, ay); c.close_path(); fs(c, (0.98, 0.82, 0.20), 7)
    c.move_to(ax - 150, ay - 200); c.curve_to(ax - 110, ay - 300, ax + 80, ay - 300, ax + 140, ay - 200); c.line_to(ax + 140, ay - 230); c.curve_to(ax + 60, ay - 320, ax - 120, ay - 320, ax - 150, ay - 230); c.close_path(); fs(c, (0.15, 0.15, 0.18), 6)
    c.rectangle(ax - 150, ay - 80, 330, 80); fs(c, (0.20, 0.55, 0.30), 6)
    for wx in (ax - 100, ax + 130): c.arc(wx, ay + 10, 45, 0, TAU); fs(c, (0.15, 0.15, 0.18), 6); c.arc(wx, ay + 10, 16, 0, TAU); fs(c, (0.75, 0.75, 0.78), 3)
    return dict(back=[(far, .35), (near, 1.0)], front=[], char=(380, 1480, 1.08), cap_y=1180)

def scene_park(rnd):
    far, c = surf()
    vgrad(c, 0, 1050, [(0, (0.60, 0.82, 0.98)), (1, (0.92, 0.96, 0.90))])
    glow(c, 860, 260, 220, (1, .95, .6), .7); c.arc(860, 260, 70, 0, TAU); rgb(c, (1, .9, .45)); c.fill()
    for k in range(9):
        x = -120 + k * 150 + rnd.uniform(-30, 30)
        tree(c, x, 1060, rnd.uniform(720, 820), rnd.uniform(120, 160), rnd.choice([(0.33, 0.66, 0.30), (0.20, 0.55, 0.30), (0.45, 0.72, 0.35)]), rnd)
    near, c = surf()
    vgrad(c, 1040, H, [(0, (0.50, 0.80, 0.38)), (1, (0.32, 0.62, 0.26))])
    c.move_to(-160, 1250); c.curve_to(300, 1180, 700, 1320, W + 160, 1240); c.line_to(W + 160, 1420); c.curve_to(700, 1500, 300, 1360, -160, 1430); c.close_path(); fs(c, (0.86, 0.78, 0.62), 0)
    rr(c, 640, 1060, 360, 30, 8); fs(c, (0.70, 0.42, 0.25), 5); rr(c, 640, 1110, 360, 30, 8); fs(c, (0.70, 0.42, 0.25), 5)   # bench
    for bx in (670, 950): c.rectangle(bx, 1140, 20, 80); fs(c, (0.30, 0.30, 0.34), 4)
    c.rectangle(130, 900, 18, 330); fs(c, (0.25, 0.25, 0.3), 4); glow(c, 139, 890, 60, (1, .95, .7), .5); c.arc(139, 890, 26, 0, TAU); fs(c, (1, .97, .8), 5)
    for _ in range(30):
        x, y = rnd.uniform(-150, W + 150), rnd.uniform(1450, H)
        c.arc(x, y, 9, 0, TAU); fs(c, rnd.choice([(1, .45, .55), (1, .9, .3), (1, 1, 1), (.7, .6, 1)]), 3)
    return dict(back=[(far, .35), (near, 1.0)], front=[], char=(520, 1640, 1.12), cap_y=1250)

def scene_terrace(rnd):
    far, c = surf()
    vgrad(c, 0, 1100, [(0, (0.45, 0.30, 0.62)), (0.5, (0.98, 0.55, 0.40)), (1, (1.0, 0.80, 0.50))])
    glow(c, 300, 900, 260, (1, .85, .55), .8); c.arc(300, 900, 95, 0, TAU); rgb(c, (1, .82, .45)); c.fill()
    x = -160
    while x < W + 160:
        w = rnd.uniform(90, 170); h = rnd.uniform(120, 330)
        c.rectangle(x, 1100 - h, w, h + 50); rgb(c, (0.36, 0.24, 0.40)); c.fill(); x += w + 4
    near, c = surf()
    vgrad(c, 1100, H, [(0, (0.82, 0.62, 0.52)), (1, (0.70, 0.50, 0.42))])
    c.move_to(-160, 1000); c.line_to(W + 160, 1000); rgb(c, OUT); c.set_line_width(4); c.stroke()            # clothesline
    for k, col in enumerate([(0.9, 0.3, 0.35), (0.3, 0.6, 0.9), (0.98, 0.8, 0.3), (0.5, 0.8, 0.5)]):
        x = -60 + k * 180; c.move_to(x, 1000); c.line_to(x + 110, 1000); c.line_to(x + 100, 1140); c.line_to(x + 10, 1140); c.close_path(); fs(c, col, 5)
    rr(c, 830, 850, 230, 280, 30); fs(c, (0.15, 0.15, 0.17), 6)                                    # black water tank
    for k in range(4): c.move_to(840, 900 + k * 60); c.line_to(1050, 900 + k * 60)
    rgb(c, (0.3, 0.3, 0.33)); c.set_line_width(5); c.stroke()
    front, c = surf()
    c.rectangle(-160, 1560, W + 320, 360); fs(c, (0.93, 0.85, 0.75), 7)                             # parapet wall
    for x in range(-160, W + 160, 140): c.move_to(x, 1560); c.line_to(x, H)
    rgb(c, OUT, .2); c.set_line_width(4); c.stroke()
    for x in (80, 980): rr(c, x - 50, 1470, 100, 90, 14); fs(c, (0.85, 0.45, 0.30), 5); ell(c, x, 1450, 70, 40); fs(c, (0.30, 0.62, 0.30), 5)
    return dict(back=[(far, .3), (near, 1.0)], front=[(front, 1.0)], char=(560, 1760, 1.15), cap_y=1220)

SCENES = dict(mirror=scene_mirror, classroom=scene_classroom, kitchen=scene_kitchen, cafe=scene_cafe, street=scene_street, park=scene_park, terrace=scene_terrace, office=scene_office, balcony=scene_balcony, path=scene_path, room_night=scene_room_night, desk=scene_desk, room_morning=scene_room_morning, phone=scene_phone)

# ---------------------------------------------------------------- character ("Asha", original)
SKIN, SKIN_D = (0.80, 0.55, 0.38), (0.68, 0.44, 0.29)
HAIR, KURTA, KBORD = (0.12, 0.08, 0.09), (0.11, 0.62, 0.60), (0.99, 0.79, 0.22)
DUP, LEG = (0.93, 0.36, 0.52), (0.97, 0.94, 0.87)

def limb(c, pts, col, w):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    rgb(c, OUT); c.set_line_width(w + 12); c.stroke_preserve(); rgb(c, col); c.set_line_width(w); c.stroke()

def arm_pts(pose, side, t):
    sx = 78 * side; sh = (sx, -450)
    sway = 6 * math.sin(t * 2.2 + side)
    if pose == "hold":   return sh, (118 * side, -340), (52 * side, -372)
    if pose == "namaste": return sh, (112 * side, -360), (14 * side, -430)
    if pose == "wave" and side > 0:
        a = math.sin(t * 9) * 0.35
        return sh, (165, -500), (190 + 70 * math.sin(a), -640 + 20 * math.cos(a))
    if pose == "phone" and side > 0: return sh, (140, -330), (78, -440)
    if pose == "think" and side > 0: return sh, (128, -380), (52, -545)
    return sh, (112 * side + sway * .3, -330), (118 * side + sway, -215)

# outfits: preset name, or a dict {"preset": ..., any field below to override}
#  top: kurta | blazer | tee | hoodie | pajama | tank | saree | lehenga
#  bottom: leggings | trousers | jeans | pajama | skirt (saree/lehenga draw their own skirt)
#  sleeve: 3q | full | short | none ; hair: bun | ponytail | braid | open ; glasses: bool ; dupatta: colour or None
OUTFITS = {
    "kurta_teal":    dict(top="kurta", c1=KURTA, trim=KBORD, c3=(0.85, 0.25, 0.30), dupatta=DUP, bottom="leggings", c2=LEG, sleeve="3q", hair="bun", shoes=(0.55, 0.30, 0.18)),
    "kurta_mustard": dict(top="kurta", c1=(0.96, 0.72, 0.20), trim=(0.62, 0.15, 0.25), c3=(0.62, 0.15, 0.25), dupatta=(0.55, 0.20, 0.50), bottom="leggings", c2=(0.98, 0.95, 0.88), sleeve="3q", hair="braid", shoes=(0.55, 0.30, 0.18)),
    "kurta_maroon":  dict(top="kurta", c1=(0.58, 0.14, 0.24), trim=(0.98, 0.78, 0.25), c3=(0.98, 0.78, 0.25), dupatta=(0.98, 0.78, 0.25), bottom="leggings", c2=(0.98, 0.93, 0.85), sleeve="3q", hair="open", shoes=(0.55, 0.30, 0.18)),
    "office":        dict(top="blazer", c1=(0.18, 0.24, 0.42), c3=(0.97, 0.97, 1.0), bottom="trousers", c2=(0.16, 0.20, 0.34), sleeve="full", hair="ponytail", glasses=True, shoes=(0.12, 0.12, 0.15), dupatta=None),
    "casual":        dict(top="tee", c1=(0.96, 0.45, 0.42), c3=(1, 0.92, 0.4), bottom="jeans", c2=(0.26, 0.42, 0.72), sleeve="short", hair="ponytail", shoes=(0.98, 0.98, 0.98), dupatta=None),
    "student":       dict(top="hoodie", c1=(0.55, 0.45, 0.86), c3=(0.98, 0.98, 1.0), bottom="jeans", c2=(0.24, 0.30, 0.48), sleeve="full", hair="bun", glasses=True, shoes=(0.98, 0.98, 0.98), dupatta=None),
    "pajamas":       dict(top="pajama", c1=(0.68, 0.80, 0.98), c3=(1, 1, 1), bottom="pajama", c2=(0.68, 0.80, 0.98), sleeve="full", hair="braid", shoes=(0.95, 0.60, 0.70), dupatta=None),
    "yoga":          dict(top="tank", c1=(0.25, 0.74, 0.64), c3=(1, 1, 1), bottom="leggings", c2=(0.25, 0.24, 0.36), sleeve="none", hair="ponytail", shoes=None, dupatta=None),
    "saree":         dict(top="saree", c1=(0.86, 0.18, 0.42), trim=(0.99, 0.80, 0.25), c3=(0.62, 0.10, 0.30), bottom="skirt", c2=(0.86, 0.18, 0.42), sleeve="short", hair="braid", shoes=(0.85, 0.65, 0.25), dupatta=None),
    "festive":       dict(top="lehenga", c1=(0.62, 0.20, 0.58), trim=(0.99, 0.80, 0.25), c3=(0.98, 0.55, 0.20), bottom="skirt", c2=(0.62, 0.20, 0.58), sleeve="short", hair="open", shoes=(0.85, 0.65, 0.25), dupatta=(0.98, 0.55, 0.20)),
}

def outfit_spec(o):
    if isinstance(o, dict):
        base = dict(OUTFITS[o.get("preset", "kurta_teal")])
        base.update({k: tuple(v) if isinstance(v, list) else v for k, v in o.items() if k != "preset"}); return base
    return OUTFITS.get(o or "kurta_teal", OUTFITS["kurta_teal"])

def dark(col, k=0.8): return tuple(v * k for v in col)

def draw_lower(c, o):
    b, c2, sh = o["bottom"], o.get("c2", LEG), o.get("shoes")
    top_y = {"leggings": -175 if o["top"] == "kurta" else -300, "trousers": -300, "jeans": -290, "pajama": -280}.get(b)
    if top_y is not None:
        wd = {"leggings": 42, "trousers": 56, "jeans": 52, "pajama": 60}[b]
        for side in (-1, 1):
            rr(c, side * 38 - wd / 2, top_y, wd, -top_y + 2, 16); fs(c, c2, 6)
            if b == "jeans": c.move_to(side * 38 + side * 10, top_y + 30); c.line_to(side * 38 + side * 10, -10); rgb(c, dark(c2, .7)); c.set_line_width(3); c.stroke()
            if b == "pajama":
                for k in range(5): c.new_sub_path(); c.arc(side * 38 + ((k % 2) * 2 - 1) * 12, top_y + 30 + k * 50, 6, 0, TAU)
                rgb(c, o.get("c3", (1, 1, 1))); c.fill()
    else:
        for side in (-1, 1): rr(c, side * 34 - 18, -60, 36, 60, 14); fs(c, SKIN, 5)
    for side in (-1, 1):
        if sh is None: ell(c, side * 46, -6, 30, 13); fs(c, SKIN, 5)
        else: ell(c, side * 46, -4, 36 if b in ("trousers", "jeans") else 34, 16); fs(c, sh, 5)
    if o["top"] == "saree":
        c.move_to(-95, -330); c.line_to(95, -330); c.curve_to(120, -200, 150, -80, 160, -14); c.line_to(-160, -14); c.curve_to(-150, -80, -120, -200, -95, -330); c.close_path(); fs(c, o["c1"], 7)
        for k in range(4): c.move_to(-60 + k * 40, -320); c.curve_to(-70 + k * 45, -200, -90 + k * 55, -100, -100 + k * 60, -20)
        rgb(c, dark(o["c1"], .8)); c.set_line_width(4); c.stroke()
        c.move_to(-160, -14); c.line_to(160, -14); c.line_to(156, -46); c.line_to(-156, -46); c.close_path(); fs(c, o["trim"], 4)
    if o["top"] == "lehenga":
        c.move_to(-90, -345); c.line_to(90, -345); c.curve_to(150, -220, 200, -90, 215, -14); c.line_to(-215, -14); c.curve_to(-200, -90, -150, -220, -90, -345); c.close_path(); fs(c, o["c1"], 7)
        for k in range(18): c.new_sub_path(); c.arc(-170 + (k % 6) * 68 + (k // 6) * 20, -260 + (k // 6) * 80, 7, 0, TAU)
        rgb(c, o["trim"]); c.fill()
        c.move_to(-215, -14); c.line_to(215, -14); c.line_to(208, -52); c.line_to(-208, -52); c.close_path(); fs(c, o["trim"], 4)

def draw_top(c, o):
    tp, c1, c3 = o["top"], o["c1"], o.get("c3", (1, 1, 1))
    if tp == "kurta":
        c.move_to(-58, -470); c.line_to(58, -470); c.curve_to(110, -380, 140, -250, 145, -150)
        c.curve_to(60, -130, -60, -130, -145, -150); c.curve_to(-140, -250, -110, -380, -58, -470); c.close_path(); fs(c, c1, 7)
        c.move_to(-145, -150); c.curve_to(-60, -130, 60, -130, 145, -150); c.line_to(141, -185); c.curve_to(60, -165, -60, -165, -141, -185); c.close_path(); fs(c, o["trim"], 5)
        for k in range(5): c.arc(-90 + k * 45, -162, 6, 0, TAU); rgb(c, c3); c.fill()
    elif tp == "blazer":
        c.move_to(-40, -470); c.line_to(40, -470); c.line_to(30, -300); c.line_to(-30, -300); c.close_path(); fs(c, c3, 5)
        for sd in (-1, 1):
            c.move_to(sd * 30, -472); c.line_to(sd * 68, -470); c.curve_to(sd * 110, -400, sd * 118, -320, sd * 120, -255)
            c.line_to(0, -255); c.line_to(sd * 4, -300); c.close_path(); fs(c, c1, 7)
            c.move_to(sd * 32, -470); c.line_to(sd * 62, -400); c.line_to(sd * 14, -330); rgb(c, dark(c1, .7)); c.set_line_width(5); c.stroke()
        for k in range(2): c.arc(10, -320 + k * 40, 7, 0, TAU); fs(c, (0.85, 0.75, 0.4), 3)
        c.move_to(-8, -470); c.line_to(8, -470); c.line_to(12, -400); c.line_to(0, -380); c.line_to(-12, -400); c.close_path(); fs(c, o.get("tie", (0.85, 0.30, 0.35)), 4)
    elif tp in ("tee", "hoodie", "pajama", "tank"):
        hem = {"tee": -270, "hoodie": -240, "pajama": -255, "tank": -285}[tp]; tw = 70 if tp == "tank" else 95
        if tp == "hoodie": ell(c, 0, -478, 105, 42); fs(c, dark(c1, .85), 6)
        c.move_to(-tw, -470); c.line_to(tw, -470); c.curve_to(tw + 15, -400, tw + 20, -330, tw + 18, hem)
        c.curve_to(40, hem + 12, -40, hem + 12, -tw - 18, hem); c.curve_to(-tw - 20, -330, -tw - 15, -400, -tw, -470); c.close_path(); fs(c, c1, 7)
        if tp == "tee":
            c.move_to(-32, -470); c.curve_to(-20, -440, 20, -440, 32, -470); rgb(c, OUT); c.set_line_width(5); c.stroke()
            star4(c, 0, -370, 46, c3)
        if tp == "hoodie":
            rr(c, -60, -330, 120, 60, 18); fs(c, dark(c1, .9), 5)
            for sd in (-1, 1): c.move_to(sd * 16, -462); c.line_to(sd * 20, -390); rgb(c, c3); c.set_line_width(6); c.stroke()
        if tp == "pajama":
            for sd in (-1, 1): c.move_to(0, -470); c.line_to(sd * 50, -470); c.line_to(sd * 30, -430); c.close_path(); fs(c, c3, 5)
            for k in range(4): c.arc(0, -420 + k * 45, 6, 0, TAU); fs(c, c3, 3)
            for k in range(10): c.new_sub_path(); c.arc(-70 + (k % 4) * 46, -440 + (k // 4) * 70 + (k % 2) * 20, 7, 0, TAU)
            rgb(c, c3, .9); c.fill()
        if tp == "tank":
            c.move_to(-tw + 5, -330); c.line_to(tw - 5, -330); rgb(c, c3); c.set_line_width(8); c.stroke()
    elif tp in ("saree", "lehenga"):
        bot = -330 if tp == "saree" else -345
        c.move_to(-85, -470); c.line_to(85, -470); c.curve_to(98, -420, 100, -380, 96, bot); c.line_to(-96, bot); c.curve_to(-100, -380, -98, -420, -85, -470); c.close_path(); fs(c, c3, 7)
        if tp == "saree":   # pallu over the left shoulder
            c.move_to(-90, -472); c.line_to(-30, -472); c.line_to(105, -300); c.line_to(120, -150); c.line_to(60, -150); c.line_to(40, -280); c.close_path(); fs(c, c1, 6)
            c.move_to(-30, -472); c.line_to(105, -300); c.line_to(120, -150); rgb(c, o["trim"]); c.set_line_width(12); c.stroke()

def draw_back_hair(c, o):
    hs = o.get("hair", "bun")
    if hs == "ponytail":
        c.move_to(110, -760); c.curve_to(260, -720, 250, -560, 190, -470); c.curve_to(230, -580, 190, -680, 90, -700); c.close_path(); fs(c, HAIR, 7)
    if hs == "open":
        c.move_to(-165, -660); c.curve_to(-190, -520, -175, -420, -150, -360); c.line_to(150, -360); c.curve_to(175, -420, 190, -520, 165, -660); c.close_path(); fs(c, HAIR, 7)

def draw_char(c, x, y, s, t, mood, mouth, blink, pose, held=None, outfit=None):
    o = outfit_spec(outfit)
    c.save(); c.translate(x, y + 6 * math.sin(t * 2.6)); c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    ell(c, 0, 4, 190, 28); rgb(c, (0, 0, 0), .18); c.fill()
    tilt = 0.05 * math.sin(t * 1.7) + (0.12 if mood == "think" else 0) - (0.06 if mood == "sad" else 0)
    c.save(); c.translate(0, -500); c.rotate(tilt * 0.5); c.translate(0, 500); draw_back_hair(c, o); c.restore()
    draw_lower(c, o)
    draw_top(c, o)
    if o.get("dupatta"):
        c.move_to(-62, -468); c.line_to(-20, -468); c.line_to(130, -230); c.line_to(95, -200); c.close_path(); fs(c, o["dupatta"], 5)
    if o.get("hair") == "braid":
        for k in range(6): ell(c, 112 + k * 5, -540 + k * 42, 26 - k * 1.5, 26); fs(c, HAIR, 5)
        c.arc(140, -290, 10, 0, TAU); fs(c, o.get("trim", DUP), 3)
    sl = o.get("sleeve", "3q"); c1 = o["c1"]
    if o["top"] == "blazer": c1 = o["c1"]
    arms = [arm_pts(pose, sd, t) for sd in (-1, 1)]
    for a in arms:
        up = c1 if sl in ("3q", "full") else SKIN
        lo = c1 if sl == "full" else SKIN
        limb(c, [a[0], a[1]], up, 40); limb(c, [a[1], a[2]], lo, 32 if lo == SKIN else 38)
        if sl == "short": c.arc(a[0][0], a[0][1] + 10, 30, 0, TAU); fs(c, o["c3"] if o["top"] in ("saree", "lehenga") else c1, 5)
        if sl == "full": c.arc(a[2][0], a[2][1], 22, 0, TAU); fs(c, dark(c1, .85), 4)
    if held: held(c)
    for a in arms: c.arc(a[2][0], a[2][1], 24, 0, TAU); fs(c, SKIN, 6)
    rr(c, -22, -515, 44, 60, 10); fs(c, SKIN_D, 6)                          # neck
    if o["top"] in ("saree", "lehenga", "kurta"):
        c.move_to(-40, -478); c.curve_to(-20, -430, 20, -430, 40, -478); rgb(c, (0.99, 0.80, 0.25)); c.set_line_width(6); c.stroke()  # necklace
    c.save(); c.translate(0, -500); c.rotate(tilt); c.translate(0, 500)
    ell(c, 0, -655, 172, 170); fs(c, HAIR, 7)                               # back hair
    hs = o.get("hair", "bun")
    if hs == "bun": c.arc(0, -838, 72, 0, TAU); fs(c, HAIR, 7); ell(c, 0, -790, 60, 16); fs(c, (0.95, 0.35, 0.45), 5)
    if hs == "ponytail": ell(c, 128, -742, 22, 30); fs(c, o.get("c1", DUP), 5)
    if hs == "open" or hs == "braid":
        c.arc(-95, -770, 22, 0, TAU); fs(c, o.get("trim") or (0.95, 0.35, 0.45), 4)   # hair clip
    ear = o.get("trim") or KBORD
    for sd in (-1, 1): c.arc(sd * 150, -625, 24, 0, TAU); fs(c, SKIN, 6); c.arc(sd * 152, -585, 11, 0, TAU); fs(c, ear, 4)
    ell(c, 0, -630, 150, 140); fs(c, SKIN, 7)                               # face
    c.move_to(-152, -640); c.curve_to(-150, -820, 150, -820, 152, -640)    # fringe
    c.curve_to(120, -700, 60, -735, 8, -705); c.curve_to(-50, -740, -120, -700, -152, -640); c.close_path(); fs(c, HAIR, 0)
    if o["top"] in ("kurta", "saree", "lehenga"): c.arc(0, -672, 7, 0, TAU); rgb(c, (0.85, 0.1, 0.15)); c.fill()        # bindi
    for sd in (-1, 1): c.arc(sd * 88, -575, 24, 0, TAU); rgb(c, (1, .45, .5), .38); c.fill()
    brow = dict(sad=-.32, tired=-.15, determined=.32, surprised=0, think=.15).get(mood, 0)
    by = -700 if mood == "surprised" else -688
    for sd in (-1, 1):
        ex, ey = sd * 56, -628
        c.save(); c.translate(ex, by); c.rotate(brow * sd); c.move_to(-24, 0); c.line_to(24, 0); c.restore()
        rgb(c, HAIR); c.set_line_width(9); c.stroke()
        closed = blink or mood == "calm"
        if closed:
            if mood == "calm" or mood == "happy": c.move_to(ex - 26, ey + 4); c.curve_to(ex - 10, ey - 18, ex + 10, ey - 18, ex + 26, ey + 4)
            else: c.move_to(ex - 26, ey); c.curve_to(ex - 10, ey + 14, ex + 10, ey + 14, ex + 26, ey)
            rgb(c, OUT); c.set_line_width(7); c.stroke()
        else:
            ry = 30 if mood == "tired" else 40 if mood == "surprised" else 37
            ell(c, ex, ey, 29, ry); fs(c, (1, 1, 1), 5)
            px = 6 if mood == "think" else 0
            c.arc(ex + px, ey + 5, 21, 0, TAU); rgb(c, (0.18, 0.10, 0.08)); c.fill()
            c.arc(ex + px - 7, ey - 4, 7, 0, TAU); rgb(c, (1, 1, 1)); c.fill()
            if mood == "tired":
                c.rectangle(ex - 32, ey - 42, 64, 24); rgb(c, SKIN); c.fill()
                c.move_to(ex - 29, ey - 18); c.line_to(ex + 29, ey - 18); rgb(c, OUT); c.set_line_width(6); c.stroke()
    c.move_to(-6, -600); c.curve_to(0, -592, 6, -592, 10, -600); rgb(c, SKIN_D); c.set_line_width(5); c.stroke()
    if o.get("glasses"):
        for sd in (-1, 1): c.arc(sd * 56, -628, 44, 0, TAU); rgb(c, (0.20, 0.14, 0.12)); c.set_line_width(7); c.stroke()
        c.move_to(-14, -632); c.curve_to(-5, -642, 5, -642, 14, -632); c.stroke()
    my = -552
    if mouth > 0.1:
        w, h = 22 + 16 * mouth, 8 + 34 * mouth
        ell(c, 0, my + h * .3, w, h * .6); fs(c, (0.45, 0.08, 0.12), 5)
        ell(c, 0, my + h * .55, w * .55, h * .22); rgb(c, (0.95, 0.45, 0.5)); c.fill()
    else:
        if mood in ("sad", "tired"): c.move_to(-22, my + 8); c.curve_to(-8, my - 6, 8, my - 6, 22, my + 8)
        elif mood in ("determined", "think"): c.move_to(-18, my); c.line_to(18, my - 3)
        else: c.move_to(-28, my - 6); c.curve_to(-10, my + 16, 10, my + 16, 28, my - 6)
        rgb(c, OUT); c.set_line_width(7); c.stroke()
    c.restore(); c.restore()

# ---------------------------------------------------------------- props
def pop(p):  # 0..1 -> overshoot scale
    p = max(0, min(1, p)); return 1 + 0.25 * math.sin(p * math.pi) if p < 1 else 1

def prop_card(c, pr, t, f):
    """Affirmation card in the upper third: the whole line stays readable (and screenshot-able).
    {"type": "card", "text": "I am ...", "label": "1 / 5"}"""
    msg = pr.get("text", ""); label = pr.get("label", ""); y0 = pr.get("y", 190); fsz = pr.get("size", 64)
    a = min(1, f * 8) if f < 0.125 else 1
    c.select_font_face(CAP_FONT); c.set_font_size(fsz)
    lines, cur = [], ""
    for w in msg.split():
        tryl = (cur + " " + w).strip()
        if c.text_extents(tryl).x_advance > 860 and cur: lines.append(cur); cur = w
        else: cur = tryl
    if cur: lines.append(cur)
    lh = fsz * 1.18; top = 70 if label else 40; h = top + len(lines) * lh + 40
    c.save(); c.translate(0, (1 - a) * -40)
    rr(c, 70, y0, 940, h, 40); rgb(c, (0.24, 0.10, 0.30), 0.82 * a); c.fill()
    rr(c, 70, y0, 940, h, 40); rgb(c, (1, 0.86, 0.18), a); c.set_line_width(6); c.stroke()
    if label: text(c, label, 540, y0 + 48, 40, (1, 0.86, 0.18), a=a)
    for i, ln in enumerate(lines):
        text(c, ln, 540, y0 + top + lh * i + lh / 2, fsz, (1, 1, 1), sw=10, a=a)
    c.restore()

def prop_calendar(c, pr, t, f, cx):
    x, y, s = pr.get("x", 830), pr.get("y", 640), pr.get("s", 1.0)
    labels = pr.get("text", ["DAY 4"]); sw = pr.get("switch", 0.6)
    i = 0 if f < sw or len(labels) == 1 else 1
    flip = (f - sw) * 10 if 0 <= f - sw < 0.1 else 1
    c.save(); c.translate(x, y + 10 * math.sin(t * 3)); c.rotate(0.06 * math.sin(t * 2)); c.scale(s, s * (abs(math.cos(flip * math.pi)) if flip < 1 else 1))
    rr(c, -130, -150, 260, 300, 22); fs(c, (1, 1, 1), 8)
    rr(c, -130, -150, 260, 80, 22); fs(c, (0.90, 0.25, 0.30), 8)
    for dx in (-60, 60): rr(c, dx - 10, -175, 20, 50, 8); fs(c, (0.7, 0.7, 0.75), 5)
    word, num = (labels[i].split() + [""])[:2]
    text(c, word, 0, -108, 46, (1, 1, 1))
    text(c, num, 0, 40, 150, (0.90, 0.25, 0.30) if i else OUT)
    c.restore()
    if i == 1 and f - sw < 0.25:
        for k in range(8):
            ang = k * TAU / 8; r = 170 + 300 * (f - sw)
            star4(c, x + r * math.cos(ang), y + r * math.sin(ang), 22, (1, .9, .3), 1 - (f - sw) * 4)

def prop_notebook(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-120, -70); c.curve_to(-60, -90, -20, -80, 0, -60); c.line_to(0, 70); c.curve_to(-20, 50, -60, 40, -120, 60); c.close_path(); fs(c, (1, 1, 1), 6)
    c.move_to(120, -70); c.curve_to(60, -90, 20, -80, 0, -60); c.line_to(0, 70); c.curve_to(20, 50, 60, 40, 120, 60); c.close_path(); fs(c, (1, 1, 1), 6)
    for k in range(4):
        for sd in (-1, 1): c.move_to(sd * 100, -40 + k * 25); c.line_to(sd * 20, -35 + k * 25)
    rgb(c, (0.5, 0.6, 0.85)); c.set_line_width(4); c.stroke(); c.restore()

def prop_phone_small(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.rotate(-0.15); c.scale(s, s)
    rr(c, -45, -85, 90, 170, 16); fs(c, (0.15, 0.15, 0.22), 6)
    rr(c, -36, -72, 72, 140, 10); g = cairo.LinearGradient(0, -72, 0, 68); g.add_color_stop_rgb(0, .6, .4, .9); g.add_color_stop_rgb(1, 1, .6, .7); c.set_source(g); c.fill()
    glow(c, 0, 0, 120, (0.8, 0.7, 1), .25); c.restore()

def prop_thought(c, pr, t, f):
    x, y = pr.get("x", 760), pr.get("y", 420); k = pop(f * 5)
    c.save(); c.translate(x, y); c.scale(1.3 * k, 1.3 * k)
    for i, (dx, dy, r) in enumerate([(-170, 230, 16), (-140, 180, 26)]): c.arc(dx, dy, r, 0, TAU); fs(c, (1, 1, 1), 6)
    for dx, dy, r in [(-120, 0, 90), (-40, -60, 100), (70, -50, 95), (130, 20, 80), (40, 60, 95), (-60, 70, 85)]: c.arc(dx, dy, r, 0, TAU)
    fs(c, (1, 1, 1), 7)
    for dx, dy, r in [(-120, 0, 84), (-40, -60, 94), (70, -50, 89), (130, 20, 74), (40, 60, 89), (-60, 70, 79)]: c.arc(dx, dy, r, 0, TAU)
    rgb(c, (1, 1, 1)); c.fill()
    if pr.get("text"):
        faded = pr.get("faded") and f > 0.55
        a = 0.45 if faded else 1.0
        lines = pr["text"].split("\n")
        for i, ln in enumerate(lines): text(c, ln, 5, 5 + (i - (len(lines) - 1) / 2) * 56, 50, (0.55, 0.55, 0.6) if faded else (0.35, 0.2, 0.6), a=a)
        if faded:
            c.move_to(-130, -60); c.line_to(140, 70); rgb(c, (0.9, 0.2, 0.25), min(1, (f - .55) * 6)); c.set_line_width(14); c.stroke()
    c.restore()

def icon(c, kind, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, 95, 0, TAU); fs(c, (1, 1, 1), 7)
    if kind == "book":
        rr(c, -55, -45, 110, 90, 8); fs(c, (0.3, 0.5, 0.85), 6); c.rectangle(-45, -35, 90, 10); rgb(c, (1, 1, 1)); c.fill()
        text(c, "EXAM", 0, 15, 30, (1, 1, 1))
    elif kind == "rupee":
        rr(c, -50, -45, 100, 105, 22); fs(c, (0.75, 0.92, 0.95), 6); rr(c, -40, -65, 80, 26, 8); fs(c, (0.95, 0.7, 0.25), 5)
        text(c, "₹", 0, 10, 70, (0.15, 0.55, 0.25), font=UI_FONT, bold=True)
    elif kind == "briefcase":
        rr(c, -30, -60, 60, 30, 10); rgb(c, OUT); c.set_line_width(9); c.stroke()
        rr(c, -60, -35, 120, 85, 12); fs(c, (0.62, 0.38, 0.22), 6); c.rectangle(-12, -5, 24, 18); fs(c, KBORD, 4)
    c.restore()

def prop_icons(c, pr, t, f):
    items = pr.get("items", ["book", "rupee", "briefcase"]); x0, y0 = pr.get("x", 540), pr.get("y", 360)
    for i, it in enumerate(items):
        start = 0.12 + i * 0.22
        if f < start: continue
        k = pop((f - start) * 6); xx = x0 + (i - (len(items) - 1) / 2) * 290
        icon(c, it, xx, y0 + 12 * math.sin(t * 3 + i), 1.15 * k)

def prop_rings(c, cx, cy, t, f):
    for k in range(4):
        r = 120 + k * 70 + 18 * math.sin(t * 3 - k)
        c.save(); c.translate(cx, cy); c.scale(1, 0.42); c.arc(0, 0, r, 0, TAU); c.restore()
        rgb(c, (0.55, 0.30, 0.85), .9 - k * .18); c.set_line_width(16 - k * 3); c.stroke_preserve()
        rgb(c, (1, .9, .45), .95 - k * .18); c.set_line_width(7 - k); c.stroke()
    for k in range(10):
        ang = t * 1.5 + k * TAU / 10
        star4(c, cx + 340 * math.cos(ang), cy - 420 + 140 * math.sin(ang), 24, (0.7, 0.45, 1.0), .9)

def prop_sparkles(c, t, rnd_seed=3):
    r = random.Random(rnd_seed)
    for k in range(16):
        x, y, ph = r.uniform(60, W - 60), r.uniform(150, 1100), r.uniform(0, TAU)
        a = max(0, math.sin(t * 4 + ph)); star4(c, x, y, 10 + 18 * a, (1, .95, .6), a)

def prop_zzz(c, x, y, t):
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        text(c, "Z", x + 60 * ph + k * 10, y - 200 * ph, 50 + 30 * ph, (1, 1, 1), sw=8, a=1 - ph)

def prop_crossdays(c, pr, t, f):
    x0, y0 = pr.get("x", 540), pr.get("y", 330)
    rr(c, x0 - 360, y0 - 150, 720, 300, 26); fs(c, (1, 1, 1), 8)
    for d in range(7):
        x = x0 - 300 + d * 100; y = y0 + 10
        text(c, str(d + 1), x, y - 70, 40, OUT)
        state = "done" if d < 3 else "miss" if d < 3 + int(f * 4.5) else "todo"
        rr(c, x - 38, y - 30, 76, 90, 14); fs(c, (0.85, 0.95, 0.85) if state == "done" else (1, .9, .9) if state == "miss" else (.95, .95, .97), 5)
        if state == "done": c.move_to(x - 20, y + 15); c.line_to(x - 5, y + 35); c.line_to(x + 25, y - 5); rgb(c, (0.2, .6, .3)); c.set_line_width(10); c.stroke()
        if state == "miss":
            for sgn in (-1, 1): c.move_to(x - 22, y + 15 - sgn * 22); c.line_to(x + 22, y + 15 + sgn * 22)
            rgb(c, (0.9, .2, .25)); c.set_line_width(10); c.stroke()

def prop_phone_ui(c, pr, t, f):
    cx, cy = 560, 700; k = pop(f * 4)
    c.save(); c.translate(cx, cy + 10 * math.sin(t * 2)); c.scale(k, k)
    rr(c, -300, -560, 600, 1120, 70); fs(c, (0.12, 0.12, 0.18), 10)
    rr(c, -272, -530, 544, 1060, 50); g = cairo.LinearGradient(0, -530, 0, 530)
    g.add_color_stop_rgb(0, 0.99, 0.95, 0.98); g.add_color_stop_rgb(1, 0.93, 0.88, 1.0); c.set_source(g); c.fill()
    rr(c, -70, -515, 140, 30, 15); rgb(c, (0.12, 0.12, 0.18)); c.fill()
    text(c, "ManifestAI", -230, -430, 46, (0.35, 0.2, 0.6), font=UI_FONT, align="l", bold=True)
    lines = pr.get("lines", [])
    shown = min(len(lines), int(f * 2.2 * len(lines)) + 1)
    rr(c, -240, -380, 480, 360, 34); fs(c, (1, 1, 1), 0)
    text(c, "Your line for today", -205, -335, 30, (0.55, 0.45, 0.7), font=UI_FONT, align="l")
    for i, ln in enumerate(lines[:shown]): text(c, ln, -205, -265 + i * 58, 38, (0.18, 0.12, 0.3), font=UI_FONT, align="l", bold=True)
    for i, (lab, col) in enumerate([("Breathe", (.6, .8, 1)), ("Intention", (1, .8, .6)), ("One action", (.7, .95, .75))]):
        rr(c, -240, 10 + i * 88, 480, 72, 26); fs(c, col, 0)
        c.arc(-195, 46 + i * 88, 18, 0, TAU); rgb(c, (1, 1, 1)); c.fill()
        text(c, lab, -160, 46 + i * 88, 34, (0.18, 0.12, 0.3), font=UI_FONT, align="l", bold=True)
    streak = pr.get("streak", 4)
    c.move_to(0, 300); c.curve_to(-60, 360, -50, 440, 0, 450); c.curve_to(50, 440, 60, 360, 0, 300); fs(c, (1, .55, .2), 5)
    c.move_to(0, 370); c.curve_to(-25, 400, -20, 440, 0, 442); c.curve_to(20, 440, 25, 400, 0, 370); rgb(c, (1, .9, .3)); c.fill()
    text(c, f"{streak}-day streak", 0, 492, 32, (0.35, 0.2, 0.6), font=UI_FONT, bold=True)
    c.restore()

def prop_comment(c, pr, t, f):
    x, y = pr.get("x", 720), pr.get("y", 520); k = pop((f - .1) * 5) if f > .1 else 0
    if not k: return
    c.save(); c.translate(x, y + 8 * math.sin(t * 3)); c.scale(k, k)
    rr(c, -230, -110, 460, 200, 50); fs(c, (1, 1, 1), 8)
    c.move_to(-120, 85); c.line_to(-170, 160); c.line_to(-60, 88); fs(c, (1, 1, 1), 0)
    c.move_to(-122, 80); c.line_to(-170, 160); c.line_to(-60, 86); rgb(c, OUT); c.set_line_width(8); c.stroke()
    tx = pr.get("text", "DAY ?"); c.select_font_face(CAP_FONT); c.set_font_size(90); wd = c.text_extents(tx).x_advance
    text(c, tx, 0, -10, 90 * min(1, 400 / max(1, wd)), (0.90, 0.25, 0.30))
    c.restore()


# ---------------------------------------------------------------- real ManifestAI screens (match daily-purpose-pilot src/styles.css)
PLUM, VIOLET, EMBER = (0.49, 0.20, 0.37), (0.60, 0.27, 0.48), (0.80, 0.37, 0.37)
BLUSH, CARD, INK, MUTED = (0.97, 0.92, 0.92), (0.995, 0.975, 0.965), (0.27, 0.13, 0.19), (0.55, 0.42, 0.48)
SERIF, SANS = "Playfair Display", "Inter"

def ensure_app_fonts():
    for fn in ("PlayfairDisplay[wght].ttf", "PlayfairDisplay-Italic[wght].ttf"):
        p = os.path.expanduser("~/.fonts/" + fn)
        if not os.path.exists(p) or os.path.getsize(p) < 10000:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            url = "https://raw.githubusercontent.com/google/fonts/main/ofl/playfairdisplay/" + fn.replace("[", "%5B").replace("]", "%5D")
            subprocess.run(["curl", "-sL", "-o", p, url], check=False)
    subprocess.run(["fc-cache", "-f"], check=False, capture_output=True)

def utext(c, s, x, y, size, col, font=SANS, bold=False, italic=False, align="l", a=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); e = c.text_extents(s)
    tx = x - e.x_advance / 2 if align == "c" else x - e.x_advance if align == "r" else x
    c.move_to(tx, y); rgb(c, col, a); c.show_text(s); return e.x_advance

def wrap(c, s, size, maxw, font=SANS, bold=False, italic=False):
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    out, cur = [], ""
    for w in s.split():
        t2 = (cur + " " + w).strip()
        if c.text_extents(t2).x_advance > maxw and cur: out.append(cur); cur = w
        else: cur = t2
    if cur: out.append(cur)
    return out

def grad_fill(c, x0, y0, x1, y1, a=1.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in ((0, PLUM), (0.55, VIOLET), (1, EMBER)): g.add_color_stop_rgba(o, *col, a)
    c.set_source(g)

def flame(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -30); c.curve_to(-26, -2, -22, 26, 0, 28); c.curve_to(22, 26, 26, -2, 0, -30); rgb(c, (1, .5, .2)); c.fill()
    c.move_to(0, -2); c.curve_to(-11, 10, -9, 25, 0, 26); c.curve_to(9, 25, 11, 10, 0, -2); rgb(c, (1, .88, .3)); c.fill(); c.restore()

def wordmark(c, x, y):
    rr(c, x, y - 34, 46, 46, 13); grad_fill(c, x, y - 34, x + 46, y + 12); c.fill()
    star4(c, x + 23, y - 11, 15, (1, 1, 1))
    utext(c, "ManifestAI", x + 60, y, 38, INK, font=SERIF, bold=True)

def reveal_words(c, s, x, y, size, maxw, f0, f1, f, col, lh=1.3, **kw):
    lines = wrap(c, s, size, maxw, **kw); total = sum(len(l.split()) for l in lines)
    n = total if f >= f1 else max(0, int((f - f0) / max(1e-6, f1 - f0) * total) + (1 if f >= f0 else 0))
    k = 0
    for i, ln in enumerate(lines):
        ws = ln.split(); show = ws[:max(0, n - k)]; k += len(ws)
        if show: utext(c, " ".join(show), x, y + i * size * lh, size, col, **kw)
    return y + len(lines) * size * lh

def prop_app(c, pr, t, f):
    """Real ManifestAI screens: screen = type | anchor | practice | coach | done."""
    scr = pr.get("screen", "anchor"); k = pop(f * 4)
    c.save(); c.translate(560, 760 + 8 * math.sin(t * 2)); c.scale(k, k)
    rr(c, -310, -600, 620, 1200, 74); fs(c, (0.12, 0.10, 0.12), 10)
    rr(c, -282, -570, 564, 1140, 54); g = cairo.LinearGradient(0, -570, 0, 570)
    g.add_color_stop_rgb(0, *BLUSH); g.add_color_stop_rgb(1, 0.985, 0.94, 0.93); c.set_source(g); c.fill()
    for gx, gy, gr, gc in ((-200, -420, 260, VIOLET), (220, 380, 300, EMBER)): glow(c, gx, gy, gr, gc, .10)
    rr(c, -70, -556, 140, 30, 15); rgb(c, (0.12, 0.10, 0.12)); c.fill()
    L, R, Wd = -240, 240, 480
    name = pr.get("name", "Asha")
    if scr == "type":
        wordmark(c, L, -440)
        utext(c, f"{name}, what do you", L, -330, 46, INK, font=SERIF, bold=True)
        utext(c, "want to ", L, -272, 46, INK, font=SERIF, bold=True)
        utext(c, "manifest?", L + 168, -272, 46, VIOLET, font=SERIF, bold=True, italic=True)
        typed = pr.get("typed", ""); tf = max(0, min(1, (f - 0.08) / 0.62)); part = typed[:int(len(typed) * tf)]
        lines = wrap(c, part or " ", 30, Wd - 120, italic=True); h = max(100, 50 + 40 * len(lines))
        rr(c, L, -210, Wd, h, 50); rgb(c, CARD); c.fill_preserve(); rgb(c, VIOLET, .35); c.set_line_width(3); c.stroke()
        if part:
            for i, ln in enumerate(lines): utext(c, ln, L + 34, -152 + i * 40, 30, INK)
        else: utext(c, "moving abroad...", L + 34, -152, 30, MUTED, italic=True)
        if f < 0.75 and int(t * 3) % 2 == 0:
            c.select_font_face(SANS); c.set_font_size(30); cw = c.text_extents(lines[-1] if part else "").x_advance
            c.rectangle(L + 36 + cw, -178 + (len(lines) - 1) * 40, 3, 36); rgb(c, PLUM); c.fill()
        bk = 1 + 0.15 * math.sin(min(1, max(0, (f - .7) * 6)) * math.pi)
        c.save(); c.translate(R - 50, -210 + h / 2); c.scale(bk, bk); c.arc(0, 0, 34, 0, TAU); rgb(c, PLUM); c.fill()
        c.move_to(0, 16); c.line_to(0, -14); c.move_to(-12, -2); c.line_to(0, -14); c.line_to(12, -2); rgb(c, (1, 1, 1)); c.set_line_width(5); c.stroke(); c.restore()
        utext(c, "Trending manifestations", L, -210 + h + 80, 26, MUTED, bold=True)
        for i, chip in enumerate(["a calmer mind", "moving abroad", "my own home"]):
            x0 = L + i * 165 - (t * 30) % 60
            rr(c, x0, -210 + h + 105, 150, 50, 25); rgb(c, CARD); c.fill(); utext(c, chip[:13], x0 + 14, -210 + h + 139, 19, INK)
        if f > 0.78:
            a = min(1, (f - .78) * 8)
            rr(c, L, 140, Wd, 120, 30); rgb(c, CARD, a); c.fill()
            utext(c, "Writing these from", L + 30, 192, 28, PLUM, italic=True, a=a)
            utext(c, "your own words...", L + 30, 232, 28, PLUM, italic=True, a=a)
            for d2 in range(3): c.arc(L + 300 + d2 * 26, 222, 7, 0, TAU); rgb(c, VIOLET, a * (0.4 + 0.6 * (int(t * 4) % 3 == d2))); c.fill()
    elif scr == "anchor":
        wordmark(c, L, -440)
        utext(c, f"For {name}", L, -350, 30, MUTED, bold=True)
        rr(c, L - 4, -324, Wd + 8, 470, 40); grad_fill(c, L, -324, R, 146); c.fill()
        rr(c, L, -320, Wd, 462, 37); rgb(c, CARD); c.fill()
        utext(c, "SAY THIS ONE", L + 36, -262, 24, VIOLET, bold=True)
        reveal_words(c, pr.get("line", ""), L + 36, -190, 44, Wd - 72, 0.08, 0.6, f, INK, font=SERIF, italic=True)
        utext(c, "Your affirmations", L, 210, 28, INK, bold=True); utext(c, "See all", R, 210, 24, VIOLET, align="r")
        for i, m in enumerate(pr.get("more", [])[:3]):
            a = min(1, max(0, (f - 0.6 - i * .08) * 8)); x0 = L + i * 170
            rr(c, x0, 240, 155, 200, 24); grad_fill(c, x0, 240, x0 + 155, 440, a * .9); c.fill()
            for j, ln in enumerate(wrap(c, m, 20, 125, font=SERIF, italic=True)[:5]): utext(c, ln, x0 + 14, 285 + j * 28, 20, (1, 1, 1), font=SERIF, italic=True, a=a)
    elif scr in ("practice", "done"):
        days = pr.get("days", 1)
        wordmark(c, L, -440)
        if scr == "practice":
            rr(c, L, -360, Wd, 330, 36); rgb(c, CARD); c.fill()
            utext(c, "Your daily practice", L + 34, -290, 38, INK, font=SERIF, bold=True)
            utext(c, "5 minutes, 7 steps", L + 34, -240, 28, MUTED)
            rr(c, R - 150, -280, 120, 52, 26); rgb(c, (1, .93, .85)); c.fill(); flame(c, R - 120, -254, .75); utext(c, str(days), R - 92, -243, 30, EMBER, bold=True)
            rr(c, L + 30, -180, Wd - 60, 100, 50); grad_fill(c, L, -180, R, -80); c.fill()
            utext(c, "Start today's practice", 0, -118, 30, (1, 1, 1), bold=True, align="c")
            steps = [("Breathe", "30s"), ("Your intention", "30s"), ("Affirmation", "45s"), ("Visualise", "2m"), ("Write", "90s"), ("Gratitude", "1m"), ("Today's action", "30s")]
            on = int(f * 1.6 * len(steps))
            for i, (lab, dur) in enumerate(steps):
                y = 0 + i * 68; done = i < on
                c.arc(L + 24, y, 16, 0, TAU); (grad_fill(c, L, y - 16, L + 48, y + 16) if done else rgb(c, VIOLET, .25)); c.fill()
                if done: c.move_to(L + 15, y); c.line_to(L + 22, y + 8); c.line_to(L + 33, y - 7); rgb(c, (1, 1, 1)); c.set_line_width(4); c.stroke()
                utext(c, lab, L + 60, y + 10, 28, INK if done else MUTED, bold=done); utext(c, dur, R, y + 10, 24, MUTED, align="r")
        else:
            c.arc(0, -280, 90, 0, TAU); grad_fill(c, -90, -370, 90, -190); c.fill()
            c.move_to(-38, -280); c.line_to(-10, -250); c.line_to(42, -312); rgb(c, (1, 1, 1)); c.set_line_width(14); c.stroke()
            utext(c, "That's today done.", 0, -120, 46, INK, font=SERIF, bold=True, align="c")
            dk = days if f > .35 else max(1, days - 1)
            utext(c, f"5 minutes, {dk} days in a row.", 0, -60, 30, MUTED, align="c")
            flame(c, 0, 40, 1.6 * (1 + 0.2 * math.sin(min(1, max(0, (f - .35) * 5)) * math.pi)))
            utext(c, str(dk), 0, 150, 90, EMBER, font=SERIF, bold=True, align="c")
            rr(c, L, 210, Wd, 200, 32); rgb(c, CARD); c.fill()
            utext(c, "STILL WAITING ON YOU", L + 30, 262, 22, VIOLET, bold=True)
            for j, ln in enumerate(wrap(c, pr.get("action", ""), 28, Wd - 60)[:3]): utext(c, ln, L + 30, 312 + j * 38, 28, INK)
    elif scr == "coach":
        utext(c, "Coach", L, -440, 44, INK, font=SERIF, bold=True)
        utext(c, "Ends every reply with one next action.", L, -395, 22, MUTED)
        ask = wrap(c, pr.get("ask", ""), 28, 330); ah = 40 + 38 * len(ask)
        a1 = min(1, f * 6)
        rr(c, R - 380, -350, 380, ah, 30); grad_fill(c, R - 380, -350, R, -350 + ah, a1); c.fill()
        for j, ln in enumerate(ask): utext(c, ln, R - 356, -306 + j * 38, 28, (1, 1, 1), a=a1)
        y0 = -350 + ah + 40
        if f > .22:
            rep = pr.get("reply", ""); lines = wrap(c, rep, 28, 380); rh = 50 + 38 * len(lines)
            rr(c, L, y0, 430, rh, 30); rgb(c, CARD); c.fill()
            reveal_words(c, rep, L + 26, y0 + 50, 28, 380, .25, .6, f, INK, lh=1.36)
            y0 += rh + 30
        if f > .62 and pr.get("action"):
            a = min(1, (f - .62) * 6); al = wrap(c, pr["action"], 28, 380)
            rr(c, L, y0, 430, 80 + 38 * len(al), 30); rgb(c, (1, .93, .88), a); c.fill()
            utext(c, "ONE NEXT ACTION", L + 26, y0 + 44, 22, EMBER, bold=True, a=a)
            for j, ln in enumerate(al): utext(c, ln, L + 26, y0 + 88 + j * 38, 28, INK, bold=True, a=a)
        rr(c, L, 440, Wd, 80, 40); rgb(c, CARD); c.fill(); utext(c, "Ask your coach anything...", L + 30, 490, 26, MUTED, italic=True)
    c.restore()

# ---------------------------------------------------------------- voice + timings
def words_of(s): return [w for w in re.findall(r"[\w₹'’\-]+[.,!?:;]*", s)]

def disp(w):
    w = re.sub(r"[.,!?:;\"“”]+$", "", w)
    return w.replace("₹", "RUPEES").upper()

def word_times(a, line):
    ws = words_of(line); n = len(ws)
    hop = int(0.01 * SR); env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    th = env.max() * 0.06; voiced = np.where(env > th)[0]
    s0, s1 = voiced[0], voiced[-1] + 1
    gaps, run = [], None
    for i in range(s0, s1):
        if env[i] <= th: run = i if run is None else run
        else:
            if run is not None and i - run >= 12: gaps.append((run, i))
            run = None
    phrases, cur = [], []
    for i, w in enumerate(ws):
        cur.append(i)
        if re.search(r"[.,!?:;]$", w) and i < n - 1: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    spans = [(s0, s1)]
    if len(phrases) > 1 and len(gaps) >= len(phrases) - 1:
        g = sorted(sorted(gaps, key=lambda g: g[0] - g[1])[:len(phrases) - 1])
        b = [s0] + [x for gg in g for x in gg] + [s1]
        spans = [(b[2 * k], b[2 * k + 1]) for k in range(len(phrases))]
    else: phrases = [list(range(n))]
    out = [None] * n
    for ph, (p0, p1) in zip(phrases, spans):
        wt = [len(re.sub(r"\W", "", ws[i])) + 1.5 for i in ph]; tot = sum(wt); acc = p0
        for i, wv in zip(ph, wt):
            d = (p1 - p0) * wv / tot; out[i] = (acc * 0.01, (acc + d) * 0.01); acc += d
    return ws, out

def chunks(ws, times, emph):
    res, cur = [], []
    for i, w in enumerate(ws):
        d = disp(w)
        if cur and (len(cur) >= 2 or len(" ".join(disp(ws[j]) for j in cur) + d) > 12) and not re.match(r"^\d", d): res.append(cur); cur = []
        cur.append(i)
        if re.search(r"[.,!?:;]$", w): res.append(cur); cur = []
    if cur: res.append(cur)
    em = {e.upper() for e in emph}
    return [dict(words=[(disp(ws[j]), bool(re.search(r"\d", ws[j])) or disp(ws[j]) in em) for j in ch], t0=times[ch[0]][0]) for ch in res]

# ---------------------------------------------------------------- main render
def main():
    path = sys.argv[1]; d = os.path.dirname(path); cfg = json.load(open(path))
    bdir = os.path.join(d, "_build_toon"); os.makedirs(bdir, exist_ok=True)
    ensure_font(); ensure_app_fonts()
    from build_story import ensure_kokoro, tts_text
    k = ensure_kokoro()
    audio, shots, t = [], [], 0.0
    for i, sh in enumerate(cfg["shots"]):
        a, sr = k.create(tts_text(sh["text"]), voice=cfg.get("voice", "af_heart"), speed=float(cfg.get("speed", 1.0)), lang="en-us"); assert sr == SR
        a = np.concatenate([np.zeros(int(LEAD * SR)), a, np.zeros(int(PAD * SR))]).astype(np.float32)
        ws, tm = word_times(a, sh["text"])
        ch = chunks(ws, tm, sh.get("emph", []))
        for cc in ch: cc["t0"] += t
        dur = len(a) / SR
        shots.append(dict(sh, t0=t, dur=dur, caps=ch, speech_end=t + tm[-1][1])); audio.append(a); t += dur
    voice = np.concatenate(audio)
    # whoosh at each cut + light pop under the voice
    rng = np.random.default_rng(1); fx = np.zeros_like(voice)
    for s in (shots[1:] if cfg.get("whoosh", True) else []):
        n = int(0.28 * SR); i0 = int(s["t0"] * SR) - n // 2
        nz = rng.standard_normal(n) * np.hanning(n) * 0.05
        nz = np.convolve(nz, np.ones(8) / 8, "same"); fx[max(0, i0):i0 + n] += nz[:len(fx[max(0, i0):i0 + n])]
    mix = voice + fx
    sf.write(os.path.join(bdir, "voice.wav"), mix / max(1, np.abs(mix).max() / 0.95), SR)
    hop = SR // FPS; env = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, len(voice), hop)])
    env = np.convolve(env / (np.percentile(env, 95) + 1e-6), [0.25, 0.5, 0.25], "same").clip(0, 1)
    total = t; nfr = int(total * FPS)
    rnd = random.Random(7)
    cache = {}
    def scene(name):
        if name not in cache: cache[name] = SCENES[name](random.Random(hash(name) % 1000))
        return cache[name]
    out_mp4 = os.path.join(d, cfg["name"] + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", os.path.join(bdir, "voice.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    calm = cfg.get("motion") == "calm"
    readers = {}
    def vid_frame(si, sh):
        if si not in readers:
            src = sh["video"] if os.path.isabs(sh["video"]) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", sh["video"])
            readers[si] = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", src, "-vf", f"scale={W}:{H},fps={FPS}",
                                            "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE)
        return bytearray(readers[si].stdout.read(W * H * 4))
    def draw_props_caps(c, sh, si, tt, f, cap_y, cx=W / 2):
        for pr in sh.get("props", []):
            ty = pr["type"]
            if ty == "calendar": prop_calendar(c, pr, tt, f, cx)
            elif ty == "thought": prop_thought(c, pr, tt, f)
            elif ty == "icons": prop_icons(c, pr, tt, f)
            elif ty == "sparkles": prop_sparkles(c, tt)
            elif ty == "zzz": prop_zzz(c, pr.get("x", 800), pr.get("y", 700), tt)
            elif ty == "crossdays": prop_crossdays(c, pr, tt, f)
            elif ty == "phone_ui": prop_phone_ui(c, pr, tt, f)
            elif ty == "comment": prop_comment(c, pr, tt, f)
            elif ty == "app": prop_app(c, pr, tt, f)
            elif ty == "card": prop_card(c, pr, tt, f)
        if si == 0 and cfg.get("title"):
            lines = cfg["title"].split("\n")
            for li, ln in enumerate(lines):
                text(c, ln, W / 2, 250 + li * 105, 96, (1, 1, 1), sw=18)
        cur = [cc for cc in sh["caps"] if cc["t0"] <= tt]
        if cur:
            cc = cur[-1]; p = (tt - cc["t0"]) * 7; k2 = 0.55 + 0.55 * min(1, p) if p < 1 else 1 + 0.1 * math.sin(min(1, p - 1) * math.pi) if p < 2 else 1
            c.save(); c.translate(W / 2, cap_y); c.scale(k2, k2)
            c.select_font_face(CAP_FONT); c.set_font_size(118)
            widths = [c.text_extents(w + " ").x_advance for w, _ in cc["words"]]; x = -sum(widths) / 2 + c.text_extents(" ").x_advance / 2
            for (w, em), wd in zip(cc["words"], widths):
                e = c.text_extents(w); text(c, w, x + e.x_advance / 2, 0, 118, (1, 0.86, 0.18) if em else (1, 1, 1), sw=20)
                x += wd
            c.restore()
    thumbs = {}
    blinks = sorted(rnd.uniform(0, total) for _ in range(int(total / 2.8)))
    frame = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for fi in range(nfr):
        tt = fi / FPS
        si = max(j for j, s in enumerate(shots) if s["t0"] <= tt + 1e-6); sh = shots[si]
        f = (tt - sh["t0"]) / sh["dur"]; sc = scene(sh["scene"])
        c = cairo.Context(frame); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(0, 0, 0); c.paint()
        intro = max(0, 1 - (tt - sh["t0"]) * 6)
        z = 1.0 + 0.05 * f + 0.07 * intro ** 2
        pan = (f - 0.5) * (1 if si % 2 else -1)
        if calm:  # one slow continuous push-in, no punch or pan at the cuts (creator-style bedtime reels)
            z = 1.0 + 0.06 * tt / max(total, 1); pan = 0.0
        if sh.get("video"):  # real footage (e.g. a ManifestAI screen recording) instead of the drawn scene
            buf = vid_frame(si, sh)
            vs = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H, W * 4)
            c.set_source_surface(vs, 0, 0); c.paint()
            draw_props_caps(c, sh, si, tt, f, sh.get("cap_y", 1480))
            frame.flush(); ff.stdin.write(bytes(frame.get_data()))
            if si not in thumbs and f >= 0.62:
                frame.write_to_png(os.path.join(bdir, f"shot{si:02d}.png")); thumbs[si] = True
            continue
        c.save(); c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-W / 2, -H * 0.55)
        for layer, par in sc["back"]:
            c.set_source_surface(layer, -160 + pan * 110 * par, 0); c.paint()
        cx, cy, cs = sc["char"]
        moods = sh.get("mood", "happy"); mood = moods if isinstance(moods, str) else moods[0 if f < 0.5 else 1]
        blink = any(0 <= tt - b < 0.12 for b in blinks)
        mouth = float(env[min(fi, len(env) - 1)]) if tt < sh["speech_end"] else 0.0
        pose = sh.get("pose", "down")
        props = sh.get("props", [])
        for pr in props:
            if pr["type"] == "rings": prop_rings(c, cx + pan * 110, cy, tt, f)
        held = None
        if pose == "hold" and any(p["type"] == "notebook" for p in props):
            held = lambda cc: prop_notebook(cc, 0, -385, 0.75)
        if pose == "phone": held = lambda cc: prop_phone_small(cc, 85, -470, 0.9)
        draw_char(c, cx + pan * 110, cy, cs, tt, mood, mouth, blink, pose, held, sh.get("outfit", cfg.get("outfit", "kurta_teal")))
        for layer, par in sc["front"]:
            c.set_source_surface(layer, -160 + pan * 110 * par, 0); c.paint()
        c.restore()
        draw_props_caps(c, sh, si, tt, f, sc["cap_y"], cx)
        frame.flush(); ff.stdin.write(bytes(frame.get_data()))
        if fi == int(0.9 * FPS): frame.write_to_png(os.path.join(bdir, "cover.png"))
        if si not in thumbs and f >= 0.62:
            frame.write_to_png(os.path.join(bdir, f"shot{si:02d}.png")); thumbs[si] = True
    ff.stdin.close(); ff.wait()
    for r in readers.values(): r.kill()
    from PIL import Image
    Image.open(os.path.join(bdir, "cover.png")).convert("RGB").save(os.path.join(d, cfg["name"] + "_Cover.jpg"), quality=90)
    ims = [Image.open(os.path.join(bdir, f"shot{i:02d}.png")).convert("RGB").resize((270, 480)) for i in sorted(thumbs)]
    sheet = Image.new("RGB", (270 * min(5, len(ims)), 480 * ((len(ims) + 4) // 5)))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 5) * 270, (i // 5) * 480))
    sheet.save(os.path.join(bdir, "contact.jpg"), quality=85)
    # files the existing QC tools read (hook_check.py script / seo_check.py)
    json.dump({"name": cfg["name"], "style": "toon", "format": cfg.get("format", "story"), "hook": {"text": cfg["shots"][0]["text"]},
               "beats": [{"text": s["text"]} for s in cfg["shots"][1:]]}, open(os.path.join(d, "script.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({"clips": [], "style": "toon", "duration": round(total, 2), "hook_seconds": round(shots[0]["speech_end"], 2)},
              open(os.path.join(d, "clips.json"), "w"), indent=1)
    print(out_mp4, round(total, 2), "s")

if __name__ == "__main__":
    main()
