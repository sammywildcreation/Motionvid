"""Score and sound design for the three 3D films. usage: audio.py <film>. Every hit is placed on the 3D action's own timing."""
import sys, subprocess, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
film = sys.argv[1]; ROOT = Path(__file__).resolve().parent.parent / film; SR = 48000; rng = np.random.default_rng(7)
DUR = {"seacof-onetap": 19.4, "seacof-logo-out": 22.8, "seacof-size-up": 17.4, "seacof-thin-air": 21.0, "seacof-packing-beat": 21.0, "seacof-runaway-roll": 21.2, "seacof-the-fold": 22.4, "seacof-one-basket": 21.6, "seacof-the-refill": 23.0}[film]; N = int(SR * DUR)
mus, sfx, vo = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros(N)
def put(b, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= N: return
    x = x[:N - i]
    if b.ndim == 1: b[i:i+len(x)] += x * g
    else: b[i:i+len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.41; b[i:i+len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.41
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda n: rng.standard_normal(n)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, min(hi, 23000)], "band", fs=SR, output="sos"), x)
def lpf(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
sweep = lambda a, b, k, t: np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t * k)) / SR)
def thud(f, d=0.5, card=0.6):  # cardboard on a table: low body + papery slap
    t = T(d); return sweep(f * 2.4, f, 28, t) * np.exp(-t * (3.2 / d)) + card * bp(nz(len(t)), f * 5, f * 22) * np.exp(-t * 34) * 0.9
def slap(b=1.0): t = T(0.12); return bp(nz(len(t)), 700 * b, 3800 * b) * np.exp(-t * 55)
def boom(d=2.2): t = T(d); return np.tanh(sweep(150, 34, 7, t) * np.exp(-t * 1.9) * 1.8) + lpf(nz(len(t)), 420) * np.exp(-t * 5) * 1.4
def pop(f=600): t = T(0.11); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * t / 0.11)) / SR) * np.exp(-t * 34) * np.minimum(t / 0.002, 1)
def tick(f=2600): t = T(0.03); return (bp(nz(len(t)), f * 0.6, f * 1.8) + 0.5 * np.sin(2 * np.pi * f * t)) * np.exp(-t * 160)
def tapn(): t = T(0.16); return sweep(900, 240, 60, t) * np.exp(-t * 32) + 0.5 * bp(nz(len(t)), 1500, 6000) * np.exp(-t * 130)
def whoosh(d=0.6, lo=300, hi=5000, up=True):
    t = T(d); x = nz(len(t)); p = t / d; a = bp(x, lo, lo * 4); b = bp(x, hi / 4, hi); k = p if up else 1 - p; return (a * (1 - k) + b * k) * np.sin(np.pi * p) ** 1.6
def glass(): t = T(0.35); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((1180, 22), (2730, 34), (4210, 50))) / 3 + 0.9 * sweep(260, 120, 40, t) * np.exp(-t * 20)
def bell(f, d=1.4): t = T(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4) * np.minimum(t / 0.002, 1)
def boing(f): t = T(0.32); return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.sin(np.pi * t / 0.32))) / SR) * np.exp(-t * 10) * np.minimum(t / 0.004, 1)
def rip(d=0.35): t = T(d); return bp(nz(len(t)), 1400, 7500) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 95 * t))) * np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.02, 1)
# instruments
def kick(): t = T(0.34); return np.tanh(sweep(190, 47, 34, t) * np.exp(-t * 9) * 1.7)
def clap(): t = T(0.22); e = sum(np.exp(-np.maximum(t - q, 0) * 60) * (t >= q) for q in (0, 0.011, 0.023)) / 2 + 0.3 * np.exp(-t * 20); return bp(nz(len(t)), 900, 5200) * e
def hat(o=0): t = T(0.05 + 0.13 * o); return bp(nz(len(t)), 7500, 16000) * np.exp(-t * (75 - 52 * o))
def bass(f, d): t = T(d); p = 2 * np.pi * f * t; return np.tanh((np.sin(p) + 0.45 * np.sin(2 * p) + 0.18 * np.sin(3 * p)) * 1.3) * np.minimum(t / 0.006, 1) * np.minimum((d - t) / 0.03, 1)
def marim(f): t = T(0.5); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.3 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 24)) * np.minimum(t / 0.002, 1)
def stab(fs, d=0.28):
    t = T(d); x = sum(np.sign(np.sin(2 * np.pi * f * k * t)) for f in fs for k in (0.997, 1.003)) / len(fs) / 2; return lpf(x, 2100) * np.exp(-t * 9) * np.minimum(t / 0.004, 1)
def pad(fs, d):
    t = T(d); x = sum(np.sin(2 * np.pi * f * k * t + i) for i, f in enumerate(fs) for k in (0.996, 1, 1.004)) / len(fs) / 3; return x * np.clip(np.minimum(t / 0.25, (d - t) / 0.35), 0, 1)
m = lambda n: 440 * 2 ** ((n - 69) / 12)
K_, CL, H, HO = kick(), clap(), hat(), hat(1)
def groove(t0, t1, bpm, prog, lead, kpat=(0, 2), level=lambda t: 1.0, swing=0.0, hats=True, stabs=True):
    b = 60 / bpm; i = 0
    while t0 + i * b / 4 < t1 - 0.02:
        t = t0 + i * b / 4 + (swing * b / 4 if i % 2 else 0); s16 = i % 16; bar = i // 16; ch = prog[bar % len(prog)]; g = level(t)
        if s16 % 4 == 0 and s16 // 4 in kpat: put(mus, K_, t, 0.8 * g)
        if s16 == 10 and bar % 2: put(mus, K_, t, 0.5 * g)
        if s16 in (4, 12): put(mus, CL, t, 0.42 * g)
        if hats: put(mus, HO if s16 % 8 == 6 else H, t, (0.13 if s16 % 4 == 2 else 0.065) * g, 0.25)
        if s16 in (0, 3, 6, 10, 14): put(mus, bass(m(ch[0] - 24 + (12 if s16 == 14 else 0)), b * 0.42), t, 0.36 * g)
        if stabs and s16 in (2, 7, 10): put(mus, stab([m(n) for n in ch]), t, 0.10 * g, -0.3)
        n = lead[i % len(lead)]
        if n is not None: put(mus, marim(m(ch[n % len(ch)] + 12 * (1 + n // len(ch)))), t, 0.17 * g, 0.35 if i % 4 else -0.35)
        i += 1
    return t0 + i * b / 4
say = []
if film == "seacof-onetap":
    TAP = 1.75; hits = [2.03, 2.28, 2.61, 2.98, 3.38, 3.79, 4.22, 4.71, 5.19, 5.71, 6.25, 6.77, 7.35, 7.95, 8.59, 9.25, 9.92, 10.61, 11.32]; SL = 12.73
    t = T(1.7); put(sfx, bp(nz(len(t)), 200, 1400) * (t / 1.7) ** 2 * 0.25, 0.05, 0.35)
    for q in (0.2, 0.34, 0.5, 0.7, 0.95): put(sfx, tick(1800), q, 0.10)
    put(sfx, tapn(), TAP, 1.0); put(sfx, bell(1760, 0.8), TAP + 0.12, 0.14); put(sfx, bell(2217, 0.9), TAP + 0.2, 0.12)
    for i, h in enumerate(hits):  # each domino is bigger, so each knock is lower and longer
        k = i / 18; put(sfx, thud(190 * (42 / 190) ** k, 0.22 + 0.9 * k, 0.7 - 0.2 * k), h, 0.55 + 0.55 * k, 0.3 * (-1) ** i * (1 - k)); put(sfx, slap(1.3 - 0.8 * k), h, 0.35)
        if i > 3: put(sfx, whoosh(0.4 + 0.4 * k, 200 - 90 * k, 2600 - 1400 * k), h - 0.3 - 0.3 * k, 0.16)
    groove(TAP + 0.28, 11.3, 118, [(57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 65), (52, 56, 59, 62)], [0, None, 2, None, 1, None, None, 3, None, 2, None, 1, None, 4, None, None], (0, 1, 2, 3), lambda t: 0.45 + 0.4 * min(1, (t - TAP) / 6))
    t = T(1.42); put(sfx, bp(nz(len(t)), 90, 900) * (t / 1.42) ** 3, 11.32, 0.8); put(sfx, sweep(300, 60, 1.6, t) * (t / 1.42) ** 2, 11.32, 0.3)
    put(sfx, boom(2.6), SL, 1.25)
    for d, w in zip([0, .16, .34, .24, .3, .44, .52, .65], [62, 90, 130, 150, 140, 190, 230, 260]): put(sfx, thud(w, 0.35), SL + 0.12 + d + 0.3, 0.55); put(sfx, pop(300 + w), SL + 0.44 + d, 0.10)
    groove(SL + 1.3, DUR - 1.1, 118, [(60, 64, 67, 71), (57, 60, 64, 67)], [0, None, 1, None, 2, None, 3, None, 4, None, 3, None, 2, None, 1, None], (0, 1, 2, 3), lambda t: 0.62)
    put(mus, pad([m(n) for n in (48, 60, 64, 67, 71)], DUR - SL - 0.2), SL + 0.2, 0.35)
    say = [(0, 1.98), (1, 3.08), (2, 4.75), (3, 7.0), (4, 8.75), (5, 14.0), (6, 16.75)]
if film == "seacof-logo-out":
    for i, h in enumerate((0.28, 0.82, 1.36)): put(sfx, glass(), h, 0.55 + 0.1 * i); put(sfx, boing(300 + 40 * i), h - 0.18, 0.14)
    put(sfx, whoosh(0.4), 1.5, 0.22)
    for a, n, c in ((2.15, 13, 24), (2.75, 20, 34), (3.4, 3, 10), (5.5, 19, 28)):
        for i in range(n): put(sfx, tick(2300 + 500 * rng.random()), a + (i + 1) / c, 0.13)
    put(sfx, tapn(), 4.15, 0.6); put(sfx, whoosh(0.35), 4.5, 0.2); put(sfx, bell(1318, 0.7), 4.72, 0.13); put(sfx, bell(1760, 0.8), 4.82, 0.13); put(sfx, tapn(), 6.45, 0.7)
    b = 60 / 124
    for i, n in enumerate([0, 2, 4, 7, 4, 2] * 5):
        t = 0.28 + i * b / 2
        if t < 6.45: put(mus, marim(m(60 + n)), t, 0.24, 0.3 * (-1) ** i); i % 4 == 0 and put(mus, bass(m(36), 0.2), t, 0.26)
    t = T(0.3); put(sfx, sweep(220, 900, -4, t) * np.minimum(t / 0.3, 1), 6.45, 0.12)
    put(sfx, glass(), 6.75, 0.9); put(sfx, pop(260), 6.75, 0.9); put(sfx, slap(), 6.75, 0.9); put(sfx, whoosh(0.7), 6.7, 0.5)
    t = T(1.0); put(sfx, np.sin(2 * np.pi * np.cumsum(1500 - 1050 * t) / SR) * np.minimum(t / 0.1, 1) * 0.6, 7.35, 0.13); LAND = 8.35
    put(sfx, boom(1.6), LAND, 0.95); put(sfx, boing(180), LAND + 0.02, 0.4); put(sfx, slap(0.6), LAND, 1.0)
    sc = [0, 2, 4, 7, 9]
    for i in range(170):  # wave of boxes hopping: a swelling run of pops that climbs the scale
        q = 4.0 * ((i + rng.random()) / 170) ** 0.62; n = 60 + sc[i % 5] + 12 * int(min(2, q / 1.3)); put(sfx, pop(m(n)), LAND + 0.1 + q, 0.17 * (1 - 0.12 * q), rng.uniform(-0.8, 0.8)); i % 3 == 0 and put(sfx, thud(150 + 90 * rng.random(), 0.12), LAND + 0.35 + q, 0.12, rng.uniform(-0.8, 0.8))
    pr = [(60, 64, 67, 69), (57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 67)]
    groove(LAND, 20.6, 124, pr, [0, None, 2, 1, None, 3, None, 4, None, 2, None, 5, 4, None, 2, None], (0, 1, 2, 3), lambda t: 0.85 if t < 18.3 else 0.62, 0.12)
    put(mus, pad([m(n) for n in (48, 60, 64, 67, 74)], 2.6), DUR - 2.6, 0.4); put(mus, K_, 20.6, 0.6)
    for q in (13.7, 14.15): put(sfx, pop(500), q, 0.5); put(sfx, pop(760), q + 0.2, 0.5); put(sfx, thud(110, 0.25), q + 0.28, 0.4)
    put(sfx, whoosh(0.5), 14.85, 0.35)
    for d, w in zip([0, .14, .2, .26, .36, .44, .5], [70, 95, 130, 170, 210, 150, 230]): put(sfx, thud(w, 0.35), 15.1 + d + 0.18, 0.5)
    for i, q in enumerate((16.35, 17.1, 17.85, 18.6, 19.34, 20.1)): put(sfx, boing(420 - 20 * i), q, 0.26 * 0.8 ** i)
    say = [(0, 0.35), (1, 2.3), (2, 4.75), (3, 6.0), (4, 9.6), (5, 15.55), (6, 18.6), (7, 20.75)]
if film == "seacof-size-up":
    BAG, BOX, FL, PAL, COV, W = 2.35, 4.15, 4.4, 6.55, 7.15, 7.75
    lay = lambda a: (lambda t: 0 if t < a else 1)
    groove(0.0, 16.6, 112, [(55, 59, 62, 66), (52, 55, 59, 62), (48, 52, 55, 59), (50, 54, 57, 60)], [0, None, 1, None, 2, None, 3, None, 4, None, 3, None, 2, None, 1, None], (0, 1, 2, 3), lambda t: 0.3 if t < BAG else 0.45 if t < BOX else 0.6 if t < PAL else 0.8 if t < 11 else 0.7)
    for t0, sz, f in ((BAG, 0.55, 150), (BOX, 0.75, 90), (PAL, 0.95, 58), (COV, 1.0, 48)): put(sfx, thud(f, 0.3 + sz * 0.5), t0, sz); put(sfx, slap(1.2 - 0.5 * sz), t0, 0.4)
    for t0, f in ((BAG - 0.62, 300), (BOX - 0.66, 220), (PAL - 0.72, 150)): put(sfx, boing(f), t0, 0.28); put(sfx, whoosh(0.6), t0, 0.2); put(sfx, pop(f * 1.5), t0 + 0.13, 0.4)
    for i in range(4): put(sfx, slap(0.9), FL + [0, .05, .16, .2][i] + 0.3, 0.35)
    put(sfx, rip(0.3), FL + 0.55, 0.3)
    for i in range(35): put(sfx, thud(110 + 50 * rng.random(), 0.15), PAL - 0.46 + 0.013 * (i % 12) + 0.13 * (i // 12), 0.16, rng.uniform(-0.6, 0.6))
    for i in range(260):  # pallets landing outward: a rolling thunder
        q = 2.9 * ((i + rng.random()) / 260) ** 0.6; put(sfx, thud(46 + 60 * rng.random(), 0.3, 0.8), W + 0.12 + q, 0.19 * (1 - 0.18 * q), rng.uniform(-0.8, 0.8))
    t = T(11.2)  # Shepard rise: always climbing, never arriving
    sh = sum(np.sin(2 * np.pi * np.cumsum(55 * 2 ** ((o + t / 5.6) % 6)) / SR) * np.sin(np.pi * ((o + t / 5.6) % 6) / 6) ** 2 for o in range(6)); put(mus, sh * (t / 11.2) ** 1.5 * np.minimum((11.2 - t) / 0.08, 1), 0, 0.14)
    put(sfx, whoosh(3.0, 120, 2400), 7.9, 0.4); put(sfx, boom(2.4), 11.05, 0.95); put(mus, pad([m(n) for n in (43, 55, 59, 62, 69)], 6.2), 11.1, 0.42); put(sfx, whoosh(0.8), 16.5, 0.25)
    say = [(0, 0.45), (1, 2.5), (2, 4.4), (3, 6.75), (4, 8.35), (5, 11.35), (6, 15.25)]
if film == "seacof-thin-air":
    TAPS, CUT, BIG, BW, END = (4.75, 5.95, 7.15), (8.85, 9.95, 11.05, 12.15), 13.25, (13.95, 15.45), 15.6; B = 60 / 109.09  # one bar = 2.2 s, so every second cut lands on a downbeat
    def crinkle(d, g0=1.0):  # stretch film pulled off a roll: squeaky, crackling, rising
        t = T(d); x = bp(nz(len(t)), 900, 5200) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * (9 + 12 * t / d) * t))); c = np.zeros(len(t)); c[rng.integers(0, len(t), int(130 * d))] = 1; c = bp(np.convolve(c, np.exp(-np.arange(300) / 40), "same"), 2000, 9000) * 7
        return (x * 0.5 + c + 0.16 * np.sin(2 * np.pi * np.cumsum(330 + 420 * t / d + 14 * np.sin(2 * np.pi * 23 * t)) / SR)) * np.minimum(t / 0.04, 1) * np.minimum((d - t) / 0.05, 1) * g0
    # act one: nearly nothing. tiptoe marimba, soft landings of things you cannot see
    for i, n in enumerate([0, None, 7, None, 3, None, 7, 10, 0, None, 7, None, 3, 2, 0, None]):
        t = 0.05 + i * B / 2
        if n is not None and t < 4.4: put(mus, marim(m(57 + n)), t, 0.26, 0.3 * (-1) ** i); i % 4 == 0 and put(mus, bass(m(33), 0.18), t, 0.24)
    for i in range(3): put(sfx, boing(330 + 60 * i), 1.25 + i * 0.16, 0.16, i * 0.4 - 0.4); put(sfx, thud(150 + 25 * i, 0.2), 1.59 + i * 0.16, 0.34, i * 0.4 - 0.4); put(sfx, thud(150 + 25 * i, 0.2), 3.07 + (2 - i) * 0.14, 0.3, i * 0.4 - 0.4)
    put(sfx, whoosh(0.5), 3.85, 0.32); put(sfx, thud(120, 0.25), 4.3, 0.3)
    for i, q in enumerate(TAPS):
        p = (-0.5, 0, 0.5)[i]; put(sfx, tapn(), q, 0.85); put(sfx, whoosh(0.35), q, 0.4, p); put(sfx, crinkle(1.0), q + 0.3, 0.34, p); put(sfx, bell(m((76, 79, 83)[i]), 1.0), q + 1.3, 0.2, p); put(sfx, pop(520 + 120 * i), q + 1.3, 0.45, p); put(sfx, thud(100, 0.3), q + 1.64, 0.4, p); put(sfx, whoosh(0.4, up=False), q + 1.25, 0.2, p)
    pr = [(57, 60, 64, 67), (53, 57, 60, 64), (60, 64, 67, 71), (55, 59, 62, 67)]
    groove(TAPS[0] + 0.3 - 0.0, CUT[0] - 0.12, 109.09, pr, [0, None, 2, None, 3, None, 1, None, 4, None, 2, None, 3, 1, None, None], (0, 2), lambda t: 0.42 + 0.12 * (t - 4.75) / 4)
    put(sfx, whoosh(0.45), 8.5, 0.4)
    groove(CUT[0], BIG - 0.05, 109.09, pr, [0, 2, None, 3, None, 4, 2, None, 0, 2, None, 5, None, 4, 3, 2], (0, 1, 2, 3), lambda t: 0.88)
    for i, q in enumerate(CUT): put(sfx, slap(1.1), q, 0.45); put(sfx, whoosh(0.32), q + 0.3, 0.42); put(sfx, pop(420 + 70 * i), q + 0.58, 0.6); put(sfx, thud(130 - 14 * i, 0.32), q + 0.6, 0.75); put(sfx, bell(m((72, 76, 79, 84)[i]), 0.8), q + 0.6, 0.13)
    put(sfx, boom(1.0), BIG, 0.55); put(sfx, thud(48, 0.7), BIG + 0.6, 0.7); put(sfx, crinkle(1.5), BW[0], 0.42); t = T(1.5); put(sfx, bp(nz(len(t)), 90, 1200) * (t / 1.5) ** 2.5, BW[0], 0.5); put(mus, sweep(520, 110, -0.9, t) * 0 + np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2 * t / 1.5)) / SR) * (t / 1.5) ** 2, BW[0], 0.13)
    put(sfx, boom(2.2), BW[1] + 0.08, 0.95); put(sfx, whoosh(0.8), BW[1] - 0.1, 0.35)
    groove(END - 0.07, DUR - 1.6, 109.09, pr, [0, None, 2, 3, None, 4, None, 2, None, 5, None, 4, 3, None, 2, None], (0, 1, 2, 3), lambda t: 0.66); put(mus, pad([m(n) for n in (45, 57, 60, 64, 71)], 3.0), DUR - 3.0, 0.4); put(mus, K_, DUR - 1.55, 0.6)
    for i in range(3): put(sfx, thud(120 + 30 * i, 0.32), END + 0.35 + i * 0.13, 0.6); put(sfx, boing(360 + 60 * i), END + 2.4 + i * 0.12, 0.13)
    say = [(0, 0.3), (1, 2.5), (2, 4.0), (3, 8.98), (4, 10.08), (5, 11.18), (6, 12.28), (7, 13.45), (8, 15.8), (9, 18.4)]
if film == "seacof-packing-beat":
    B, Q = 0.5, 0.125; TUNE = [0, None, 2, None, 4, None, 3, 2, None, 1, None, 3, 4, None, 2, None]; NOTE = [57, 60, 62, 64, 67]; TAPS = [8.25, 8.5, 8.75, 9, 9.25, 9.5, 9.625, 9.75]
    def boxkick(big=1.0):  # carton dropped on a stage: sub, cardboard body, flap slap
        t = T(0.42); x = np.tanh(sweep(210, 46, 30, t) * np.exp(-t * 7.5) * 1.9 * big); a = thud(118, 0.3, 0.9); x[:len(a)] += 0.38 * a; b = slap(0.7); x[int(0.012 * SR):int(0.012 * SR) + len(b)] += 0.5 * b; return x
    def tapesnare(d=0.2):  # rip off the roll, then the snap as it cuts
        x = np.zeros(int(0.3 * SR)); a = rip(d); x[:len(a)] += a * np.linspace(1.1, 0.5, len(a)); c = CL; x[:len(c)] += 1.0 * c; t = T(0.12); x[:len(t)] += 0.7 * sweep(330, 185, 40, t) * np.exp(-t * 26); return x
    def bub(i): f = 1500 + 420 * (i * 7 % 5); t = T(0.06); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * t / 0.06)) / SR) * np.exp(-t * 75) + 0.8 * bp(nz(len(t)), 5000, 15000) * np.exp(-t * 130)
    def cupn(n):  # tuned paper cup: marimba with a hollow papery knock
        x = marim(m(n)); a = bp(nz(int(0.05 * SR)), 500, 2600) * np.exp(-T(0.05) * 90); x[:len(a)] += 0.8 * a; return x
    KK, SN = boxkick(), tapesnare()
    def bar(t0, box=0, tape=0, wrap=0, cups=0, low=0, chord=0, ch=(45, (57, 60, 64, 67)), t1=99):
        def go(b, x, t, g, p=0.0): t < t1 - 0.01 and put(b, x, t, g, p)
        for i in range(16):
            t = t0 + i * Q
            if box and i % 4 == 0: go(mus, KK, t, 0.8 * box)
            if tape and i in (4, 12): go(mus, SN, t, 0.62 * tape)
            if tape and i == 14: go(mus, SN, t, 0.34 * tape, 0.3)
            if wrap: go(mus, bub(i), t, wrap * (0.26 if i % 4 == 2 else 0.17), 0.4 * (-1) ** i)
            if cups and TUNE[i] is not None: go(mus, cupn(NOTE[TUNE[i]] + 12), t, 0.36 * cups, (TUNE[i] - 2) * 0.22)
            if low and i in (0, 3, 6, 8, 11, 14): go(mus, bass(m(ch[0] - 12 + (12 if i == 14 else 0)), 0.17), t, 0.42 * low)
            if chord and i in (2, 6, 10, 13): go(mus, stab([m(n) for n in ch[1]]), t, 0.17 * chord, 0.25 * (-1) ** i)
    Am, F_, C_, G_ = (45, (57, 60, 64, 67)), (41, (57, 60, 65, 67)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67))
    bar(0, box=1); [put(sfx, bp(nz(int(0.3 * SR)), 2500, 9000) * np.exp(-T(0.3) * 14), k * B + 0.03, 0.13) for k in range(4)]  # paper burst
    bar(2, box=0.9, tape=1.1); [put(sfx, whoosh(0.22), a - 0.12, 0.3, p) for a, p in ((2.5, 0.3), (3.5, -0.3), (3.75, 0.2))]
    bar(4, box=0.85, tape=0.8, wrap=1.7)
    bar(6, box=0.8, tape=0.75, wrap=0.9, cups=1.3)
    # the build: thumb taps on the shop's + button become the snare roll
    bar(8, cups=0.5, wrap=0.4, t1=9.5); put(sfx, whoosh(0.4), 7.95, 0.25)
    for i, q in enumerate(TAPS): put(sfx, tapn(), q, 0.8); put(mus, CL, q, 0.2 + 0.04 * i); put(sfx, pop(m(69 + i * 2)), q, 0.4); put(mus, KK, q, 0.25 + 0.03 * i)
    t = T(1.6); put(sfx, bp(nz(len(t)), 500, 7000) * (t / 1.6) ** 2.2, 8.3, 0.24); put(mus, np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2 * t / 1.6)) / SR) * (t / 1.6) ** 2, 8.3, 0.12); put(sfx, tapn(), 9.93, 0.9)
    # the drop: the whole kit at once
    put(sfx, boom(1.6), 10.0, 0.75); [bar(10 + 2 * k, 1.05, 1, 1, 0.95, 1, 1, c) for k, c in enumerate((Am, F_, C_))]
    for q, f in ((12.0, 150), (12.5, 190), (12.75, 230)): put(sfx, thud(f, 0.22), q, 0.5)
    for i, q in enumerate((13, 13.125, 13.25, 13.375)): put(sfx, slap(0.8 + 0.12 * i), q, 0.7, 0.4 * (-1) ** i); put(sfx, thud(140 + 20 * i, 0.16), q, 0.45)
    put(sfx, rip(0.17), 13.5, 0.75); put(sfx, whoosh(0.36), 13.62, 0.32); put(sfx, thud(80, 0.3), 13.97, 0.5)
    for i in range(9): q = 14 + i * 0.25; put(sfx, thud(105, 0.18, 0.9), q, 0.62 if i < 8 else 0.9); put(sfx, tick(1500), q, 0.18); i < 8 and put(sfx, whoosh(0.16, 200, 1800), q + 0.1, 0.12)
    put(mus, KK, 16, 1.0); put(sfx, boom(1.2), 16, 0.6); put(sfx, pop(700), 16.3, 0.55)  # everything stops, one last bubble
    for k, c in enumerate((Am, F_)): bar(16.5 + 2 * k, 0.8, 0.7, 0.75, 0.75, 0.75, 0.6, c, 20.0)
    put(sfx, thud(75, 0.35), 16.7, 0.6)
    for i in range(4): put(sfx, thud(130 + 25 * i, 0.22), 17.0 + i * 0.125, 0.45, 0.5 * (-1) ** i)
    put(mus, KK, 20.0, 0.9); put(mus, pad([m(n) for n in (45, 57, 60, 64, 71)], 1.0), 20.0, 0.4); put(mus, cupn(69), 20.0, 0.5)
    say = [(0, 0.12), (1, 2.1), (2, 4.1), (3, 6.1), (4, 8.1), (5, 12.1), (6, 14.1), (7, 16.8), (8, 18.4)]
if film == "seacof-runaway-roll":
    B = 0.4  # 150 bpm
    def roll(d, f=70, up=1.0):  # a hollow tube trundling along a floor
        t = T(d); w = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(9 * (1 + (up - 1) * t / d)) / SR); return (bp(nz(len(t)), f, f * 7) * w * 1.3 + 0.35 * np.sin(2 * np.pi * f * t) * w) * np.minimum(t / 0.05, 1) * np.minimum((d - t) / 0.06, 1)
    def peel(d):  # film coming off a roll
        t = T(d); return bp(nz(len(t)), 1300, 6500) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 13 * t))) * np.minimum(t / 0.03, 1) * np.minimum((d - t) / 0.05, 1)
    def pizz(f): t = T(0.26); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 14) + 0.25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 26)) * np.exp(-t * 13) * np.minimum(t / 0.002, 1)
    def chase(t0, t1, prog, lead, g=1.0, full=True):  # original two-beat gallop: oom-pah bass, plucked tune, snare gallop
        i = 0
        while t0 + i * B / 4 < t1 - 0.02:
            t = t0 + i * B / 4; s = i % 16; ch = prog[(i // 16) % len(prog)]
            if s % 4 == 0: put(mus, bass(m(ch[0] + (0 if s % 8 == 0 else 7) - 12), 0.17), t, 0.5 * g); put(mus, K_, t, 0.62 * g)
            if s % 4 == 2: put(mus, stab([m(n) for n in ch[1]], 0.16), t, 0.17 * g, -0.25); full and put(mus, CL, t, 0.24 * g)
            if full and s % 4 in (0, 2, 3): put(mus, H, t, 0.13 * g, 0.3)
            n = lead[i % len(lead)]
            if n is not None: put(mus, pizz(m(n)), t, 0.34 * g, 0.2 * (-1) ** i); full and put(mus, marim(m(n + 12)), t, 0.13 * g, -0.3)
            i += 1
    Am, Dm, E7, C_, G_ = (45, (57, 60, 64)), (50, (57, 62, 65)), (52, (56, 59, 62, 64)), (48, (55, 60, 64)), (43, (55, 59, 62))
    L1 = [69, None, 72, None, 76, None, 74, 72, 71, None, 72, None, 69, None, 64, None, 74, None, 77, None, 81, None, 79, 77, 76, None, 77, None, 74, None, 69, None, 71, None, 74, None, 80, None, 77, 74, 76, None, 74, None, 71, None, 68, None, 69, None, 72, 71, 69, None, 68, None, 69, None, 64, None, 69, None, None, None]
    # A: a nervous tiptoe, a creak, the fall
    for i, n in enumerate((57, 60, 57, 62)): put(mus, pizz(m(n)), i * 0.2, 0.5); put(mus, bass(m(33), 0.1), i * 0.2, 0.2)
    for i, q in enumerate((0.12, 0.42, 0.7)): t = T(0.22); put(sfx, bp(np.sign(np.sin(2 * np.pi * np.cumsum(190 + 90 * i + 500 * t) / SR)), 300, 2600) * np.sin(np.pi * t / 0.22), q, 0.13)
    put(sfx, roll(0.3, 120), 0.78, 0.4); t = T(0.36); put(sfx, np.sin(2 * np.pi * np.cumsum(1250 - 2100 * t) / SR) * np.minimum(t / 0.03, 1), 1.06, 0.13)
    put(sfx, thud(72, 0.5), 1.42, 1.0); put(sfx, slap(0.6), 1.42, 0.7); put(sfx, thud(95, 0.25), 1.66, 0.5); put(sfx, roll(0.45, 80, 2), 1.55, 0.5); [put(sfx, boing(360 + 70 * i), 1.1 + i * 0.06, 0.2, i * 0.5 - 0.5) for i in range(3)]
    # B: doors
    put(sfx, slap(0.5), 2.12, 1.2); put(sfx, thud(85, 0.4), 2.12, 0.9); put(sfx, thud(130, 0.2), 2.3, 0.6, -0.6); put(sfx, thud(140, 0.2), 2.32, 0.6, 0.6); put(sfx, roll(1.1, 75, 1.6), 2.15, 0.4)
    for i in range(3):
        for k in range(4): q = 2.54 + 0.24 * i + 0.32 * k; q < 3.55 and put(sfx, thud(170 + 40 * i, 0.12), q, 0.3, 0.3 * i - 0.3)
    chase(2.4, 9.2, (Am, Dm, E7, Am), L1, 0.95)
    # C: a step per beat
    for n in range(6): q = 3.6 + n * B; put(sfx, thud(118 - 7 * n, 0.26, 0.9), q, 0.75); put(sfx, pop(300 - 18 * n), q, 0.25); [put(sfx, thud(190 + 35 * i, 0.1), q + (0.3, 0.95, 0.6)[i] * B % B, 0.24, 0.4 * i - 0.4) for i in range(3)]
    # D: round and round, climbing
    put(sfx, roll(0.45, 85, 1.5), 5.98, 0.45); put(sfx, peel(2.0), 6.4, 0.3)
    for k in range(6): put(sfx, whoosh(0.32, 300 + 90 * k, 3000 + 500 * k), 6.4 + k / 3, 0.3, 0.6 * (-1) ** k)
    put(sfx, bell(m(81), 0.9), 8.4, 0.22); put(sfx, whoosh(0.6, up=False), 8.42, 0.35); put(sfx, slap(1.2), 8.4, 0.6)
    # E: it slows, the band gives up, the tube tips to a stop
    t = T(0.75); put(sfx, bp(nz(len(t)), 110, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(13 - 11 * t / 0.75) / SR)) * (1 - t / 0.75) ** 0.6, 9.2, 0.75); put(sfx, peel(0.7), 9.2, 0.16)
    for i, n in enumerate((69, 68, 67, 66)): put(mus, pizz(m(n - 12)), 9.2 + i * 0.2 + 0.02 * i * i, 0.42 - 0.05 * i)
    put(sfx, slap(1.5), 9.95, 0.4)
    for i, q in enumerate((10.25, 10.4, 10.55)):
        for k in (2, 1, 0): put(sfx, thud(150 + 30 * i, 0.14), q - k * 0.267, 0.4 if k else 0.6, 0.4 * i - 0.4)
    for q in (10.45, 10.8): put(sfx, tick(900), q, 0.16)
    put(mus, pizz(m(45)), 11.0, 0.55); put(mus, pizz(m(40)), 11.2, 0.55)  # two sad plucks
    # F: typing is the tune
    put(sfx, whoosh(0.3), 11.56, 0.3); put(sfx, tapn(), 11.98, 0.7)
    for i, n in enumerate((69, 72, 76, 72, 69, 76, 77, None, 74, 77, 81, 80)): put(sfx, tick(1900 + 60 * i), 12.1 + (i + 1) * 0.1, 0.4); n and put(mus, pizz(m(n)), 12.1 + (i + 1) * 0.1, 0.34)
    put(sfx, tapn(), 13.5, 0.6); [put(sfx, bell(m(n), 0.7), 13.55 + k * 0.08, 0.13) for k, n in enumerate((76, 81, 84))]
    for i in range(4): put(mus, bass(m(45), 0.2), 12.0 + i * 0.4 + (0.4 if i > 3 else 0), 0.24)
    put(sfx, tapn(), 14.42, 1.0); t = T(1.0); put(sfx, lpf(nz(len(t)), 170) * (t / 1.0) ** 1.6 * (0.7 + 0.3 * np.sin(2 * np.pi * 19 * t)), 13.82, 1.6)
    # G: the whole herd
    put(sfx, boom(1.8), 14.8, 0.85); chase(14.8, 20.4, (C_, G_, Am, E7), [n and n + 3 for n in L1] if 0 else [72, None, 76, None, 79, None, 76, 79, 84, None, 83, None, 79, None, 76, None, 74, None, 79, None, 83, None, 79, 83, 86, None, 83, None, 79, None, 74, None, 72, None, 76, None, 81, None, 76, 81, 84, None, 81, None, 76, None, 72, None, 71, None, 74, None, 80, None, 76, 80, 83, None, 80, None, 76, None, 74, None], 0.95)
    for i in range(10): q = 14.8 + 0.18 * i; put(sfx, roll(0.55, 55 + 12 * (i % 4), 1.8), q, 0.34, rng.uniform(-0.8, 0.8)); put(sfx, thud(60 + 14 * (i % 5), 0.25), q + 0.1, 0.4, rng.uniform(-0.7, 0.7))
    for i in range(3): put(sfx, whoosh(0.4), 16.75 + i * 0.13, 0.18); put(sfx, pop(420 + 90 * i), 17.2 + i * 0.13, 0.45, 0.5 * i - 0.5); put(sfx, thud(130, 0.2), 17.2 + i * 0.13, 0.4)
    put(mus, K_, 20.4, 0.9); put(mus, stab([m(n) for n in (60, 64, 67, 72)], 0.5), 20.4, 0.4); put(mus, bass(m(36), 0.5), 20.4, 0.5); put(mus, marim(m(84)), 20.4, 0.4)
    say = [(0, 0.1), (1, 2.3), (2, 3.7), (3, 6.45), (4, 10.4), (5, 11.8), (6, 15.0), (7, 17.4), (8, 19.5)]
if film == "seacof-the-fold":
    B = 8 / 15; b = lambda q: q * B  # 112.5 bpm; every crease lands where the card does
    def crease(f=1.0): t = T(0.09); return bp(nz(len(t)), 900 * f, 6500 * f) * np.exp(-t * 70) + 0.7 * bp(nz(len(t)), 260 * f, 900 * f) * np.exp(-t * 45)
    def rustle(d, r=17): t = T(d); return bp(nz(len(t)), 1600, 8000) * (0.25 + 0.75 * np.abs(np.sin(2 * np.pi * r * t + 2 * np.sin(9 * t))) ** 3) * np.sin(np.pi * t / d)
    def flap(): return slap(0.7) * 0.8 + thud(120, 0.12) * 0.5
    def harp(f): t = T(0.9); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 5), (2, 0.42, 9), (3, 0.18, 14), (4, 0.08, 20))) * np.minimum(t / 0.002, 1)
    D_, A_, Bm, G_, Em, Fs = (38, (62, 66, 69, 74)), (45, (61, 64, 69, 73)), (47, (62, 66, 71, 74)), (43, (62, 67, 71, 74)), (40, (64, 67, 71, 76)), (42, (61, 66, 69, 73))
    CH = [D_, A_, Bm, G_, D_, A_, G_, Em, Bm, None, D_, A_, Bm, G_, Em, A_, D_, G_, D_, D_, D_]  # two beats each; silence for the blank sheet
    LV = [0.55, 0.6, 0.75, 0.8, 0.85, 0.95, 1, 1, 0.9, 0, 0.6, 0.65, 0.7, 0.8, 1.05, 1.1, 0.75, 0.6, 0.95, 0.7, 0.5]; PT = (0, 2, 1, 3, 2, 1, 3, 2)
    for i, (c, g) in enumerate(zip(CH, LV)):
        if not c: continue
        t0 = 2 * i; last = i >= 18
        put(mus, pad([m(n - 12) for n in c[1][:3]] + [m(c[1][1])], b(2) + 0.35), max(0, b(t0) - 0.02), 0.34 * g)
        if i == 20: continue
        for k in range(8): put(mus, harp(m(c[1][PT[k]] + (12 if k in (3, 6) else 0))), b(t0 + k / 4), (0.30 if k % 4 == 0 else 0.2) * g, 0.35 * (-1) ** k)
        if i >= 1: put(mus, bass(m(c[0]), b(0.9)), b(t0), 0.36 * g); put(mus, bass(m(c[0] + 12), b(0.35)), b(t0 + 1.5), 0.26 * g)
        if 3 <= i <= 8 or 10 <= i <= 15: put(mus, K_, b(t0), 0.6 * g); put(mus, K_, b(t0 + 1), 0.5 * g); [put(mus, H, b(t0 + k + 0.5), 0.12 * g, 0.3) for k in (0, 1)]
        if 5 <= i <= 8 or 13 <= i <= 15: put(mus, CL, b(t0 + 1), 0.24 * g); [put(mus, H, b(t0 + k / 4), 0.06 * g, -0.3) for k in range(8)]
    for q, n in ((0.25, 78), (1.5, 81), (3, 78), (6.5, 73), (8, 76), (10.5, 74), (12, 78), (14.5, 79), (16, 83), (30, 79), (31, 81), (32, 86), (35, 86), (35.5, 90), (36.5, 93)): put(mus, marim(m(n)), b(q), 0.34)
    put(sfx, whoosh(0.5, 200, 2600, False), 0.02, 0.3); put(sfx, rustle(0.45), 0.05, 0.2); put(sfx, flap(), b(1.1), 1.0)
    put(sfx, rip(0.3), b(1.5), 0.35); [put(sfx, whoosh(0.35), b(1.6 + i * 0.04), 0.14, (-0.7, -0.6, 0.6, 0.7)[i]) for i in range(4)]
    for q, f, g in ((2.5, 0.9, 0.6), (2.71, 1, 0.65), (3.07, 1.1, 0.6), (3.25, 1.2, 0.65), (3.55, 1.35, 0.85)): put(sfx, crease(f), b(q), g, rng.uniform(-0.4, 0.4))
    put(sfx, thud(110, 0.3), b(4.1), 0.8)
    for Ts in (6, 10, 14, 18, 21):  # open out, spin edge-on, lie down
        [put(sfx, crease(1.3 - 0.12 * k), b(Ts - 1.22 + 0.17 * k), 0.38, 0.4 * (-1) ** k) for k in range(4) if Ts < 21]
        put(sfx, whoosh(0.62, 260, 4200), b(Ts) - 0.42, 0.42); put(sfx, rustle(0.4, 24), b(Ts) - 0.2, 0.2); Ts < 21 and put(sfx, flap(), b(Ts + 0.5), 0.8)
    t = T(b(1.1)); put(sfx, bp(nz(len(t)), 700, 5200) * np.sin(np.pi * t / t[-1]) ** 0.8, b(6.5), 0.2); put(sfx, crease(1.4), b(7.65), 0.5); put(sfx, thud(170, 0.22), b(8), 0.75); put(sfx, tick(1500), b(8), 0.6); t = T(0.9); put(sfx, bp(nz(len(t)), 3500, 9000) * np.sin(np.pi * t / 0.9) ** 2, b(8.2), 0.06)
    for q, f in ((10.93, 0.8), (11.1, 0.95), (11.17, 1.05)): put(sfx, crease(f), b(q), 0.65)
    put(sfx, thud(95, 0.35), b(11.7), 0.95); put(sfx, crease(0.7), b(11.98), 0.5); put(sfx, pop(520), b(12), 0.9); put(sfx, boom(1.0), b(12), 0.32); [put(sfx, tick(rng.uniform(2200, 5200)), b(12) + 0.1 + 1.1 * rng.random() ** 1.4, 0.13, rng.uniform(-0.8, 0.8)) for _ in range(40)]; [put(sfx, bell(m(n), 0.9), b(12) + 0.07 * k, 0.11) for k, n in enumerate((78, 81, 86))]
    for q, f in ((14.98, 0.85), (15.48, 1.0), (15.7, 1.15)): put(sfx, crease(f), b(q), 0.7)
    put(sfx, pop(420), b(15.85), 0.4, -0.3); put(sfx, pop(520), b(15.93), 0.4, 0.3); put(sfx, rustle(0.45, 28), b(16), 0.34)
    for q in (19.52, 20.02): put(sfx, rustle(0.22, 12), b(q), 0.26); put(sfx, crease(0.7), b(q + 0.4), 0.28)
    put(sfx, tapn(), b(21.55), 0.35)
    for i, q in enumerate((22.25, 23.25, 24.25)): put(sfx, tapn(), b(q), 0.7); put(mus, marim(m((74, 78, 81)[i])), b(q), 0.34)
    for i, q in enumerate((24.75, 25, 25.25)): put(sfx, tick(1900 + 150 * i), b(q), 0.55)
    put(sfx, whoosh(0.5), b(25.6), 0.2); put(sfx, tapn(), b(26.5), 0.9); [put(sfx, bell(m(n), 1.2), b(26.5) + 0.06 * k, 0.16) for k, n in enumerate((81, 86, 90))]
    put(sfx, whoosh(0.7, 200, 4200), b(27.35), 0.5); put(sfx, flap(), b(28.5), 1.0)
    for d in np.linspace(1, 13, 46): q = 28.35 + d * 0.105; put(sfx, crease(rng.uniform(0.8, 1.5)), b(q + 0.5), 0.2, rng.uniform(-0.8, 0.8)); d > 1 and put(mus, harp(m((74, 76, 78, 81, 83, 86, 88, 90)[int(d * 1.7) % 8])), b(28.35 + d * 0.12), 0.07, rng.uniform(-0.7, 0.7))
    for d in np.linspace(0, 11, 60): q = 29.95 + d * 0.075; put(sfx, crease(rng.uniform(0.8, 1.4)), b(q + 0.55), 0.24, rng.uniform(-0.8, 0.8)); put(sfx, thud(rng.uniform(90, 190), 0.2), b(q + 1.25), 0.2, rng.uniform(-0.8, 0.8))
    put(sfx, boom(1.6), b(31.2), 0.55); put(sfx, whoosh(0.95, 160, 2600, False), b(32.1), 0.5)
    put(sfx, whoosh(1.0, 300, 6000), b(35) - 0.95, 0.26); put(sfx, crease(1.2), b(34.95), 0.7); put(sfx, thud(80, 0.5, 0.3), b(35), 0.8); [put(sfx, bell(m(n), 2.2), b(35) + 0.05 * k, 0.2) for k, n in enumerate((74, 81, 86, 90))]
    put(sfx, tapn(), 21.06, 0.35)
    say = [(0, 0.2), (1, 3.45), (2, 5.5), (3, 7.65), (4, 9.72), (5, 11.35), (6, 12.98), (7, 15.35), (8, 18.95), (9, 20.55)]
if film == "seacof-one-basket":
    B = 14 / 30; b = lambda q: q * B  # 128.57 bpm
    def gulp(d=0.3, f=430):  # something large going down a small throat, then a glug
        t = T(d); a = np.sin(2 * np.pi * np.cumsum(f * np.exp(-t * 4.6 / d * 0.42)) / SR) * np.sin(np.pi * np.minimum(t / d, 1)) ** 0.7; t2 = T(0.13); g = np.sin(2 * np.pi * np.cumsum(130 + 330 * (t2 / 0.13) ** 1.6) / SR) * np.sin(np.pi * t2 / 0.13); x = np.zeros(len(t) + len(t2)); x[:len(t)] += 0.6 * a + 0.35 * bp(nz(len(t)), 240, 1500) * np.sin(np.pi * t / d); x[len(t):] += 1.1 * g; return x
    def squeal(d): t = T(d); f = 210 + 190 * t / d + 26 * np.sin(2 * np.pi * 11 * t); return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 420, 2600) * (0.55 + 0.45 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d) ** 0.6
    def burp(): t = T(0.3); f = 105 - 80 * t; w = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.06 * np.sin(2 * np.pi * 27 * t))) / SR)); return (bp(w, 260, 620) + 0.6 * bp(w, 800, 1300)) * np.sin(np.pi * t / 0.3) ** 0.7
    def pluck(f): t = T(0.3); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 13) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 24)) * np.exp(-t * 12) * np.minimum(t / 0.002, 1)
    P1 = ((60, 63, 67, 70), (65, 68, 72, 75), (58, 62, 65, 68), (63, 67, 70, 74)); P2 = ((63, 67, 70, 74), (58, 62, 65, 70), (60, 63, 67, 70), (56, 60, 63, 67))
    L1 = [0, None, 2, 3, None, 2, None, 4, None, 3, 2, None, 4, None, 5, None]; L2 = [4, None, None, 2, None, 3, None, None, 4, None, 5, None, 3, None, 2, None]
    # A: it lands, it teeters, nobody breathes, it goes
    put(sfx, whoosh(0.4, 160, 1900, False), 0.0, 0.5); put(sfx, thud(58, 0.6), b(0.85), 1.25); put(sfx, slap(0.6), b(0.85), 0.7); put(mus, bass(m(36), 0.3), b(0.85), 0.5)
    for i, n in enumerate((48, 55, 51, 55, 48)): put(mus, pluck(m(n)), b(1.35 + 0.4 * i), 0.4 - 0.03 * i, 0.2 * (-1) ** i)
    for i in range(3): t = T(0.24); put(sfx, bp(np.sign(np.sin(2 * np.pi * np.cumsum(150 + 40 * i + 300 * t) / SR)), 260, 2000) * np.sin(np.pi * t / 0.24), b(1.5 + 0.55 * i), 0.13)
    put(sfx, squeal(b(0.75)), b(3.42), 0.24); put(sfx, gulp(b(0.8), 360), b(3.45), 0.95); put(sfx, pop(300), b(4.35), 0.8); put(sfx, thud(70, 0.3), b(4.38), 0.7); put(sfx, burp(), b(4.5), 0.42); put(sfx, thud(105, 0.2), b(5.05), 0.6); [put(sfx, tick(rng.uniform(1500, 3000)), b(4.9 + 0.09 * i), 0.09, rng.uniform(-0.6, 0.6)) for i in range(8)]
    put(mus, pluck(m(60)), b(5.0), 0.4); put(mus, pluck(m(55)), b(5.33), 0.38); put(mus, pluck(m(60)), b(5.66), 0.42); put(mus, CL, b(5.5), 0.22); put(mus, CL, b(5.75), 0.3)
    # B: the feast. each arrival gulps on the grid
    groove(b(6), b(15.6), 128.5714, P1, L1, kpat=(0, 1, 2, 3), swing=0.1, level=lambda t: 1.0)
    for i in range(3): q = 6.75 + 0.6 * i; put(sfx, boing(300 + 50 * i), b(q - 0.85), 0.26, 0.7 * (-1) ** (i + 1)); put(sfx, rip(0.2) * 0.4 + 0, b(q), 0.25); put(sfx, gulp(b(0.42), 520), b(q + 0.02), 0.62)
    for i in range(2): q = 8.6 + 0.98 * i; put(sfx, whoosh(0.35), b(q - 0.8), 0.25, 0.6 * (-1) ** i); put(sfx, gulp(b(0.78), 400), b(q), 0.62); [put(sfx, pop(rng.uniform(700, 1500)), b(q + 0.055 * k), 0.2, rng.uniform(-0.4, 0.4)) for k in range(15)]
    for i in range(5): q = 10.6 + 0.33 * i; put(sfx, tick(1100), b(q - 0.5), 0.3, -0.5); put(sfx, boing(420 + 45 * i), b(q - 0.45), 0.2, -0.4); put(sfx, gulp(b(0.26), 620 + 40 * i), b(q + 0.02), 0.5)
    for i in range(7): q = 12.55 + 0.22 * i; put(sfx, pop(520 + 60 * i), b(q), 0.4, 0.5 * (-1) ** i); put(sfx, gulp(b(0.2), 700 + 50 * i), b(q + 0.03), 0.4)
    put(sfx, whoosh(0.95, 200, 5200), b(13.9), 0.5); put(sfx, whoosh(0.9, 260, 7000), b(14.7), 0.5); [put(sfx, gulp(0.1, rng.uniform(520, 1000)), b(14.45 + 0.11 * i), 0.3, rng.uniform(-0.5, 0.5)) for i in range(11)]
    # C: bigger on the inside: the band drops away, the walls rush by
    put(sfx, whoosh(0.8, 140, 2600, False), b(15.7), 0.8); put(sfx, boom(2.0), b(16.5), 0.75); d = b(5.6); t = T(d); put(sfx, bp(nz(len(t)), 160, 900) * np.minimum(t / 0.3, 1) * np.maximum(0, 1 - t / d) ** 0.8, b(16.5), 0.32)
    for i, k in enumerate(np.linspace(0, 1, 27)): q = 16.5 + 5.5 * (1 - (1 - k) ** (1 / 2.4)); q < 21.2 and put(sfx, whoosh(0.16, 500, 3200), b(q), 0.13, 0.6 * (-1) ** i)
    for i, c in enumerate(((56, 63, 67, 70), (58, 65, 68, 74), (60, 67, 70, 75))): put(mus, pad([m(n) for n in c], b(2) + 0.3), b(16.5 + 2 * i) - 0.05, 0.6); put(mus, bass(m(c[0] - 12), b(1.8)), b(16.5 + 2 * i), 0.3)
    for i in range(22): put(mus, marim(m((87, 82, 79, 75, 74, 70, 67, 63)[i % 8])), b(16.5 + i / 4), 0.15, 0.5 * (-1) ** i)
    # D: the real order
    put(sfx, thud(120, 0.25), b(22), 0.35); groove(b(22), b(30), 128.5714, P2, L2, kpat=(0, 2), level=lambda t: 0.62, swing=0.1)
    put(sfx, tapn(), b(23), 0.55); put(sfx, tick(2000), b(23.5), 0.6); put(sfx, tick(2250), b(23.8), 0.6); put(sfx, whoosh(0.22), b(25.2), 0.16); put(sfx, tapn(), b(26.8), 0.7); put(sfx, whoosh(0.22), b(26.9), 0.16)
    for q, ns in ((24.5, (75, 79)), (26, (79, 82))): put(sfx, tapn(), b(q), 0.8); [put(sfx, bell(m(n), 0.7), b(q) + 0.05 + 0.08 * k, 0.17) for k, n in enumerate(ns)]
    put(sfx, pop(700), b(29.3), 0.55); put(sfx, whoosh(b(1.7), 180, 6000), b(29.35), 0.6); [put(mus, CL, b(30 + k / 6), 0.1 + 0.045 * k) for k in range(6)]
    # E: tip it out
    groove(b(31), b(38), 128.5714, P1, L1, kpat=(0, 1, 2, 3), swing=0.1); put(sfx, whoosh(0.5, up=False), b(31.1), 0.4); put(sfx, slap(0.7), b(32.1), 0.4)
    for i in range(13): q = 32.35 + 0.32 * i; put(sfx, pop(300 + 35 * i), b(q + 0.05), 0.5, 0.2 * (-1) ** i); put(sfx, thud((72, 84, 190, 96, 130, 140, 135, 170, 230, 235, 200, 210, 250)[i], 0.24), b(q + 0.95), 0.62, max(-0.8, min(0.8, (-0.98, 0.88, 1.98, -0.95, 0.85, -1.72, 1.42, 0, -1.02, 1.15, -1.72, 1.85, -0.95)[i] * 0.4)))
    put(sfx, whoosh(0.42, up=False), b(37.0), 0.4); put(sfx, thud(76, 0.5), b(38), 1.1); put(sfx, tick(900), b(38.05), 0.5); put(sfx, thud(110, 0.2), b(38.6), 0.4)
    put(mus, K_, b(38), 0.9); put(mus, stab([m(n) for n in (63, 67, 70, 75)], 0.5), b(38), 0.45); put(mus, bass(m(39), 0.5), b(38), 0.5)
    groove(b(39), b(44), 128.5714, P2, L2, kpat=(0, 2), level=lambda t: 0.55, swing=0.1); put(sfx, tapn(), 20.05, 0.35); put(mus, stab([m(n) for n in (63, 67, 70, 75)], 0.6), b(44), 0.35); put(mus, bass(m(39), 0.6), b(44), 0.45); [put(mus, marim(m(n)), b(44) + 0.05 * k, 0.3) for k, n in enumerate((75, 79, 82, 87))]
    say = [(0, 0.36), (1, 2.0), (2, 2.86), (3, 3.74), (4, 4.72), (5, 5.64), (6, 6.52), (7, 7.95), (8, 10.45), (9, 12.7), (10, 17.78), (11, 19.6)]
if film == "seacof-the-refill":
    B = 0.5; b = lambda q: q * B  # 120 bpm
    def flaps(q0, dur, f, g, pan, lo=260, hi=1700):  # card wings beating: soft push down, papery tail
        n = int(dur * B * f)
        for k in range(n): t = T(0.105); x = bp(nz(len(t)), lo, hi) * np.sin(np.pi * t / 0.105) ** 1.5 + 0.5 * lpf(nz(len(t)), 220) * np.sin(np.pi * t / 0.105); e = k / n; put(sfx, x, b(q0) + (k + 0.15) / f, g * (0.35 + 0.9 * e) * (1 - max(0, e - 0.8) * 3), pan * e)
    def turn(q, g=1.0, f=120, pan=0.0): put(sfx, whoosh(0.2, 300, 3400), b(q) + 0.02, 0.3 * g, pan); put(sfx, thud(f, 0.24), b(q + 0.72), 0.6 * g, pan); put(sfx, tick(1500), b(q + 0.72), 0.22 * g, pan)
    P1 = ((57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65), (60, 64, 67, 71)); L1 = [None, 2, None, 3, 4, None, 3, None, 2, None, None, 1, 2, None, 3, None]; L2 = [4, None, 3, None, 2, None, None, 3, None, 4, None, 5, None, 4, None, None]
    # A: business is good. Every pack that leaves takes a bit of the band with it
    groove(0, b(4), 120, P1, L1, kpat=(0, 1, 2, 3), swing=0.08, level=lambda t: 0.95)
    groove(b(4), b(5), 120, P1[1:], [None], kpat=(0, 1), stabs=False, level=lambda t: 0.7); [put(mus, H, b(5 + k / 2), 0.08 - 0.02 * k) for k in range(4)]; put(mus, bass(m(33), 0.3), b(5), 0.3)
    out = [(-0.75, -1, 1), (0.75, -.3, 0), (1.25, 1, 1), (1.5, -.8, 1), (2, .9, 0), (2.5, -1, 0), (2.75, .9, 1), (3, .7, 0), (3.25, -.8, 2), (3.5, -.4, 1), (3.75, .5, 0), (4, .2, 1), (4.25, -1, 2), (4.5, -1, 1), (4.75, 1, 1), (5, -.5, 1), (5.25, .8, 1)]
    for i, (q, pan, kind) in enumerate(out):
        put(sfx, bell(m((76, 79, 81, 84, 86, 88, 91, 93)[i % 8]), 0.6), max(0, b(q)), 0.11, pan * 0.5); put(sfx, pop(330 + 22 * i), max(0, b(q)), 0.4, pan * 0.4); put(sfx, whoosh(0.5, 200, 3600), b(q + 1.5), 0.2, pan * 0.8)
        if kind: flaps(max(0, q), 2.7, 4.6 if kind == 1 else 3.6, 0.2, pan)
    # B: the last one looks round, and thinks better of it
    for q, f in ((6.4, 520), (7.2, 430), (8.0, 480)): put(sfx, boing(f), b(q), 0.3); put(sfx, thud(200, 0.12), b(q + 0.35), 0.25)
    put(sfx, pop(520), b(8.45), 0.4); flaps(8.9, 2.2, 4.6, 0.3, 0.5); put(sfx, whoosh(0.5, 200, 3000), b(10.2), 0.2, 0.5)
    d = b(7); t = T(d); put(sfx, lpf(nz(len(t)), 260) * np.sin(np.pi * t / d) ** 0.5, b(6.5), 0.05)  # an empty room
    x, sr = sf.read(ROOT / "assets/vo/line2.wav"); x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x); x /= np.abs(x).max()
    for i, (t0, g) in enumerate(((5.64, 0.34), (5.93, 0.2), (6.22, 0.1), (6.51, 0.05))): put(sfx, bp(x, 300 + 60 * i, 3000 - 480 * i), t0, g * 1.5, 0.5 * (-1) ** i)
    # C: the shop. Each tap turns a bay, each turn adds a note
    put(sfx, whoosh(0.6, 160, 2600), b(13.0), 0.5); put(sfx, thud(110, 0.35), b(14.15), 0.55); put(sfx, tick(900), b(14.15), 0.3)
    for i, c in enumerate(((57, 64, 67, 72), (62, 65, 69, 76), (55, 62, 67, 71), (60, 64, 67, 76))): put(mus, pad([m(n) for n in c], b(2) + 0.35), b(14.3 + 2 * i), 0.42)
    taps = (16.5, 17.5, 18.25, 19, 19.5, 20, 20.25, 20.5, 20.75)
    for i, q in enumerate(taps): put(sfx, tapn(), b(q), 0.75); n = (60, 64, 67, 69, 72, 74, 76, 79, 84)[i]; put(mus, marim(m(n)), b(q), 0.5); put(mus, bell(m(n + 12), 0.8), b(q), 0.13); put(mus, bass(m(n - 24), 0.16), b(q), 0.2); turn(q + 0.06, 0.85, 105 + 14 * i, 0.4 * (i % 3 - 1))
    [put(mus, H, b(19 + k / 4), 0.04 + 0.008 * k) for k in range(8)]
    put(sfx, tapn(), b(22), 1.0); [put(sfx, bell(m(n), 1.0), b(22) + 0.06 + 0.08 * k, 0.17) for k, n in enumerate((79, 84, 88))]; put(sfx, whoosh(b(0.95), 160, 7000), b(22.05), 0.55)
    # D: the whole wall. One ring of bays per word
    put(sfx, boom(1.8), b(23), 0.75); groove(b(23), b(33.5), 120, P1, L2, kpat=(0, 1, 2, 3), swing=0.08)
    for k, q in enumerate((22.9, 24.4, 25.9, 27.4)):
        put(sfx, whoosh(0.7, 200, 4200 + 600 * k), b(q), 0.32); put(sfx, thud(90 - 6 * k, 0.4), b(q + 0.1), 0.6)
        for i in range(26 + 8 * k): z = rng.uniform(0, 1) ** 0.8; put(sfx, slap(rng.uniform(0.7, 2.0)), b(q + 0.5 + 1.15 * z), 0.09, rng.uniform(-1, 1) * z)
    put(sfx, whoosh(0.8, 160, 6500), b(29.4), 0.55); [put(sfx, slap(rng.uniform(0.6, 1.8)), b(29.8 + 1.5 * i / 60), 0.1, rng.uniform(-0.8, 0.8)) for i in range(60)]; [put(mus, CL, b(30 + k / 8), 0.07 + 0.03 * k) for k in range(8)]
    put(sfx, boom(1.8), b(31), 0.7); put(mus, stab([m(n) for n in (60, 64, 67, 72, 76)], 0.6), b(31), 0.4)
    put(sfx, whoosh(1.2, 140, 5200, False), b(33.7), 0.6); [put(sfx, slap(rng.uniform(0.6, 1.6)), b(34 + 1.6 * i / 40), 0.09, rng.uniform(-0.8, 0.8)) for i in range(40)]; put(sfx, thud(70, 0.5), b(36), 0.9); put(mus, stab([m(n) for n in (60, 64, 67, 71)], 0.5), b(36), 0.3)
    # E: it starts again, and one click sorts it
    groove(b(36), b(44), 120, P1[2:] + P1[:2], L1, kpat=(0, 2), swing=0.08, level=lambda t: 0.6)
    for i, (q, pan) in enumerate(((38, .8), (38.5, -.8), (39, .2))): put(sfx, bell(m((84, 88, 91)[i]), 0.7), b(q), 0.14, pan * 0.5); put(sfx, pop(360 + 60 * i), b(q), 0.4, pan * 0.4); flaps(q, 1.6, 4.6, 0.2, pan)
    put(sfx, tapn(), 20.3, 0.7)
    for i, q in enumerate((40.7, 40.95, 41.2)): turn(q, 0.95, 120 - 14 * i, (0.6, -0.6, 0)[i]); put(mus, bell(m((79, 84, 88)[i]), 0.9), b(q + 0.72), 0.14)
    put(mus, K_, b(44), 0.7); put(mus, stab([m(n) for n in (60, 64, 67, 71, 76)], 0.7), b(44), 0.35); put(mus, bass(m(36), 0.6), b(44), 0.45); [put(mus, marim(m(n)), b(44) + 0.05 * k, 0.3) for k, n in enumerate((72, 76, 79, 84))]
    say = [(0, 0.12), (1, 2.22), (2, 5.28), (3, 6.85), (4, 11.5), (5, 12.25), (6, 13.0), (7, 13.72), (8, 15.05), (9, 18.05), (10, 20.85)]
spans = []
for i, t0 in say:
    x, sr = sf.read(ROOT / f"assets/vo/line{i}.wav"); x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
    x = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), x); x /= np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2)) / 0.17; x = np.tanh(x * 1.1); put(vo, x, t0); spans.append((round(t0, 2), round(t0 + len(x) / SR, 2)))
assert all(a[1] <= b[0] + 0.02 for a, b in zip(spans, spans[1:])) and spans[-1][1] < DUR, spans
duck = np.ones(N)
for a, z in spans: duck[int(max(0, a - 0.08) * SR):int((z + 0.12) * SR)] = 0
k = int(0.09 * SR); duck = np.convolve(duck, np.ones(k) / k, "same"); env = duck[:, None]
# short room so the synthesis sits in one space
ir = nz(int(0.5 * SR)) * np.exp(-T(0.5) * 11); ir = bp(ir, 250, 6000); F = 2 ** int(np.ceil(np.log2(N + len(ir)))); rev = lambda x: np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:N]
wet = np.stack([rev(sfx[:, 0]), np.roll(rev(sfx[:, 1]), 300)], 1); wet *= 0.10 * np.sqrt(np.mean(sfx ** 2)) / (np.sqrt(np.mean(wet ** 2)) + 1e-9) * 2
mix = mus * (0.42 + 0.58 * env) * 0.75 + (sfx + wet) * (0.62 + 0.38 * env) * 0.8 + vo[:, None] * 1.05
fade = np.minimum(1, (DUR - np.arange(N) / SR) / (0.12 if film == "seacof-size-up" else 1.0)); mix = np.tanh(mix * fade[:, None] * 0.9)
(ROOT / "assets/audio").mkdir(parents=True, exist_ok=True); w = "/dev/shm/" + film + ".wav"; sf.write(w, mix / max(1, np.abs(mix).max()), SR)
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-nostats", "-i", w, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-af", f"volume={-13.8 - I}dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", str(ROOT / "assets/audio/mix.m4a")], check=True); Path(w).unlink()
print(film, "raw LUFS", I, "vo", spans)
