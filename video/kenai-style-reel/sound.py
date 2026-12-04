"""Sound for "Pehla Order": our own generated music bed and two effects (no samples, no third-party track).

Usage: python3 video/kenai-style-reel/sound.py <out.wav>
0-8.3 s: low note + heartbeat that speeds up (tension). 8.3-8.7 s: silence. 8.7 s: notification ting, a short rise.
9.6 s: the beat drops (109.09 BPM, bar = 2.2 s, so the cuts at 11.8, 15.1 and 19.5 s land on beats).
15.1-17.3 s: the groove goes muffled (he freezes). 19.75 s: the phone buzzes again, the groove stops dead and the low
note of the opening returns, so the last second sounds like the first and the reel loops.
Phone buzz at 0.04 / 0.92 s and 19.75 / 20.63 s. Nothing on his movements (standing rule).
"""
import sys, wave
import numpy as np

SR = 48000; DUR = 22.25; N = int(DUR * SR)
rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def add(bus, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]; l = gain * np.sqrt((1 - pan) / 2); r = gain * np.sqrt((1 + pan) / 2)
    bus[i:i + len(x), 0] += x * l * 1.414; bus[i:i + len(x), 1] += x * r * 1.414
def filt(x, fc, order=2, high=False):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); f[0] = 1e-6
    h = 1 / np.sqrt(1 + ((fc / f) if high else (f / fc)) ** (2 * order))
    return np.fft.irfft(X * (h[:, None] if x.ndim > 1 else h), len(x), axis=0)
def fade(n, a, b): return np.linspace(a, b, max(1, int(n * SR)))
def midi(m): return 440 * 2 ** ((m - 69) / 12)

tension = np.zeros((N, 2)); groove = np.zeros((N, 2)); fx = np.zeros((N, 2))

# ---------- tension: low D, a thin minor pad, heartbeat ----------
def drone(d):
    t = T(d); f = midi(38)
    x = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2.006 * f * t) + .22 * np.sin(2 * np.pi * 2.994 * f * t)
    pad = sum(np.sin(2 * np.pi * midi(m) * t * (1 + .0015 * np.sin(2 * np.pi * .21 * t + k))) for k, m in enumerate((62, 65, 69))) * .07
    return (x * .20 + pad * 1.6) * (1 + .12 * np.sin(2 * np.pi * .31 * t))
def thump(f0=118, f1=56, d=.30, a=1.0):                 # heartbeat with overtones, so a phone speaker plays it
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t / .05)
    return a * np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .085) * .7
d1 = drone(8.34); d1[-int(.12 * SR):] *= fade(.12, 1, 0); d1[:int(.05 * SR)] *= fade(.05, .0, 1)
add(tension, d1, 0.0, .50)
t = 0.62; gap = 1.02
while t < 8.15:                                   # lub-dub, getting faster
    add(tension, thump(), t, .95); add(tension, thump(100, 50, .26, .7), t + min(.19, gap * .3), .95)
    t += gap; gap = max(.50, gap * .87)
r = T(1.5); rise = filt(rng.standard_normal(len(r)), 2500, 1) * (r / 1.5) ** 2.2 * .16     # breath of air into the silence
add(tension, rise * np.r_[np.ones(len(r) - int(.03 * SR)), fade(.03, 1, 0)][:len(r)], 6.8, 1.0)
d2 = drone(DUR - 20.05); d2[:int(1.1 * SR)] *= fade(1.1, 0, 1) ** 1.5                      # the low note comes back for the loop
add(tension, d2, 20.05, .50)
add(tension, thump(), 21.2, .95); add(tension, thump(100, 50, .26, .7), 21.39, .95)

# ---------- effects: phone buzz, notification ----------
def buzz(d=.46):
    t = T(d); am = .5 + .5 * np.sign(np.sin(2 * np.pi * 27 * t)) * .9
    body = np.sin(2 * np.pi * 172 * t) + .5 * np.sin(2 * np.pi * 344 * t) + .3 * np.sin(2 * np.pi * 516 * t)
    rattle = filt(rng.standard_normal(len(t)), 1400, 2, high=True) * .30
    e = np.minimum(1, t / .012) * np.minimum(1, (d - t) / .03)
    return (body * .55 + rattle) * am * e
for t0 in (0.04, 0.92, 19.75, 20.63): add(fx, buzz(), t0, .40, -.05)
def bell(m, d=1.3):
    t = T(d); f = midi(m)
    return (np.sin(2 * np.pi * f * t) + .42 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / .12) + .2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / .05)) * np.exp(-t / .34) * np.minimum(1, t / .003)
add(fx, bell(88), 8.70, .34, .1); add(fx, bell(93), 8.83, .34, -.1)
up = T(.62); sw = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (up / .62 * 1.6)) / SR) * (up / .62) ** 2 * .10 + filt(rng.standard_normal(len(up)), 5000, 1, high=True) * (up / .62) ** 3 * .10
add(fx, sw, 8.98, 1.0)

# ---------- groove from 9.6 s: 109.09 BPM, D major ----------
BAR = 2.2; BEAT = BAR / 4; E8 = BEAT / 2; DROP = 9.6; STOP = 19.78
def kick():
    t = T(.34); f = 44 + 110 * np.exp(-t / .028)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13) + .25 * filt(rng.standard_normal(len(t)), 3000, 1, high=True) * np.exp(-t / .004)
def clap():
    t = T(.22); n = filt(filt(rng.standard_normal(len(t)), 900, 2, high=True), 6500, 1)
    return n * (np.exp(-t / .045) + .6 * np.exp(-np.abs(t - .012) / .004) + .5 * np.exp(-np.abs(t - .024) / .004)) * .55
def hat(o=False):
    t = T(.16 if o else .05); return filt(rng.standard_normal(len(t)), 7500, 2, high=True) * np.exp(-t / (.05 if o else .013)) * .32
def bass(m, d):
    t = T(d); f = midi(m)
    return filt(sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 4)), 420, 2) * np.minimum(1, t / .006) * np.exp(-t / (d * .7))
def pluck(m, d=.42):
    t = T(d); f = midi(m)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .06) + .22 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / .03)) * np.exp(-t / .13) * np.minimum(1, t / .002)
def mallet(m, d=.6):
    t = T(d); f = midi(m)
    return (np.sin(2 * np.pi * f * t) + .30 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .035) + .10 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t / .012)) * np.exp(-t / .19) * np.minimum(1, t / .002)
ROOT_ = [38, 35, 31, 33]                                                    # D, B, G, A
CH = [(62, 66, 69), (59, 62, 66), (55, 59, 62), (57, 61, 64)]
LEAD = [[(0, 81), (1.5, 78), (3, 81), (4, 83), (5.5, 81), (7, 78)], [(0, 83), (1.5, 81), (3, 78), (4, 74), (5.5, 78), (7, 81)],
        [(0, 79), (1.5, 83), (3, 86), (4, 83), (5.5, 81), (7, 79)], [(0, 81), (1.5, 85), (3, 88), (4, 85), (5.5, 83), (7, 81)]]
lead = np.zeros((N, 2))
boom = T(1.2); add(groove, np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-boom / .09)) / SR) * np.exp(-boom / .4), DROP, .8)
b = 0
while DROP + b * BAR < STOP:
    t0 = DROP + b * BAR; c = b % 4
    for q in range(4):
        if t0 + q * BEAT < STOP: add(groove, kick(), t0 + q * BEAT, .95)
        if q in (1, 3) and t0 + q * BEAT < STOP: add(groove, clap(), t0 + q * BEAT, .60, .08)
    for e in range(8):
        te = t0 + e * E8
        if te >= STOP: break
        if e % 2 == 1: add(groove, hat(e == 7), te, .5, .25); add(groove, bass(ROOT_[c] + (12 if e in (3, 7) else 0), E8 * .95), te, .62)
        if e in (0, 3, 6): add(groove, sum(pluck(m) for m in CH[c]) / 3, te, .34, -.2)
        if e in (1, 4): add(groove, sum(pluck(m + 12, .3) for m in CH[c]) / 3, te, .20, .3)
    for e, m in LEAD[c]:
        if t0 + e * E8 < STOP: add(lead, mallet(m), t0 + e * E8, .30, .12 if e % 2 else -.12)
    b += 1
dl = int(E8 * 1.5 * SR); echo = np.zeros_like(lead); echo[dl:] = lead[:-dl] * .30; echo[2 * dl:] += lead[:-2 * dl] * .12
cut = int(STOP * SR); echo[cut:] *= np.exp(-np.arange(N - cut) / (.10 * SR))[:, None]
groove += lead + echo
low = filt(groove, 420, 2) * .75                                              # muffled copy for the freeze
m = np.zeros(N); a, bq = int(15.1 * SR), int(17.3 * SR); m[a:bq] = 1
k = int(.05 * SR); m = np.convolve(m, np.ones(k) / k, mode="same")
groove = groove * (1 - m[:, None]) + low * m[:, None]
g = np.ones(N); g[cut:] = 0; kk = int(.02 * SR); g = np.convolve(g, np.ones(kk) / kk, mode="same")
groove *= g[:, None]

mix = tension * .42 + groove * .62 + fx
mix = np.tanh(mix * 1.15) / 1.15
mix /= np.abs(mix).max() / .89
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1], round(len(mix) / SR, 3), "s")
