"""Download OVERTIME panels listed in panels/urls.tsv and build per-scene contact sheets.

Usage: python fetch_and_contact.py <panels_dir>
Writes <panels_dir>/<frame>.png (skips existing) and <panels_dir>/contact/S<n>.jpg.
"""
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

d = Path(sys.argv[1])
rows = [l.split("\t") for l in (d / "urls.tsv").read_text().splitlines() if l.strip()]
for frame, url in rows:
    out = d / f"{frame}.png"
    if not out.exists():
        urllib.request.urlretrieve(url.strip(), out)

(d / "contact").mkdir(exist_ok=True)
frames = sorted({f for f, _ in rows}, key=lambda s: (int(s.split(".")[0]), s.split(".")[1]))
by_scene = {}
for f in frames:
    by_scene.setdefault(f.split(".")[0], []).append(f)

TH = 300  # thumb height
for scene, fs in by_scene.items():
    thumbs = []
    for f in fs:
        im = Image.open(d / f"{f}.png").convert("RGB")
        w = round(im.width * TH / im.height)
        t = im.resize((w, TH), Image.LANCZOS)
        ImageDraw.Draw(t).rectangle([0, 0, 70, 26], fill=(0, 0, 0))
        ImageDraw.Draw(t).text((6, 6), f, fill=(255, 255, 0))
        thumbs.append(t)
    # wrap rows at 1600 px
    rows_, cur, cw = [], [], 0
    for t in thumbs:
        if cur and cw + t.width > 1600:
            rows_.append(cur); cur, cw = [], 0
        cur.append(t); cw += t.width + 8
    rows_.append(cur)
    W = max(sum(t.width + 8 for t in r) for r in rows_)
    sheet = Image.new("RGB", (W, len(rows_) * (TH + 8)), (20, 20, 20))
    y = 0
    for r in rows_:
        x = 0
        for t in r:
            sheet.paste(t, (x, y)); x += t.width + 8
        y += TH + 8
    sheet.save(d / "contact" / f"S{scene}.jpg", quality=85)
    print("S" + scene, len(fs))
