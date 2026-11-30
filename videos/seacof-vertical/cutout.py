"""Cut the generated product shots out of their white backgrounds (flood fill from the border)."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from collections import deque
names = ["mailers", "tape", "cup", "foodbox", "bag", "bubble"]
TOL = {"mailers": 6, "bubble": 5}
sheet = Image.new("RGB", (512 * 3, 512 * 2), (244, 241, 234))
for k, n in enumerate(names):
    im = Image.open(f"assets/raw/{n}.png").convert("RGB"); a = np.asarray(im).astype(int); H, W, _ = a.shape
    tol = TOL.get(n, 14)
    bgc = a[2, 2]
    near = (np.abs(a - bgc).max(axis=2) <= tol)
    seen = np.zeros((H, W), bool); q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if near[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if near[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    if n == "tape" and near[H // 2, W // 2]: seen[H // 2, W // 2] = True; q.append((H // 2, W // 2))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and near[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; q.append((yy, xx))
    alpha = Image.fromarray(((~seen) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA"); out.putalpha(alpha)
    bb = alpha.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop(bb)
    out.save(f"assets/img/{n}.png"); print(n, out.size, "kept %.0f%%" % (100 * (~seen).mean()))
    t = out.copy(); t.thumbnail((440, 440)); sheet.paste(t, ((k % 3) * 512 + 36, (k // 3) * 512 + 36), t)
sheet.save(sys.argv[1], quality=88)
