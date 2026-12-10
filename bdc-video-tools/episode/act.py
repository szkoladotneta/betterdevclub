"""Speech energy envelopes of both raw tracks on the common (export) timeline, 5 ms hop -> dk5.npy, dp5.npy.
Input in BDC_EPDIR: k16.f32, p16.f32 (mono float32 16 kHz of the raw tracks, see prep_device.sh / to_f32.sh)."""
import numpy as np
from epcfg import C

SR = 16000; HOP = 80  # 5 ms


def env(name):
    x = np.fromfile(name + '.f32', dtype=np.float32)
    n = len(x) // HOP; e = np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(e)


def timeline():
    dk = env('k16'); dp = env('p16')
    sh = int(round(C.KOFF * SR / HOP))   # K raw = T - KOFF
    dk = np.concatenate([np.full(sh, -120.0), dk])[:len(dp)]
    return dk, dp


if __name__ == '__main__':
    dk, dp = timeline(); np.save('dk5.npy', dk); np.save('dp5.npy', dp)
    print(len(dk) * HOP / SR)
