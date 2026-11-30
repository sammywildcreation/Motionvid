"""Soundtrack for the Seacof pain-point ad: tense first act, silence at the pivot, bright second act."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent
T = json.loads(re.search(r"window\.T\s*=\s*(\{.*\});", (ROOT / "assets/timing.js").read_text(), re.S).group(1))
SR = 44100; DUR = T["duration"]; N = int(SR * DUR); rng = np.random.default_rng(13)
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
    t = tt(int(0.2 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 3) - lp(n, 16)) * np.exp(-t * 26)
def hat():
    t = tt(int(0.05 * SR)); n = rng.standard_normal(len(t)); return (n - lp(n, 4)) * np.exp(-t * 80)
def pluck(f, length=0.5):
    t = tt(int(length * SR)); return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)) * np.minimum(t / 0.004, 1) * np.exp(-t * 7)
def bass(f, length):
    t = tt(int(length * SR)); return np.tanh(np.sin(2*np.pi*f*t) * 1.5) * np.minimum(t/0.006, 1) * np.exp(-t / (length * 0.6))
def pad(freqs, length, edge=0.5):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for f in freqs:
        for d in (-0.6, 0, 0.6): s += np.sin(2*np.pi*(f+d)*t + rng.uniform(0, 6.28))
    return s / (len(freqs)*3) * np.clip(np.minimum(t/edge, 1) * np.minimum((length-t)/edge, 1), 0, 1)
def drone(length):
    t = tt(int(length * SR)); s = np.sin(2*np.pi*49*t) + 0.6*np.sin(2*np.pi*73.4*t) + 0.35*np.sin(2*np.pi*51.9*t)
    return s * (0.6 + 0.4*np.sin(2*np.pi*0.3*t)) * np.clip(np.minimum(t/1.0, 1) * np.minimum((length-t)/0.15, 1), 0, 1)
def heart():
    t = tt(int(0.5 * SR)); l = np.sin(2*np.pi*(38 + 40*np.exp(-t*30))*t) * np.exp(-t*14); o = l.copy(); j = int(0.2*SR); o[j:] += 0.7*l[:len(t)-j]; return lp(o, 6)
def slam():
    t = tt(int(0.9 * SR)); return np.sin(2*np.pi*(40 + 80*np.exp(-t*14))*t) * np.exp(-t*5) + lp(rng.standard_normal(len(t)), 10) * np.exp(-t*16) * 0.8
def riser(length):
    t = tt(int(length * SR)); n = lp(rng.standard_normal(len(t)), 4); tone = np.sin(2*np.pi*np.cumsum(180 + 1400*(t/length)**2)/SR) * 0.25
    return (n + tone) * (t/length)**2.2
def whoosh(length=0.6):
    t = tt(int(length * SR)); return lp(rng.standard_normal(len(t)), 5) * np.sin(np.pi * t / length) ** 2
def pop(f=900):
    t = tt(int(0.12 * SR)); return np.sin(2*np.pi*(f + 500*np.exp(-t*40))*t) * np.exp(-t * 40)
def impact():
    t = tt(int(1.8 * SR)); return np.sin(2*np.pi*(36 + 60*np.exp(-t*8))*t) * np.exp(-t*2.6) + lp(rng.standard_normal(len(t)), 30) * np.exp(-t*4) * 0.7
def shine():
    t = tt(int(1.6 * SR)); return sum(np.sin(2*np.pi*f*t) * np.exp(-t*(2+i)) for i, f in enumerate([1046.5, 1318.5, 1568, 2093])) / 4
# act one: drone, heartbeat, slams
put(music, drone(T["D"]), 0, 0.3)
h = 0.3
while h < T["D"] - 0.5:
    hb = heart(); put(music, hb, h, 0.5); h += 0.9 if h < T["C"] else 0.72
for s in T["slams"]: put(sfx, slam(), s, 0.55)
for c in (T["B"], T["C"]): put(sfx, impact(), c, 0.45)
put(sfx, impact(), T["D"], 0.5)
# pivot: near silence, then a riser into the reveal
put(sfx, riser(T["E"] - T["D"] - 0.6), T["D"] + 0.6, 0.3)
put(sfx, impact(), T["E"], 0.75); put(sfx, shine(), T["E"], 0.35)
# act two: bright groove, 112 BPM, C major-ish:  C  G  Am  F
BEAT = 60 / 112; BAR = 4 * BEAT
CH = [([261.6, 329.6, 392], 65.4), ([196, 246.9, 293.7], 49.0), ([220, 261.6, 329.6], 55.0), ([174.6, 220, 261.6], 43.65)]
ARP = [0, 1, 2, 1, 2, 1, 0, 2]
K, S, H = kick(), snap(), hat()
bar = 0
while T["E"] + bar * BAR < DUR:
    t0 = T["E"] + bar * BAR; chord, root = CH[bar % 4]; outro = t0 >= T["K"] - 0.2
    put(music, pad([c * 2 for c in chord], BAR), t0, 0.17)
    for b in range(4):
        t = t0 + b * BEAT
        if not outro:
            if b in (0, 2): put(music, K, t, 0.75)
            if b in (1, 3): put(music, S, t, 0.32)
            put(music, H, t + BEAT / 2, 0.2, 0.3); put(music, H, t + BEAT / 4, 0.08, -0.3)
            put(music, bass(root, BEAT * 0.9), t, 0.3 if b in (0, 2) else 0.2)
            put(music, bass(root * 2, BEAT * 0.4), t + BEAT / 2, 0.12)
        elif b == 0: put(music, K, t, 0.5)
        for e in range(2):
            put(music, pluck(chord[ARP[(b * 2 + e) % 8]] * 4), t + e * BEAT / 2, 0.11 if not outro else 0.08, 0.25 if e else -0.25)
    bar += 1
for w in T["wipes"]: put(sfx, whoosh(0.7), w - 0.1, 0.34, 0.1)
for c in (T["F"], T["F2"], T["G"], T["H"], T["I"], T["J"]): put(sfx, whoosh(0.4), c - 0.2, 0.22)
for i, p in enumerate(T["chips"]): put(sfx, pop(820 + (i % 4) * 90), p, 0.22, 0.15 * ((i % 3) - 1))
put(sfx, impact(), T["uk"], 0.3); put(sfx, impact(), T["K"], 0.6); put(sfx, shine(), T["K"] + 0.2, 0.3)
spans = []
for k, start in T["vo"].items():
    d, sr = sf.read(str(ROOT / f"assets/vo/line{k}.wav"))
    if d.ndim > 1: d = d.mean(axis=1)
    if sr != SR: d = np.interp(np.arange(int(len(d) * SR / sr)) / SR, np.arange(len(d)) / sr, d)
    d = d / (np.max(np.abs(d)) + 1e-9); d = d - lp(d, 220)
    put(voice, d, start); spans.append((start, start + len(d) / SR))
duck = np.ones(N)
for a, z in spans: duck[int(max(a - 0.12, 0) * SR): int(min(z + 0.2, DUR) * SR)] = 0.36
duck = lp(duck, int(0.12 * SR))
mix = music * duck[:, None] * 0.8 + sfx * 0.75 + voice[:, None] * 0.95
mix *= (np.clip(tt(N) / 0.2, 0, 1) * np.clip((DUR - tt(N)) / 2.2, 0, 1))[:, None]
mix = np.tanh(mix * 1.05); mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
out = ROOT / "assets/audio/mix.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True)
out.unlink(); print([(round(a, 2), round(z, 2)) for a, z in spans])
