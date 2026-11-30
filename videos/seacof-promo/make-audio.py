"""Soundtrack for the Seacof promo: voice + warm music bed + light sfx, music ducked under voice.
Reads assets/timing.js. Writes assets/audio/mix.m4a. Deterministic."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent
T = json.loads(re.search(r"window\.T\s*=\s*(\{.*\});", (ROOT / "assets/timing.js").read_text(), re.S).group(1))
SR = 44100; DUR = T["duration"]; N = int(SR * DUR); rng = np.random.default_rng(5)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voice = np.zeros(N)
def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    if i < 0: sig, i = sig[-i:], 0
    sig = sig[: N - i]
    if buf.ndim == 1: buf[i:i+len(sig)] += sig * gain
    else:
        buf[i:i+len(sig), 0] += sig * gain * (1 - max(pan, 0)); buf[i:i+len(sig), 1] += sig * gain * (1 + min(pan, 0))
tt = lambda n: np.arange(n) / SR
lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
def kick():
    t = tt(int(0.4 * SR)); f = 48 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def snap():
    t = tt(int(0.2 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 3) - lp(n, 16)) * np.exp(-t * 26)
def hat():
    t = tt(int(0.05 * SR)); n = rng.standard_normal(len(t)); return (n - lp(n, 4)) * np.exp(-t * 80)
def pluck(f, length=0.5):
    t = tt(int(length * SR)); s = np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)
    return s * np.minimum(t / 0.004, 1) * np.exp(-t * 7)
def bass(f, length):
    t = tt(int(length * SR)); return np.tanh(np.sin(2*np.pi*f*t) * 1.5) * np.minimum(t/0.006, 1) * np.exp(-t / (length * 0.6))
def pad(freqs, length):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for f in freqs:
        for d in (-0.6, 0, 0.6): s += np.sin(2*np.pi*(f+d)*t + rng.uniform(0, 6.28))
    return s / (len(freqs)*3) * np.clip(np.minimum(t/0.5, 1) * np.minimum((length-t)/0.5, 1), 0, 1)
def whoosh(length=0.5):
    t = tt(int(length * SR)); return lp(rng.standard_normal(len(t)), 5) * np.sin(np.pi * t / length) ** 2
def pop(f=900):
    t = tt(int(0.12 * SR)); return np.sin(2*np.pi*(f + 500*np.exp(-t*40))*t) * np.exp(-t * 40)
def impact():
    t = tt(int(1.4 * SR)); return np.sin(2*np.pi*(38 + 60*np.exp(-t*9))*t) * np.exp(-t*3) + lp(rng.standard_normal(len(t)), 30) * np.exp(-t*5) * 0.7
# music: 104 BPM, F major-ish, bright and friendly:  F  Dm  Bb  C
BEAT = 60 / 104; BAR = 4 * BEAT
CH = [([174.6, 220, 261.6], 87.3), ([146.8, 174.6, 220], 73.4), ([116.5, 146.8, 174.6], 58.3), ([130.8, 164.8, 196], 65.4)]
ARP = [0, 1, 2, 1, 0, 2, 1, 2]
K, S, H = kick(), snap(), hat()
bar = 0
while bar * BAR < DUR:
    t0 = bar * BAR; chord, root = CH[bar % 4]
    intro = t0 < T["cuts"][0] - 0.5; outro = t0 >= T["endHit"]
    put(music, pad([c * 2 for c in chord], BAR), t0, 0.16 if not intro else 0.2)
    for b in range(4):
        t = t0 + b * BEAT
        if not intro and not outro:
            put(music, K, t, 0.7 if b in (0, 2) else 0.0)
            if b in (1, 3): put(music, S, t, 0.3)
            put(music, H, t + BEAT / 2, 0.2, 0.3)
            put(music, bass(root, BEAT * 0.9), t, 0.3 if b in (0, 2) else 0.18)
        elif outro and b == 0: put(music, K, t, 0.5)
        for e in range(2):
            n = ARP[(b * 2 + e) % 8]
            put(music, pluck(chord[n] * 4), t + e * BEAT / 2, 0.11 if not intro else 0.07, 0.25 if e else -0.25)
    bar += 1
for c in T["cuts"]: put(sfx, whoosh(), c - 0.25, 0.3, 0.1)
for i, p in enumerate(T["pops"]): put(sfx, pop(820 + (i % 4) * 90), p, 0.28, 0.15 * ((i % 3) - 1))
put(sfx, impact(), T["cuts"][0], 0.55); put(sfx, impact(), T["printHit"], 0.4); put(sfx, impact(), T["endHit"], 0.6)
spans = []
for k, start in T["vo"].items():
    d, sr = sf.read(str(ROOT / f"assets/vo/line{k}.wav"))
    if d.ndim > 1: d = d.mean(axis=1)
    if sr != SR: d = np.interp(np.arange(int(len(d) * SR / sr)) / SR, np.arange(len(d)) / sr, d)
    d = d / (np.max(np.abs(d)) + 1e-9); d = d - lp(d, 220)
    put(voice, d, start); spans.append((start, start + len(d) / SR))
duck = np.ones(N)
for a, z in spans: duck[int(max(a - 0.12, 0) * SR): int(min(z + 0.2, DUR) * SR)] = 0.34
duck = lp(duck, int(0.12 * SR))
mix = music * duck[:, None] * 0.8 + sfx * 0.8 + voice[:, None] * 0.95
mix *= (np.clip(tt(N) / 0.3, 0, 1) * np.clip((DUR - tt(N)) / 2.0, 0, 1))[:, None]
mix = np.tanh(mix * 1.05); mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
out = ROOT / "assets/audio/mix.wav"; out.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True)
out.unlink(); print([(round(a, 2), round(z, 2)) for a, z in spans])
