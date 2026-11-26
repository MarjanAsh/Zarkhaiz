"""Find drawn-out vowels and filler sounds ("aaa", "eee", "ooo", "ummm") in a 16 kHz mono wav.

A filler/drawl = a voiced stretch whose spectrum hardly changes for >= MIN_RUN seconds (speech changes its
spectrum every 50-100 ms; a held vowel does not). Output: JSON list of runs with the Whisper word they fall in.
Usage: vp-py work/tools/find_fillers.py <wav16k> <words.json> <out.json> [t0 t1]   (numpy only)
"""
import json
import sys
import wave

import numpy as np

wav, words_p, out_p = sys.argv[1], sys.argv[2], sys.argv[3]
T0, T1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, 1e9)
MIN_RUN, HOP, WIN = 0.28, 0.01, 0.032

with wave.open(wav) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop, win = int(HOP * sr), int(WIN * sr)
n = (len(x) - win) // hop
idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
fr = x[idx] * np.hanning(win)[None, :]
rms_db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
spec = np.abs(np.fft.rfft(fr, axis=1))[:, : int(4000 / (sr / win))]
bands = np.array_split(np.arange(spec.shape[1]), 40)
logb = np.log(np.stack([spec[:, b].mean(1) for b in bands], 1) + 1e-6)
logb = logb - logb.mean(1, keepdims=True)
a, b = logb[1:], logb[:-1]
cos = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-9)
flux = np.concatenate([[1.0], 1 - cos])
k = 7
flux_s = np.convolve(flux, np.ones(k) / k, mode="same")
floor = np.percentile(rms_db, 10)
voiced = rms_db > floor + 14
# voicing via zero-crossing rate (vowels: low ZCR)
zcr = (np.abs(np.diff(np.sign(fr), axis=1)) > 0).mean(1)
stable = voiced & (flux_s < 0.035) & (zcr < 0.12)
runs, i = [], 0
while i < n:
    if stable[i]:
        j = i
        while j < n and stable[j]:
            j += 1
        t_a, t_b = i * HOP + WIN / 2, j * HOP + WIN / 2
        if t_b - t_a >= MIN_RUN and T0 <= t_a <= T1:
            runs.append((round(t_a, 3), round(t_b, 3)))
        i = j
    else:
        i += 1
words = json.load(open(words_p))
res = []
for t_a, t_b in runs:
    inside = [w for w in words if w["start"] < t_b and w["end"] > t_a]
    res.append({"start": t_a, "end": t_b, "dur": round(t_b - t_a, 3),
                "words": [f'{w["id"]}:{w["text"].strip()}[{w["start"]:.2f}-{w["end"]:.2f}]' for w in inside]})
json.dump({"noise_floor_db": round(float(floor), 1), "runs": res}, open(out_p, "w"), ensure_ascii=False, indent=1)
print(f"floor {floor:.1f} dB, {len(res)} runs >= {MIN_RUN}s")
for r in res:
    print(f'{r["start"]:8.2f}-{r["end"]:7.2f} ({r["dur"]:.2f}s)  {" ".join(r["words"])}')
