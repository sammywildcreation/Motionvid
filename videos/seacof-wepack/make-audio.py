"""Soundtrack for the vertical 'It packs itself' ad: light groove + tactile sfx, no voice."""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent
T = json.loads(re.search(r"window\.T\s*=\s*(\{.*\});", (ROOT / "assets/timing.js").read_text(), re.S).group(1))
SR = 44100; DUR = T["duration"]; N = int(SR * DUR); rng = np.random.default_rng(17)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2))
def put(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]; buf[i:i+len(sig), 0] += sig * g * (1 - max(pan, 0)); buf[i:i+len(sig), 1] += sig * g * (1 + min(pan, 0))
tt = lambda n: np.arange(n) / SR
lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
def kick():
    t = tt(int(0.4 * SR)); return np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 8)
def snap():
    t = tt(int(0.18 * SR)); n = rng.standard_normal(len(t)); return (lp(n, 3) - lp(n, 16)) * np.exp(-t * 28)
def hat():
    t = tt(int(0.05 * SR)); n = rng.standard_normal(len(t)); return (n - lp(n, 4)) * np.exp(-t * 80)
def pluck(f, length=0.45):
    t = tt(int(length * SR)); return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)) * np.minimum(t / 0.004, 1) * np.exp(-t * 8)
def bass(f, length):
    t = tt(int(length * SR)); return np.tanh(np.sin(2*np.pi*f*t) * 1.5) * np.minimum(t/0.006, 1) * np.exp(-t / (length * 0.6))
def pad(freqs, length):
    t = tt(int(length * SR)); s = np.zeros(len(t))
    for f in freqs:
        for d in (-0.6, 0, 0.6): s += np.sin(2*np.pi*(f+d)*t + rng.uniform(0, 6.28))
    return s / (len(freqs)*3) * np.clip(np.minimum(t/0.4, 1) * np.minimum((length-t)/0.4, 1), 0, 1)
def thud(depth=1.0):
    t = tt(int(0.35 * SR)); return (np.sin(2*np.pi*(70 + 90*np.exp(-t*30))*t) * np.exp(-t*14) + lp(rng.standard_normal(len(t)), 8) * np.exp(-t*45) * 0.7) * depth
def card():  # cardboard flap: short filtered-noise swish + knock
    t = tt(int(0.32 * SR)); n = rng.standard_normal(len(t)); sw = (lp(n, 6) - lp(n, 40)) * np.sin(np.pi * np.minimum(t / 0.2, 1)) ** 2
    out = sw * 0.8; j = int(0.2 * SR); k = thud(0.8); out[j:] += k[: len(t) - j]; return out
def tape(length=0.95):  # tape pull: harsh modulated noise rising in pitch
    t = tt(int(length * SR)); n = rng.standard_normal(len(t)); hp = n - lp(n, 3)
    mod = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (70 + 60 * t / length) * t))
    return hp * mod * np.minimum(t / 0.03, 1) * np.minimum((length - t) / 0.04, 1)
def pop(f=900):
    t = tt(int(0.12 * SR)); return np.sin(2*np.pi*(f + 500*np.exp(-t*40))*t) * np.exp(-t * 40)
def whoosh(length=0.5):
    t = tt(int(length * SR)); return lp(rng.standard_normal(len(t)), 5) * np.sin(np.pi * t / length) ** 2
def impact():
    t = tt(int(1.6 * SR)); return np.sin(2*np.pi*(36 + 60*np.exp(-t*8))*t) * np.exp(-t*2.8) + lp(rng.standard_normal(len(t)), 30) * np.exp(-t*4) * 0.7
def shine():
    t = tt(int(1.6 * SR)); return sum(np.sin(2*np.pi*f*t) * np.exp(-t*(2+i)) for i, f in enumerate([1046.5, 1318.5, 1568, 2093])) / 4
def ding(f=1318.5):
    t = tt(int(0.5 * SR)); return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*1.5*t)) * np.exp(-t * 9)
# groove 108 BPM, C  Am  F  G
BEAT = 60 / 108; BAR = 4 * BEAT
CH = [([261.6, 329.6, 392], 65.4), ([220, 261.6, 329.6], 55.0), ([174.6, 220, 261.6], 43.65), ([196, 246.9, 293.7], 49.0)]
ARP = [0, 2, 1, 2, 0, 1, 2, 1]; K, S, H = kick(), snap(), hat()
bar = 0
while bar * BAR < DUR:
    t0 = bar * BAR; chord, root = CH[bar % 4]; full = T["beats"][0] - 0.3 <= t0 < T["logo"]; quiet = False
    put(music, pad([c * 2 for c in chord], BAR), t0, 0.15)
    for b in range(4):
        t = t0 + b * BEAT
        if full and not quiet:
            if b in (0, 2): put(music, K, t, 0.7)
            if b in (1, 3): put(music, S, t, 0.28)
            put(music, H, t + BEAT / 2, 0.18, 0.3)
            put(music, bass(root, BEAT * 0.9), t, 0.28 if b in (0, 2) else 0.18)
        for e in range(2): put(music, pluck(chord[ARP[(b * 2 + e) % 8]] * 4), t + e * BEAT / 2, 0.1 if full else 0.07, 0.25 if e else -0.25)
    bar += 1
put(sfx, whoosh(0.5), T["intro"], 0.25)
for i, bt in enumerate(T["beats"] + [T["mug"]]):
    put(sfx, whoosh(0.35), bt - 0.05, 0.25, -0.3); put(sfx, thud(0.8), bt + 0.42, 0.45)
for i, bt in enumerate(T["beats"]):
    p = bt + T["packAt"]; put(sfx, whoosh(0.35), p - 0.05, 0.25, 0.3); put(sfx, thud(1.1), p + 0.4, 0.6); put(sfx, ding(1318.5 + i * 220), p + 0.45, 0.25); put(sfx, pop(900 + i * 80), p + 0.45, 0.2)
put(sfx, whoosh(0.35), T["wrap"] - 0.05, 0.25, 0.3); put(sfx, thud(0.8), T["wrap"] + 0.4, 0.4)
put(sfx, whoosh(0.4), T["box"] - 0.1, 0.25); put(sfx, thud(1.0), T["into"] + 0.3, 0.5)
for f in (T["fold1"], T["fold1"] + 0.18, T["fold2"], T["fold2"] + 0.18): put(sfx, card(), f, 0.5)
put(sfx, tape(0.8), T["tape"], 0.3); put(sfx, ding(2093), T["tape"] + 0.85, 0.25)
put(sfx, whoosh(0.5), T["grid"] - 0.3, 0.35); put(sfx, impact(), T["grid"], 0.6)
for i in range(4): put(sfx, pop(760 + i * 120), T["grid"] + 0.12 + i * 0.1, 0.22, 0.2 * ((i % 3) - 1))
put(sfx, impact(), T["logo"], 0.5); put(sfx, shine(), T["logo"], 0.3); put(sfx, pop(1000), T["cta"], 0.25)
mix = music * 0.7 + sfx * 0.85
mix *= (np.clip(tt(N) / 0.2, 0, 1) * np.clip((DUR - tt(N)) / 2.0, 0, 1))[:, None]
mix = np.tanh(mix * 1.05); mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
out = ROOT / "assets/audio/mix.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True)
out.unlink(); print("audio ok")
