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
crossdays, phone_ui (lines), comment (text).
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
    vgrad(c, 0, H, [(0, (0.33, 0.20, 0.55)), (1, (0.85, 0.45, 0.62))])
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

SCENES = dict(office=scene_office, balcony=scene_balcony, path=scene_path, room_night=scene_room_night, desk=scene_desk, room_morning=scene_room_morning, phone=scene_phone)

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

def draw_char(c, x, y, s, t, mood, mouth, blink, pose, held=None):
    c.save(); c.translate(x, y + 6 * math.sin(t * 2.6)); c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    ell(c, 0, 4, 170, 26); rgb(c, (0, 0, 0), .18); c.fill()
    for side in (-1, 1):                                                   # legs + sandals
        rr(c, side * 38 - 21, -160, 42, 160, 18); fs(c, LEG, 6)
        ell(c, side * 46, -4, 34, 15); fs(c, (0.55, 0.30, 0.18), 5)
    c.move_to(-58, -470); c.line_to(58, -470); c.curve_to(110, -380, 140, -250, 145, -150)   # kurta
    c.curve_to(60, -130, -60, -130, -145, -150); c.curve_to(-140, -250, -110, -380, -58, -470); c.close_path(); fs(c, KURTA, 7)
    c.move_to(-145, -150); c.curve_to(-60, -130, 60, -130, 145, -150); c.line_to(141, -185); c.curve_to(60, -165, -60, -165, -141, -185); c.close_path(); fs(c, KBORD, 5)
    for k in range(5): c.arc(-90 + k * 45, -162, 6, 0, TAU); rgb(c, (0.85, 0.25, 0.3)); c.fill()
    c.move_to(-62, -468); c.line_to(-20, -468); c.line_to(130, -230); c.line_to(95, -200); c.close_path(); fs(c, DUP, 5)  # dupatta
    arms = [arm_pts(pose, sd, t) for sd in (-1, 1)]
    for a in arms: limb(c, [a[0], a[1]], KURTA, 40); limb(c, [a[1], a[2]], SKIN, 32)
    if held: held(c)
    for a in arms: c.arc(a[2][0], a[2][1], 24, 0, TAU); fs(c, SKIN, 6)
    rr(c, -22, -515, 44, 60, 10); fs(c, SKIN_D, 6)                          # neck
    tilt = 0.05 * math.sin(t * 1.7) + (0.12 if mood == "think" else 0) - (0.06 if mood == "sad" else 0)
    c.save(); c.translate(0, -500); c.rotate(tilt); c.translate(0, 500)
    ell(c, 0, -655, 172, 170); fs(c, HAIR, 7)                               # back hair
    c.arc(0, -838, 72, 0, TAU); fs(c, HAIR, 7); ell(c, 0, -790, 60, 16); fs(c, (0.95, 0.35, 0.45), 5)  # bun + band
    for sd in (-1, 1): c.arc(sd * 150, -625, 24, 0, TAU); fs(c, SKIN, 6); c.arc(sd * 152, -585, 11, 0, TAU); fs(c, KBORD, 4)
    ell(c, 0, -630, 150, 140); fs(c, SKIN, 7)                               # face
    c.move_to(-152, -640); c.curve_to(-150, -820, 150, -820, 152, -640)    # fringe
    c.curve_to(120, -700, 60, -735, 8, -705); c.curve_to(-50, -740, -120, -700, -152, -640); c.close_path(); fs(c, HAIR, 0)
    c.arc(0, -672, 7, 0, TAU); rgb(c, (0.85, 0.1, 0.15)); c.fill()        # bindi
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
    text(c, pr.get("text", "DAY ?"), 0, -10, 90, (0.90, 0.25, 0.30))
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
    ensure_font()
    from build_story import ensure_kokoro, tts_text
    k = ensure_kokoro()
    audio, shots, t = [], [], 0.0
    for i, sh in enumerate(cfg["shots"]):
        a, sr = k.create(tts_text(sh["text"]), voice="af_heart", speed=1.0, lang="en-us"); assert sr == SR
        a = np.concatenate([np.zeros(int(LEAD * SR)), a, np.zeros(int(PAD * SR))]).astype(np.float32)
        ws, tm = word_times(a, sh["text"])
        ch = chunks(ws, tm, sh.get("emph", []))
        for cc in ch: cc["t0"] += t
        dur = len(a) / SR
        shots.append(dict(sh, t0=t, dur=dur, caps=ch, speech_end=t + tm[-1][1])); audio.append(a); t += dur
    voice = np.concatenate(audio)
    # whoosh at each cut + light pop under the voice
    rng = np.random.default_rng(1); fx = np.zeros_like(voice)
    for s in shots[1:]:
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
        draw_char(c, cx + pan * 110, cy, cs, tt, mood, mouth, blink, pose, held)
        for layer, par in sc["front"]:
            c.set_source_surface(layer, -160 + pan * 110 * par, 0); c.paint()
        c.restore()
        for pr in props:
            ty = pr["type"]
            if ty == "calendar": prop_calendar(c, pr, tt, f, cx)
            elif ty == "thought": prop_thought(c, pr, tt, f)
            elif ty == "icons": prop_icons(c, pr, tt, f)
            elif ty == "sparkles": prop_sparkles(c, tt)
            elif ty == "zzz": prop_zzz(c, pr.get("x", 800), pr.get("y", 700), tt)
            elif ty == "crossdays": prop_crossdays(c, pr, tt, f)
            elif ty == "phone_ui": prop_phone_ui(c, pr, tt, f)
            elif ty == "comment": prop_comment(c, pr, tt, f)
        if si == 0 and cfg.get("title"):
            lines = cfg["title"].split("\n")
            for li, ln in enumerate(lines):
                text(c, ln, W / 2, 250 + li * 105, 96, (1, 1, 1), sw=18)
        cur = [cc for cc in sh["caps"] if cc["t0"] <= tt]
        if cur:
            cc = cur[-1]; p = (tt - cc["t0"]) * 7; k2 = 0.55 + 0.55 * min(1, p) if p < 1 else 1 + 0.1 * math.sin(min(1, p - 1) * math.pi) if p < 2 else 1
            c.save(); c.translate(W / 2, sc["cap_y"]); c.scale(k2, k2)
            c.select_font_face(CAP_FONT); c.set_font_size(118)
            widths = [c.text_extents(w + " ").x_advance for w, _ in cc["words"]]; x = -sum(widths) / 2 + c.text_extents(" ").x_advance / 2
            for (w, em), wd in zip(cc["words"], widths):
                e = c.text_extents(w); text(c, w, x + e.x_advance / 2, 0, 118, (1, 0.86, 0.18) if em else (1, 1, 1), sw=20)
                x += wd
            c.restore()
        frame.flush(); ff.stdin.write(bytes(frame.get_data()))
        if fi == int(0.9 * FPS): frame.write_to_png(os.path.join(bdir, "cover.png"))
        if si not in thumbs and f >= 0.62:
            frame.write_to_png(os.path.join(bdir, f"shot{si:02d}.png")); thumbs[si] = True
    ff.stdin.close(); ff.wait()
    from PIL import Image
    Image.open(os.path.join(bdir, "cover.png")).convert("RGB").save(os.path.join(d, cfg["name"] + "_Cover.jpg"), quality=90)
    ims = [Image.open(os.path.join(bdir, f"shot{i:02d}.png")).convert("RGB").resize((270, 480)) for i in sorted(thumbs)]
    sheet = Image.new("RGB", (270 * min(5, len(ims)), 480 * ((len(ims) + 4) // 5)))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 5) * 270, (i // 5) * 480))
    sheet.save(os.path.join(bdir, "contact.jpg"), quality=85)
    # files the existing QC tools read (hook_check.py script / seo_check.py)
    json.dump({"name": cfg["name"], "style": "toon", "hook": {"text": cfg["shots"][0]["text"]},
               "beats": [{"text": s["text"]} for s in cfg["shots"][1:]]}, open(os.path.join(d, "script.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({"clips": [], "style": "toon", "duration": round(total, 2), "hook_seconds": round(shots[0]["speech_end"], 2)},
              open(os.path.join(d, "clips.json"), "w"), indent=1)
    print(out_mp4, round(total, 2), "s")

if __name__ == "__main__":
    main()
