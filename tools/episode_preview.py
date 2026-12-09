"""Lay out every OVERTIME Ep.1 still as an 800 px webtoon scroll, following SHOTLIST set order.

Usage: python episode_preview.py <panels_dir> <out_dir>
Writes out_dir/ep1_part1.jpg, part2, ... (JPEG height limit), no lettering.
Video sets show their start frame with a play badge.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

W, PAD, GUT, BG = 800, 24, 60, (14, 14, 16)
d, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

# (kind, frames, caption-band text)  kind: cin | grid | vid | trans
SETS = [
    ("cin", ["0.1"]), ("vid", ["0.2v"]), ("grid", ["0.3a", "0.3b", "0.3c"]), ("trans", []),
    ("grid", ["1.1a", "1.1b", "1.1c"]), ("grid", ["1.2a", "1.2b", "1.2c"]), ("grid", ["1.3a", "1.3b", "1.3c"]), ("vid", ["1.4v"]),
    ("cin", ["2.1"]), ("grid", ["2.2a", "2.2b", "2.2c", "2.2d"]), ("grid", ["2.3a", "2.3b"]), ("vid", ["2.4v"]),
    ("cin", ["3.1"]), ("grid", ["3.2a", "3.2b", "3.2c"]), ("vid", ["3.3v"]), ("cin", ["3.4"]),
    ("grid", ["4.1a", "4.1b", "4.1c"]), ("cin", ["4.2"]), ("grid", ["4.3a", "4.3b"]),
    ("grid", ["5.1a", "5.1b", "5.1c"]), ("cin", ["5.2"]), ("grid", ["5.3a", "5.3b"]),
    ("grid", ["6.1a", "6.1b", "6.1c", "6.1d"]), ("vid", ["6.2v"]), ("cin", ["6.3"]),
    ("cin", ["7.1"]), ("grid", ["7.2a", "7.2b", "7.2c"]), ("grid", ["7.3a", "7.3b"]), ("vid", ["7.4 (existing clip)"]), ("cin", ["7.5"]),
    ("vid", ["8.1 (existing clip)"]), ("grid", ["8.2a", "8.2b"]),
    ("grid", ["9.1a", "9.1b"]), ("cin", ["9.2"]), ("vid", ["9.3v"]), ("trans", []),
]
CLIP = Path(sys.argv[1]).parent / "refs" / "fight_clip_10s.mp4"


def img(name, width):
    p = d / f"{name}.png"
    im = Image.open(p).convert("RGB")
    # trim letterbox bars that some 21:9 renders came back with
    bbox = Image.eval(im.convert("L"), lambda v: 255 if v > 12 else 0).getbbox()
    if bbox:
        im = im.crop(bbox)
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def frame(im, b=3):
    f = Image.new("RGB", (im.width + 2 * b, im.height + 2 * b), (232, 232, 232))
    f.paste(im, (b, b))
    return f


def badge(im):
    dr = ImageDraw.Draw(im)
    cx, cy, r = im.width // 2, im.height // 2, 42
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0), outline=(255, 255, 255), width=4)
    dr.polygon([(cx - 14, cy - 22), (cx - 14, cy + 22), (cx + 24, cy)], fill=(255, 255, 255))
    return im


def clip_frame(t):
    import subprocess, tempfile
    tmp = Path(tempfile.gettempdir()) / f"ot_clip_{t}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(CLIP), "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB")
    return im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)


def grid(names):
    ims = []
    inner = W - 2 * PAD
    if len(names) == 2:
        a, b = img(names[0], int(inner * 0.56)), img(names[1], int(inner * 0.56))
        h = max(a.height, 120 + b.height)
        c = Image.new("RGB", (W, h + 10), BG)
        c.paste(frame(a), (PAD, 0)); c.paste(frame(b), (W - PAD - b.width - 6, 120))
        return c
    first = frame(img(names[0], inner - 6))
    rest = names[1:]
    blocks = [first]
    for i in range(0, len(rest), 2):
        pair = rest[i:i + 2]
        if len(pair) == 1:
            blocks.append(frame(img(pair[0], inner - 6)))
        else:
            a, b = frame(img(pair[0], int(inner * 0.49))), frame(img(pair[1], int(inner * 0.49)))
            h = max(a.height, 90 + b.height)
            c = Image.new("RGB", (W - 2 * PAD, h), BG)
            c.paste(a, (0, 0)); c.paste(b, (c.width - b.width, 90))
            blocks.append(c)
    H = sum(b.height for b in blocks) + 24 * (len(blocks) - 1)
    c = Image.new("RGB", (W, H), BG)
    y = 0
    for b in blocks:
        c.paste(b, (PAD, y)); y += b.height + 24
    return c


parts, cur, cur_h, LIMIT = [], [], 0, 30000
for kind, names in SETS:
    if kind == "cin":
        blk = img(names[0], W)
    elif kind == "vid":
        if names[0].startswith("7.4"):
            blk = badge(clip_frame(2))
        elif names[0].startswith("8.1"):
            blk = badge(clip_frame(8))
        else:
            blk = badge(img(names[0], W))
    elif kind == "grid":
        blk = grid(names)
    else:
        blk = Image.new("RGB", (W, 160), (0, 0, 0))
        ImageDraw.Draw(blk).rectangle([W // 2 - 160, 60, W // 2 + 160, 100], outline=(90, 90, 90), width=2)
    if cur_h + blk.height + GUT > LIMIT:
        parts.append(cur); cur, cur_h = [], 0
    cur.append(blk); cur_h += blk.height + GUT
parts.append(cur)

for i, blocks in enumerate(parts, 1):
    H = sum(b.height for b in blocks) + GUT * (len(blocks) + 1)
    c = Image.new("RGB", (W, H), BG)
    y = GUT
    for b in blocks:
        c.paste(b, (0, y)); y += b.height + GUT
    p = out / f"ep1_part{i}.jpg"
    c.save(p, quality=82)
    print(p, c.size)
