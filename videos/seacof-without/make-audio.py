"""Soundtrack for 'Without packaging': comic sparse first act, record scratch + rewind, upbeat second act. Female VO."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent
T = json.loads(re.search(r"window\.T\s*=\s*(\{.*\});", (ROOT / "assets/timing.js").read_text(), re.S).group(1))
SR = 44100; DUR = T["duration"]; N = int(SR * DUR); rng = np.random.default_rng(23)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voice = np.zeros(N)
def put(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]
    if buf.ndim == 1: buf[i:i+len(sig)] += sig * g
    else: buf[i:i+len(sig), 0] += sig * g * (1 - max(pan, 0)); buf[i:i+len(sig), 1] += sig * g * (1 + min(pan, 0))
tt = lambda n: np.arange(n) / SR
lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
def kick():
    t = tt(int(0.4 * SR)); return np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 8)
def snap():
    t = tt(int(0.18 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 3) - lp(n, 16)) * np.exp(-t * 28)
def hat():
    t = tt(int(0.05 * SR)); n = rng.standard_normal(len(t)); return (n - lp(n, 4)) * np.exp(-t * 80)
def pizz(f):
    t = tt(int(0.35 * SR)); return (np.sin(2*np.pi*f*t) + 0.5*np.sin(4*np.pi*f*t) + 0.2*np.sin(6*np.pi*f*t)) * np.minimum(t/0.003, 1) * np.exp(-t * 13)
def pluck(f, length=0.45):
    t = tt(int(length * SR)); return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t)) * np.minimum(t / 0.004, 1) * np.exp(-t * 8)
def bass(f, length):
    t = tt(int(length * SR)); return np.tanh(np.sin(2*np.pi*f*t) * 1.5) * np.minimum(t/0.006, 1) * np.exp(-t / (length * 0.6))
def pad(freqs, length):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for f in freqs:
        for d in (-0.6, 0, 0.6): s += np.sin(2*np.pi*(f+d)*t + rng.uniform(0, 6.28))
    return s / (len(freqs)*3) * np.clip(np.minimum(t/0.4, 1) * np.minimum((length-t)/0.4, 1), 0, 1)
def whoosh(length=0.5):
    t = tt(int(length * SR)); return lp(rng.standard_normal(len(t)), 5) * np.sin(np.pi * t / length) ** 2
def pop(f=900):
    t = tt(int(0.12 * SR)); return np.sin(2*np.pi*(f + 500*np.exp(-t*40))*t) * np.exp(-t * 40)
def splat():
    t = tt(int(0.3 * SR)); return lp(rng.standard_normal(len(t)), 14) * np.exp(-t * 16) * 2 + np.sin(2*np.pi*(90 + 60*np.exp(-t*30))*t) * np.exp(-t * 18)
def womp():  # sad trombone-ish slide down
    t = tt(int(0.7 * SR)); f = 196 * 2 ** (-(t / 0.7) * 0.5); ph = 2*np.pi*np.cumsum(f)/SR
    return np.tanh((np.sin(ph) + 0.5*np.sin(2*ph) + 0.3*np.sin(3*ph)) * 1.2) * np.minimum(t/0.03, 1) * np.minimum((0.7 - t)/0.15, 1)
def scratch():
    t = tt(int(0.4 * SR)); f = 900 * (1 - t / 0.4) ** 2 + 120; n = rng.standard_normal(len(t))
    return (np.sin(2*np.pi*np.cumsum(f)/SR) * 0.6 + (n - lp(n, 3)) * 0.5) * np.minimum(t/0.01, 1) * np.minimum((0.4 - t)/0.05, 1)
def rewind(length):
    t = tt(int(length * SR)); f = 300 + 1500 * (t / length); n = rng.standard_normal(len(t))
    chop = 0.5 + 0.5 * np.sign(np.sin(2*np.pi*22*t))
    return (np.sin(2*np.pi*np.cumsum(f)/SR) * 0.35 + (n - lp(n, 4)) * 0.4) * chop * np.minimum(t/0.03, 1) * np.minimum((length - t)/0.05, 1)
def clap():
    t = tt(int(0.25 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 2) - lp(n, 12)) * np.exp(-t * 30) * 1.5 + np.sin(2*np.pi*180*t) * np.exp(-t*40)
def impact():
    t = tt(int(1.6 * SR)); return np.sin(2*np.pi*(36 + 60*np.exp(-t*8))*t) * np.exp(-t*2.8) + lp(rng.standard_normal(len(t)), 30) * np.exp(-t*4) * 0.7
def shine():
    t = tt(int(1.6 * SR)); return sum(np.sin(2*np.pi*f*t) * np.exp(-t*(2+i)) for i, f in enumerate([1046.5, 1318.5, 1568, 2093])) / 4
def ding(f=1568):
    t = tt(int(0.5 * SR)); return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*1.5*t)) * np.exp(-t * 9)
# act one: tiptoe pizzicato in A minor, 96 BPM
B1 = 60 / 96; seq = [220, 261.6, 329.6, 261.6, 207.7, 261.6, 311.1, 261.6]
i = 0; t = 0.2
while t < T["freeze"] - 0.1:
    put(music, pizz(seq[i % 8]), t, 0.3, 0.2 if i % 2 else -0.2)
    if i % 4 == 0: put(music, pizz(seq[i % 8] / 2), t, 0.3)
    i += 1; t += B1 / 2
for k, s in enumerate(T["n"]):
    put(sfx, whoosh(0.4), s - 0.2, 0.25); put(sfx, splat(), s + 0.05, 0.45); put(sfx, womp(), s + 1.55, 0.2)
put(sfx, scratch(), T["freeze"] - 0.05, 0.6)
put(sfx, rewind(T["slate"] - T["rewind"]), T["rewind"], 0.4); put(sfx, clap(), T["slate"] + 0.45, 0.7)
# act two: groove 112 BPM in C from the first "take two" shot
BEAT = 60 / 112; BAR = 4 * BEAT
CH = [([261.6, 329.6, 392], 65.4), ([196, 246.9, 293.7], 49.0), ([220, 261.6, 329.6], 55.0), ([174.6, 220, 261.6], 43.65)]
ARP = [0, 1, 2, 1, 2, 1, 0, 2]; K, S, H = kick(), snap(), hat()
bar = 0
while T["y"][0] + bar * BAR < DUR:
    t0 = T["y"][0] + bar * BAR; chord, root = CH[bar % 4]; outro = t0 >= T["end"] - 0.3
    put(music, pad([c * 2 for c in chord], BAR), t0, 0.16)
    for b in range(4):
        t = t0 + b * BEAT
        if not outro:
            if b in (0, 2): put(music, K, t, 0.75)
            if b in (1, 3): put(music, S, t, 0.3)
            put(music, H, t + BEAT / 2, 0.2, 0.3); put(music, H, t + BEAT / 4, 0.08, -0.3)
            put(music, bass(root, BEAT * 0.9), t, 0.3 if b in (0, 2) else 0.2)
        elif b == 0: put(music, K, t, 0.5)
        for e in range(2): put(music, pluck(chord[ARP[(b * 2 + e) % 8]] * 4), t + e * BEAT / 2, 0.11 if not outro else 0.08, 0.25 if e else -0.25)
    bar += 1
put(sfx, impact(), T["y"][0], 0.55); put(sfx, shine(), T["y"][0], 0.3)
for k, s in enumerate(T["y"]):
    put(sfx, whoosh(0.4), s - 0.2, 0.25); put(sfx, ding(1568 + k * 260), s + 1.0, 0.22); put(sfx, pop(900 + k * 90), s + 1.0, 0.2)
put(sfx, whoosh(0.6), T["range"] - 0.3, 0.3); put(sfx, impact(), T["range"], 0.5)
for k, c in enumerate(T["chips"]): put(sfx, pop(760 + k * 80), c, 0.24, 0.15 * ((k % 3) - 1))
put(sfx, ding(2093), T["plain"], 0.22)
put(sfx, whoosh(0.5), T["end"] - 0.3, 0.3); put(sfx, impact(), T["end"], 0.6); put(sfx, shine(), T["end"] + 0.1, 0.3); put(sfx, pop(1000), T["cta"], 0.22)
spans = []
for k, start in T["vo"]:
    d, sr = sf.read(str(ROOT / f"assets/vo/line{k}.wav"))
    if d.ndim > 1: d = d.mean(axis=1)
    if sr != SR: d = np.interp(np.arange(int(len(d) * SR / sr)) / SR, np.arange(len(d)) / sr, d)
    d = d / (np.max(np.abs(d)) + 1e-9); d = d - lp(d, 220)
    put(voice, d, start); spans.append((start, start + len(d) / SR))
duck = np.ones(N)
for a, z in spans: duck[int(max(a - 0.12, 0) * SR): int(min(z + 0.2, DUR) * SR)] = 0.38
duck = lp(duck, int(0.12 * SR))
mix = music * duck[:, None] * 0.8 + sfx * 0.7 + voice[:, None] * 0.95
mix *= (np.clip(tt(N) / 0.2, 0, 1) * np.clip((DUR - tt(N)) / 2.0, 0, 1))[:, None]
mix = np.tanh(mix * 1.05); mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
out = ROOT / "assets/audio/mix.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True)
out.unlink(); print([(round(a, 2), round(z, 2)) for a, z in spans])
