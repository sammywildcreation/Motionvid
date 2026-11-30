"""Procedural textures for the Seacof film (nothing here comes from the website)."""
import numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(21)
# kraft cardboard: warm base, soft mottling, fine horizontal fibres
S = 680
base = np.array([201, 160, 112], float)
mott = np.array(Image.fromarray((rng.random((S // 8, S // 8)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), float) / 255 - 0.5
fib = np.array(Image.fromarray((rng.random((S, S // 24)) * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR), float) / 255 - 0.5
grain = rng.normal(0, 1, (S, S))
v = mott * 26 + fib * 16 + grain * 5
img = np.clip(base[None, None, :] + v[..., None] * np.array([1.0, 0.92, 0.8]), 0, 255).astype(np.uint8)
Image.fromarray(img).save("assets/tex/kraft.png")
# deep navy ground with a soft pool of light and film grain
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(float)
d = np.clip(np.sqrt(((xx - 960) / 1250) ** 2 + ((yy - 500) / 760) ** 2), 0, 1)
a, b = np.array([20, 54, 108], float), np.array([5, 17, 40], float)
g = a[None, None, :] * (1 - d[..., None] ** 1.3) + b[None, None, :] * d[..., None] ** 1.3
g += rng.normal(0, 2.2, (H, W, 1))
Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).save("assets/tex/navy.png")
# warm paper ground for the end card
c1, c2 = np.array([250, 247, 240], float), np.array([236, 229, 216], float)
p = c1[None, None, :] * (1 - d[..., None] ** 1.5) + c2[None, None, :] * d[..., None] ** 1.5 + rng.normal(0, 1.6, (H, W, 1))
Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).save("assets/tex/paper.png")
# soft contact shadow
s = 600
sy, sx = np.mgrid[0:s // 3, 0:s].astype(float)
al = np.clip(1 - np.sqrt(((sx - s / 2) / (s / 2)) ** 2 + ((sy - s / 6) / (s / 6)) ** 2), 0, 1) ** 1.6
sh = np.zeros((s // 3, s, 4), np.uint8); sh[..., 3] = (al * 190).astype(np.uint8)
Image.fromarray(sh).save("assets/tex/shadow.png")
# print pattern in the brand colours (my own geometry): quarter/half circles on cream
N, Y, T, C = "#0b2550", "#f7c744", "#087c74", "#f4f1ea"
cells = []
shapes = [
    lambda x, y, c: f'<path d="M{x} {y+85} A85 85 0 0 1 {x+85} {y} L{x+85} {y+85} Z" fill="{c}"/>',
    lambda x, y, c: f'<circle cx="{x+42.5}" cy="{y+42.5}" r="30" fill="{c}"/>',
    lambda x, y, c: f'<path d="M{x} {y} L{x+85} {y} A85 85 0 0 1 {x} {y+85} Z" fill="{c}"/>',
    lambda x, y, c: f'<path d="M{x} {y+42.5} A42.5 42.5 0 0 1 {x+85} {y+42.5} Z" fill="{c}"/>',
    lambda x, y, c: f'<rect x="{x}" y="{y}" width="85" height="85" fill="{c}"/>',
]
cols = [N, T, Y, N, T]
for r in range(4):
    for q in range(4):
        i = (r * 3 + q * 2 + (r * q) % 3) % 5
        cells.append(shapes[i](q * 85, r * 85, cols[(r + q * 2) % 5]))
open("assets/tex/pattern.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="340" height="340" viewBox="0 0 340 340"><rect width="340" height="340" fill="{C}"/>{"".join(cells)}</svg>')
print("ok")
