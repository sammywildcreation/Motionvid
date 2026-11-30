"""Cinematic soundtrack for the Seacof film: voice, slow felt-piano motif with reverb, low pulse, soft sfx."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent
T = json.loads(re.search(r"window\.T\s*=\s*(\{.*\});", (ROOT / "assets/timing.js").read_text(), re.S).group(1))
SR = 44100; DUR = T["duration"]; N = int(SR * DUR); rng = np.random.default_rng(9)
dry = np.zeros(N); low = np.zeros(N); sfx = np.zeros(N); voice = np.zeros(N)
tt = lambda n: np.arange(n) / SR
lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
def put(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]; buf[i:i + len(sig)] += sig * g
def piano(f, length=3.2, vel=1.0):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for k, a in enumerate([1, 0.5, 0.22, 0.1, 0.05], 1):
        s += a * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.1 + 0.7 * k))
    return s * np.minimum(t / 0.008, 1) * vel
def sub(f, length):
    t = tt(int(length * SR)); return np.sin(2 * np.pi * f * t) * np.clip(np.minimum(t / 0.6, 1) * np.minimum((length - t) / 0.8, 1), 0, 1)
def pulse(f):
    t = tt(int(0.5 * SR)); return np.sin(2 * np.pi * (f + 30 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
def strings(freqs, length):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for f in freqs:
        for d in (-0.8, -0.3, 0.3, 0.8): s += np.sin(2 * np.pi * (f + d) * t + rng.uniform(0, 6.28)) + 0.3 * np.sin(4 * np.pi * (f + d) * t)
    return s / (len(freqs) * 4) * np.clip(np.minimum(t / 1.2, 1) * np.minimum((length - t) / 1.2, 1), 0, 1)
def air(length):
    t = tt(int(length * SR)); return lp(rng.standard_normal(len(t)), 6) * np.sin(np.pi * t / length) ** 2
def thud():
    t = tt(int(0.5 * SR)); return np.sin(2 * np.pi * (55 + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 10) + lp(rng.standard_normal(len(t)), 12) * np.exp(-t * 40) * 0.5
def tap():
    t = tt(int(0.08 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 4) - lp(n, 20)) * np.exp(-t * 60)
def hit():
    t = tt(int(2.2 * SR)); return np.sin(2 * np.pi * (34 + 50 * np.exp(-t * 7)) * t) * np.exp(-t * 2) + lp(rng.standard_normal(len(t)), 40) * np.exp(-t * 3) * 0.6
# harmony: D minor → Bb → F → C, one chord per 4 s; motif on top
A4 = 440.0; n = lambda semis: A4 * 2 ** (semis / 12)
CH = [([-19, -12, -7, -4], -31), ([-23, -11, -7, -4], -35), ([-16, -9, -4, 0], -28), ([-21, -9, -5, -2], -33)]
MOTIF = [[5, 8, 12, 8], [5, 10, 13, 10], [8, 12, 15, 12], [7, 10, 14, 10]]
bar = 0
while bar * 4.0 < DUR - 1:
    t0 = bar * 4.0; ch, root = CH[bar % 4]; full = T["film"] <= t0 < T["end"]
    put(low, sub(n(root), 4.4), t0, 0.5)
    put(dry, strings([n(c) for c in ch[1:]], 4.6), t0, 0.16 if full else 0.1)
    put(dry, piano(n(ch[0]), 4, 0.8), t0, 0.5); put(dry, piano(n(ch[2]), 4, 0.6), t0 + 0.02, 0.35)
    for i, m in enumerate(MOTIF[bar % 4]):
        if full or i in (0, 2): put(dry, piano(n(m), 3, 0.7), t0 + i * 1.0 + (0.5 if i % 2 else 0), 0.42)
    if full:
        for b in range(8): put(low, pulse(n(root + 12)), t0 + b * 0.5, 0.16 if b % 2 == 0 else 0.07)
    bar += 1
# reverb: convolve the dry bus with decaying noise (FFT)
ir_t = tt(int(2.6 * SR)); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.4); ir = lp(ir, 3); ir /= np.sqrt(np.sum(ir ** 2))
L = 1 << int(np.ceil(np.log2(N + len(ir)))); wet = np.fft.irfft(np.fft.rfft(dry, L) * np.fft.rfft(ir, L), L)[:N]
music = dry * 0.75 + wet * 0.5 + low
# sfx
for k in ("s2", "film", "list", "stack", "deliver", "end"): put(sfx, air(0.9), T[k] - 0.5, 0.22)
for v in T["vig"]: put(sfx, tap(), v, 0.35)
for i in T["items"]: put(sfx, tap(), i, 0.3)
put(sfx, thud(), T["close"], 0.5); put(sfx, hit(), T["print"], 0.5); put(sfx, thud(), T["stamp"], 0.55)
for i in range(18): put(sfx, thud(), T["drops"] + i * 0.1 + 0.28, 0.2)
put(sfx, hit(), T["end"], 0.6); put(sfx, hit(), T["film"], 0.35)
spans = []
for k, start in T["vo"].items():
    d, sr = sf.read(str(ROOT / f"assets/vo/line{k}.wav"))
    if d.ndim > 1: d = d.mean(axis=1)
    if sr != SR: d = np.interp(np.arange(int(len(d) * SR / sr)) / SR, np.arange(len(d)) / sr, d)
    d = d / (np.max(np.abs(d)) + 1e-9); d = d - lp(d, 220)
    put(voice, d, start); spans.append((start, start + len(d) / SR))
vwet = np.fft.irfft(np.fft.rfft(voice, L) * np.fft.rfft(ir, L), L)[:N]
duck = np.ones(N)
for a, z in spans: duck[int(max(a - 0.15, 0) * SR): int(min(z + 0.25, DUR) * SR)] = 0.42
duck = lp(duck, int(0.15 * SR))
mono = music / (np.max(np.abs(music)) + 1e-9) * 0.62 * duck + sfx * 0.6 + voice * 0.92 + vwet * 0.05
mono *= np.clip(tt(N) / 0.8, 0, 1) * np.clip((DUR - tt(N)) / 2.5, 0, 1)
# gentle stereo width from the reverb tail
side = np.roll(wet, int(0.011 * SR)) * 0.12 * duck
st = np.stack([mono + side, mono - side], axis=1); st = np.tanh(st * 1.05); st = st / (np.max(np.abs(st)) + 1e-9) * 0.9
out = ROOT / "assets/audio/mix.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True)
out.unlink(); print([(round(a, 2), round(z, 2)) for a, z in spans])
