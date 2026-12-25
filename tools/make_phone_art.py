"""Builds img/room-tall.webp (first screen on phones) from img/room.webp, and the torn paper edge.
Run from the project folder: python tools/make_phone_art.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

room = np.asarray(Image.open("img/room.webp").convert("RGB")).astype(float)
left, right, cut, extra = 84, 1166, 300, 620

# The wall has vertical stripes, so it can grow upwards: blend the row above and below the cut.
part = room[:, left:right]
above = part[cut - 40:cut].mean(axis=0)
below = part[cut:cut + 40].mean(axis=0)
t = np.linspace(0, 1, extra)[:, None, None]
wall = above[None] * (1 - t) + below[None] * t
grain = np.random.default_rng(2).normal(128, 60, (extra * 2, wall.shape[1] * 2)).clip(0, 255).astype("uint8")
grain = Image.fromarray(grain).filter(ImageFilter.GaussianBlur(1.4)).resize((wall.shape[1], extra // 6)).resize((wall.shape[1], extra))
grain = np.asarray(grain).astype(float)
wall += ((grain - grain.mean()) / grain.std() * 1.5)[..., None]
tall = np.concatenate([part[:cut], wall, part[cut:]])
for y in (cut, cut + extra):  # hide the two joins
    band = tall[y - 14:y + 14]
    soft = np.linspace(band[0], band[-1], 28)
    tall[y - 14:y + 14] = band * 0.35 + soft * 0.65
Image.fromarray(tall.clip(0, 255).astype("uint8")).save("img/room-tall.webp", quality=84, method=6)
print("room-tall", tall.shape)

# Torn edge: a mask that repeats sideways.
rng = np.random.default_rng(11)
w, h = 1200, 22
x = np.arange(w)
line = sum(a * np.sin(2 * np.pi * k * x / w + rng.uniform(0, 6.28)) for k, a in ((2, 2.2), (5, 1.8), (11, 1.4), (23, 1.1), (47, .9), (90, .6)))
line = h / 2 + line
edge = Image.new("L", (w * 2, h * 2))
points = [(i * 2, line[i] * 2) for i in x] + [(w * 2, line[0] * 2), (w * 2, h * 2), (0, h * 2)]
ImageDraw.Draw(edge).polygon(points, fill=255)
mask = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
mask.putalpha(edge)
mask.quantize(8, method=2).save("img/torn.png", optimize=True)
