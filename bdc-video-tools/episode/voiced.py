"""Check 2/2 for the full episode: no vowel lost in the removed pauses (voiced run >= 60 ms in a cut region = flag).
Usage: python3 voiced.py  -> voiced_flags.json"""
import json, numpy as np
from epcfg import C

SR = 16000; KOFF = C.KOFF
A = json.load(open('edl_audio.json')); cuts = A['cuts']
mut = [(w, a, b) for w, l in A['mutes'].items() for a, b in l]
x = {'K': np.fromfile('k16.f32', dtype=np.float32), 'P': np.fromfile('p16.f32', dtype=np.float32)}


def voicing(sig):
    """max normalised autocorrelation in 70-350 Hz pitch range for 32 ms frames, 10 ms hop"""
    out = []
    for i in range(0, len(sig) - 512, 160):
        fr = sig[i:i + 512] * np.hanning(512); fr = fr - fr.mean()
        e = np.dot(fr, fr)
        if e < 1e-9: out.append((0, -120)); continue
        ac = np.correlate(fr, fr, 'full')[511:]
        lo, hi = SR // 350, SR // 70
        r = ac[lo:hi].max() / ac[0]
        out.append((r, 10 * np.log10(e / 512 + 1e-12)))
    return np.array(out)


res = []
for q0, q1, g0, g1, bf, af in cuts:
    for who in 'KP':
        off = KOFF if who == 'K' else 0
        if any(w == who and a <= q0 and q1 <= b for w, a, b in mut): continue
        s = int((q0 - off) * SR); e = int((q1 - off) * SR)
        v = voicing(x[who][s:e])
        if len(v) == 0: continue
        thr = getattr(C, 'VOICED_THR', {'K': -62.0, 'P': -55.0})[who]   # #50 values; raise with a noisier track
        sp = (v[:, 0] > 0.55) & (v[:, 1] > thr)
        best = run = 0
        for b in sp:
            run = run + 1 if b else 0; best = max(best, run)
        if best >= 6: res.append((round(q0, 2), round(q1, 2), who, best * 10, round(float(v[:, 1].max()), 1)))
print('removed regions with >=60 ms voiced audio:', len(res))
for r in res: print(r)
json.dump(res, open('voiced_flags.json', 'w'))
