"""Offset of each raw track against the Riverside export audio (audio16k.f32), by cross-correlation at a few points.
Usage: python3 sync.py [t1 t2 ...]   -> lag per track; #50: K = -0.0833 s (2 frames), P = 0. Put the K lag in episode.py KOFF."""
import sys
import numpy as np
from epcfg import C


def load(n): return np.fromfile(n + '.f32', dtype=np.float32)


k, p, m = load('k16'), load('p16'), load('audio16k')
SR = 16000


def fine(a, b, t0, dur=60, maxlag=0.25):
    s = int(t0 * SR); n = int(dur * SR); L = int(maxlag * SR)
    A = a[s:s + n]; B = b[s - L:s + n + L]
    N = 1 << int(np.ceil(np.log2(len(B) + len(A))))
    c = np.fft.irfft(np.fft.rfft(B, N) * np.conj(np.fft.rfft(A, N)), N)[:2 * L + 1]
    i = np.argmax(c); lag = (i - L) / SR
    return lag, c[i] / (np.linalg.norm(A) * np.linalg.norm(B[i:i + n]) + 1e-9)


pts = [float(x) for x in sys.argv[1:]] or [130, 880, 1320, 2050, 2700]
for nm, b in [('K', k), ('P', p)]:
    for t0 in pts:
        lag, r = fine(m, b, t0); print(nm, t0, 'lag %.4f s  r=%.3f' % (lag, r))
