"""Render one SpiceBox reel.
Usage: python3 spicebox/tools/render_reel.py spicebox/daily/YYYY-MM-DD/reel.json
Writes reel.mp4 (1080x1920, 30 fps, h264 + silent aac) and contact.jpg (6 frames) next to reel.json.
reel.json = {"name":"SpiceBox","scenes":[{"bg":"dark|light|gold","dur":seconds,"brand":true|false,"html":"..."}]}
"""
import asyncio, json, os, sys, shutil, subprocess, tempfile
from playwright.async_api import async_playwright
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
def chrome():
    for p in ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]:
        if os.path.exists(p): return p
    return None
async def main(path):
    reel = json.load(open(path)); out = os.path.dirname(os.path.abspath(path))
    tmp = tempfile.mkdtemp()
    async with async_playwright() as p:
        exe = chrome()
        b = await (p.chromium.launch(executable_path=exe) if exe else p.chromium.launch())
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + os.path.join(HERE, "engine.html"))
        total = await pg.evaluate("r=>load(r)", reel)
        await pg.evaluate("document.fonts.ready")
        n = int(total * FPS)
        for i in range(n):
            await pg.evaluate(f"render({i/FPS})")
            await pg.screenshot(path=f"{tmp}/{i:05d}.jpg", type="jpeg", quality=92)
        await b.close()
    mp4 = os.path.join(out, "reel.mp4")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{tmp}/%05d.jpg","-f","lavfi","-i","anullsrc=r=44100:cl=stereo",
        "-shortest","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",mp4], check=True)
    picks = [int(n*f) for f in (0.08,0.25,0.42,0.58,0.75,0.95)]
    ins = sum([["-i", f"{tmp}/{k:05d}.jpg"] for k in picks], [])
    subprocess.run(["ffmpeg","-y","-loglevel","error",*ins,"-filter_complex","hstack=6,scale=2400:-1",os.path.join(out,"contact.jpg")], check=True)
    shutil.rmtree(tmp)
    print(f"OK {mp4} {total:.1f}s {n} frames")
asyncio.run(main(sys.argv[1]))
