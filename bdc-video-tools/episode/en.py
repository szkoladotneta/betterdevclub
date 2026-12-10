"""Energy of both tracks + speech masks, frame by frame.  Usage: python3 en.py 1480 1482 [step]"""
import sys, numpy as np
import epcfg  # noqa: F401  (cwd = BDC_EPDIR)

dk, dp = np.load('dk5.npy'), np.load('dp5.npy'); mk, mp = np.load('mk.npy'), np.load('mp.npy')
a, b = float(sys.argv[1]), float(sys.argv[2]); step = int(sys.argv[3]) if len(sys.argv) > 3 else 2
for i in range(int(a / 0.005), int(b / 0.005), step):
    print(f"{i * 0.005:9.3f} K{dk[i]:6.1f}{'#' if mk[i] else ' '} P{dp[i]:6.1f}{'#' if mp[i] else ' '}")
