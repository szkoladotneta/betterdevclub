import sys, numpy as np, engine
def dip(win, t, back=0.25, fwd=0.08):
    e = engine.energy(win); i0, i1 = int((t - back) / 0.005), int((t + fwd) / 0.005)
    seg = np.convolve(e[i0:i1], np.ones(3) / 3, 'same'); j = int(np.argmin(seg))
    return round((i0 + j) * 0.005, 3), round(float(seg[j]), 1)
if __name__ == '__main__':
    for spec in sys.argv[1:]:
        w, t = spec.rsplit(':', 1); print(spec, dip(w, float(t)))
