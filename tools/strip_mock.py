"""Assemble the OVERTIME style-test images into an 800 px wide webtoon scroll strip.

Usage: python strip_mock.py <style_test_dir> <out.jpg>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

W = 800          # webtoon column width
PAD = 24         # side gutter
GUT = 70         # gutter between sets
BG = (14, 14, 16)

src = Path(sys.argv[1])
out = Path(sys.argv[2])


def load(name, width):
    im = Image.open(src / name).convert("RGB")
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)


def framed(im, border=3):
    f = Image.new("RGB", (im.width + 2 * border, im.height + 2 * border), (235, 235, 235))
    f.paste(im, (border, border))
    return f


blocks = []  # (image, x, y_offset_within_block) collected per set

# Set 6.3: CIN-W, full bleed
hero = load("s6_3_hero_shot.png", W)

# Set 7.2: GRID, three frames: wide charge, then staggered stance + collision
charge = framed(load("s7_2a_charge.png", W - 2 * PAD - 6))
stance = framed(load("s7_2b_brody_stance.png", 340))
collide = framed(load("s7_2c_collision.png", 420))

grid_h = charge.height + 30 + max(stance.height, 160 + collide.height)
grid = Image.new("RGB", (W, grid_h), BG)
grid.paste(charge, (PAD, 0))
y2 = charge.height + 30
grid.paste(stance, (PAD, y2))
grid.paste(collide, (W - PAD - collide.width, y2 + 160))

# transition band
band = Image.new("RGB", (W, 120), (0, 0, 0))

total = GUT + band.height + GUT + hero.height + GUT * 2 + grid.height + GUT
canvas = Image.new("RGB", (W, total), BG)
y = GUT
canvas.paste(band, (0, y)); y += band.height + GUT
canvas.paste(hero, (0, y)); y += hero.height + GUT * 2
canvas.paste(grid, (0, y))

# mark lettering-free caption space on the band (no text is baked into art)
d = ImageDraw.Draw(canvas)
d.rectangle([W // 2 - 150, GUT + 40, W // 2 + 150, GUT + 80], outline=(90, 90, 90), width=2)

canvas.save(out, quality=88)
print(out, canvas.size)
