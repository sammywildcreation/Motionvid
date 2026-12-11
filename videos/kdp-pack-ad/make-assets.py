"""Build timing.js, the background plate, blurred contents crop and the final audio mix.
usage: python3 make-assets.py <timing.json> <voice.wav> <contents.jpg full page> <project dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageFilter, ImageDraw
tj, voice, contents, P = sys.argv[1:5]
T = json.load(open(tj))
W = T["words"]
# caption text fixes
for i, w in enumerate(W):
    if w["w"] == "it." and i < len(W) - 1: w["w"] = "it"
    if w["w"] == "and" and W[i-1]["w"].endswith("."): w["w"] = "And"
    if w["w"] == "₦4,500": w["w"] = "4,500"
SC = [0, 3.92, 6.80, 11.28, 14.90, 21.40, 24.68, 29.52, 34.44]
DUR = 37.2
open(P + "/assets/timing.js", "w").write("window.T = " + json.dumps({"dur": DUR, "sc": SC, "words": W}, ensure_ascii=False) + ";\n")

# background plate + glow blobs
bg = Image.new("RGB", (1080, 1920))
px = np.zeros((1920, 1080, 3), np.float32)
y = np.linspace(0, 1, 1920)[:, None]
top, bot = np.array([13, 27, 74.]), np.array([5, 10, 32.])
px[:] = (top * (1 - y) + bot * y)[:, None, :] if False else (top[None, None, :] * (1 - y[..., None]) + bot[None, None, :] * y[..., None])
Image.fromarray(px.astype(np.uint8)).save(P + "/assets/img/bg.png")
def blob(name, rgb, size=1400):
    g = np.linspace(-1, 1, size); r = np.sqrt(g[None, :]**2 + g[:, None]**2)
    a = np.clip(1 - r, 0, 1)**2.2
    im = np.zeros((size, size, 4), np.uint8); im[..., :3] = rgb; im[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(im).save(P + "/assets/img/" + name)
blob("blob-a.png", (40, 96, 255)); blob("blob-b.png", (0, 190, 200)); blob("blob-c.png", (255, 212, 0), 900)

# contents crop, with the two chapter titles that read as sales/ranking claims blurred
im = Image.open(contents).convert("RGB")
for (x0, y0, x1, y1) in [(360, 384, 830, 438), (360, 1018, 930, 1072)]:
    reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(11)); im.paste(reg, (x0, y0))
im.crop((120, 130, 1200, 1180)).save(P + "/assets/img/toc.jpg", quality=92)

# audio: voice + quiet whooshes
v, sr = sf.read(voice, dtype="float32")
n = int(DUR * sr); mix = np.zeros(n, np.float32); mix[:min(n, len(v))] = v[:n]
rng = np.random.default_rng(7)
def whoosh(d=0.42, peak=0.045):
    m = int(d * sr); x = rng.standard_normal(m).astype(np.float32); t = np.linspace(0, 1, m)
    # swept band-pass via two one-pole filters with moving cutoff
    out = np.zeros(m, np.float32); lp = 0.0; hp = 0.0
    fc = 500 + 3800 * np.sin(np.pi * t)**1.5
    for i in range(m):
        a = min(1.0, 2 * np.pi * fc[i] / sr); lp += a * (x[i] - lp); hp += a * 0.25 * (lp - hp); out[i] = lp - hp
    env = np.sin(np.pi * t)**2.5
    out *= env; return out / np.abs(out).max() * peak
def thump(peak=0.09):
    m = int(0.22 * sr); t = np.arange(m) / sr
    return (np.sin(2 * np.pi * (95 * t - 110 * t * t)) * np.exp(-t * 20) * peak).astype(np.float32)
def put(sig, at):
    i = int(at * sr); j = min(n, i + len(sig)); mix[i:j] += sig[:j - i]
for s in SC[1:]: put(whoosh(), s - 0.2)
put(whoosh(0.3, 0.035), 2.2)
price = next(w["s"] for w in W if w["w"] == "4,500")
put(thump(), price)
sf.write(P + "/assets/audio/mix.wav", mix, sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", P + "/assets/audio/mix.wav", "-c:a", "aac", "-b:a", "192k", P + "/assets/audio/mix.m4a"], check=True)
print("ok", DUR, price)
