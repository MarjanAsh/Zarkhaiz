#!/usr/bin/env python3
"""Stage 2: synthesized music bed and sound effects (numpy, no samples, free to use).
Writes work/snd/*.wav. Music: a soft lo-fi beat, 90 BPM, A minor, with stops given in cues.json."""
import numpy as np, json, os, wave
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "work", "snd"); os.makedirs(D, exist_ok=True)
SR = 48000
rng = np.random.default_rng(7)


def save(name, x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = np.stack([x, x], 1)
    pk = np.abs(x).max() or 1; x = x / pk * 0.89
    with wave.open(os.path.join(D, name), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def t_(d): return np.arange(int(d * SR)) / SR


def lp(x, fc):  # one-pole low-pass
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y


def svf_bp(x, fcs, q=4.0):  # band-pass with moving centre
    y = np.empty_like(x); low = band = 0.0
    for i, v in enumerate(x):
        f = 2 * np.sin(np.pi * fcs[i] / SR); high = v - low - band / q
        band += f * high; low += f * band; y[i] = band
    return y


# ---------- SFX ----------
def whoosh(d=0.42, f0=400, f1=4500):
    t = t_(d); n = rng.standard_normal(len(t))
    fc = f0 * (f1 / f0) ** np.sin(np.pi / 2 * np.minimum(t / (d * 0.7), 1))
    y = svf_bp(n, fc, 2.5); env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    return y * env


def pop(f=900, d=0.09):
    t = t_(d); ph = 2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-t * 60))) / SR
    return np.sin(ph) * np.exp(-t * 38)


def ding(f=1318.5, d=0.7):
    t = t_(d); y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 3 * k)) for k, a in [(1, 1), (2, .35), (3, .12), (4.2, .08)])
    return y * np.minimum(1, t / 0.003)


def error_buzz(d=0.32):
    t = t_(d); y = np.sign(np.sin(2 * np.pi * 140 * t)) * 0.5 + np.sin(2 * np.pi * 147 * t)
    y = lp(y, 1800) * np.exp(-t * 6) * np.minimum(1, t / 0.005)
    y[int(0.13 * SR):int(0.16 * SR)] *= 0.1  # two short honks
    return y


def boom(d=1.1):
    t = t_(d); y = np.sin(2 * np.pi * np.cumsum(42 + 120 * np.exp(-t * 9)) / SR) * np.exp(-t * 3.5)
    n = lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 9) * 0.8
    return (y + n) * np.minimum(1, t / 0.002)


def notif(d=0.45):
    return np.concatenate([ding(1567.98, 0.16) * 0.8, ding(2093.0, d - 0.16)])


def riser(d=1.6):
    t = t_(d); n = rng.standard_normal(len(t))
    fc = 300 * (6000 / 300) ** (t / d); y = svf_bp(n, fc, 3) * (t / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2 * t / d)) / SR) * 0.25 * (t / d) ** 2
    return y + tone


def tick(d=0.04):
    t = t_(d); return rng.standard_normal(len(t)) * np.exp(-t * 300)


# ---------- music ----------
def music(dur, stops):
    bpm = 90; beat = 60 / bpm; L = int((dur + 1) * SR); out = np.zeros(L)
    def add(x, at, g=1.0):
        i = int(at * SR)
        if i >= L: return
        j = min(L, i + len(x)); out[i:j] += g * x[:j - i]
    kick = (lambda t: np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 7))(t_(0.45))
    snare = (lambda t: lp(rng.standard_normal(len(t)), 5000) * np.exp(-t * 18) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4)(t_(0.3))
    hat = (lambda t: (rng.standard_normal(len(t)) - lp(rng.standard_normal(len(t)), 6000)) * np.exp(-t * 60))(t_(0.08))
    # A minor lo-fi: Am9 - Fmaj7 - Cmaj7 - G6 (one bar each)
    chords = [[220, 261.63, 329.63, 392, 493.88], [174.61, 220, 261.63, 329.63, 392],
              [130.81, 196, 246.94, 329.63, 392], [196, 246.94, 293.66, 329.63, 392]]
    bass = [110, 87.31, 65.41, 98]
    def keys(freqs, d):  # soft electric-piano: sine + bell partial, tremolo
        t = t_(d); y = sum(np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 3) for f in freqs)
        return y * np.exp(-t * 0.6) * (0.85 + 0.15 * np.sin(2 * np.pi * 4.5 * t)) * np.minimum(1, t / 0.01)
    bar = 4 * beat; nb = int(dur / bar) + 2
    for b in range(nb):
        t0 = b * bar; c = b % 4
        add(keys(chords[c], bar), t0, 0.10)
        tb = t_(bar); add(np.sin(2 * np.pi * bass[c] * tb) * np.exp(-tb * 0.8) * np.minimum(1, tb / 0.02), t0, 0.30)
        for k in [0, 2.5]: add(kick, t0 + k * beat, 0.55)
        for k in [1, 3]: add(snare, t0 + k * beat, 0.22)
        for k in range(8): add(hat, t0 + k * beat / 2 + (0.03 if k % 2 else 0), 0.06 + 0.03 * (k % 2 == 0))
    crackle = np.zeros(L); idx = rng.integers(0, L, int(dur * 9)); crackle[idx] = rng.standard_normal(len(idx)) * 0.15
    out += lp(crackle, 3000) + lp(rng.standard_normal(L), 900) * 0.004
    out = lp(out, 5200)  # warm, dusty top
    g = np.ones(L)  # stops before a punchline: dip over 60 ms, silent, back on the hit
    for a, b in stops:
        i, j = int(a * SR), int(b * SR); r = int(0.06 * SR)
        g[i:j] = 0; g[max(0, i - r):i] *= np.linspace(1, 0, min(r, i)); g[j:j + r] = np.linspace(0, 1, r) * g[j:j + r] if j + r < L else g[j:j + r]
    out *= g
    fade = int(1.2 * SR); out[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR)); out[int(dur * SR) - fade:int(dur * SR)] *= np.linspace(1, 0, fade); out[int(dur * SR):] = 0
    return out[:int(dur * SR)]


if __name__ == "__main__":
    cues = json.load(open(os.path.join(H, "work", "cues.json")))
    for name, x in [("whoosh", whoosh()), ("swish", whoosh(0.26, 900, 7000)), ("pop", pop()), ("ding", ding()), ("error", error_buzz()),
                    ("boom", boom()), ("notif", notif()), ("riser", riser()), ("tick", tick())]:
        save(name + ".wav", x)
    save("music.wav", music(cues["duration"], cues["music_stops"]))
    print("sounds written")
