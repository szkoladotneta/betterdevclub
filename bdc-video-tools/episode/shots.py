"""Shot statistics of the plan (lengths, visible jump cuts) and a shot list for a time range.
Usage: python3 shots.py [from_s to_s]"""
import json, sys, numpy as np
import epcfg  # noqa: F401  (cwd = BDC_EPDIR)

e = json.load(open('edl_video.json'))
P = [p for c in e['chunks'] for p in c]
shots = []
for p in P:
    sh = p.get('shot', p.get('gfx'))
    if shots and shots[-1][0] == sh and 'gfx' not in p: shots[-1][2] += p['nf']; shots[-1][3] += 1
    else: shots.append([sh, p['o'], p['nf'], 1, p.get('T0', -1)])
d = np.array([s[2] for s in shots]) / 24
unhid = sum(s[3] - 1 for s in shots if s[0] not in ('PB',))
print('shots', len(shots), 'dur pct', [round(np.percentile(d, q), 2) for q in [1, 5, 10, 25, 50, 75, 90, 99]], 'min', round(d.min(), 2),
      'visible jump cuts', unhid)
a, b = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0, 0)
for s in shots:
    if a <= s[1] / 24 < b: print(f"{s[1] / 24:7.2f} {s[0]:5s} {s[2] / 24:5.2f}s pieces={s[3]} src={s[4]:.2f}")
