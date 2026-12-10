"""Face tracks for Riverside 'final' exports with DYNAMIC layout (#45): per frame the source is either
  S = split 50/50 (left = Piotrek, right = Kajetan), K = Kajetan full frame, P = Piotrek full frame.
Usage: python3 faces.py w1  -> work/w1_track.npz with
  fps, lay (n,) codes 0=S 1=K 2=P,  KS/PS (split tracks, half-local full-res px), KF/PF (full-frame tracks, full-res px)
Layout is classified from luminance of halves (Kajetan's room is bright, Piotrek's dark) — re-check per episode."""
import sys, os, subprocess, numpy as np, cv2
from scipy.ndimage import median_filter, gaussian_filter1d

name = sys.argv[1]
import bdcenv
SRC = os.environ.get('FSRC') or f"{bdcenv.WDIR}/{name}.mp4"
FPS_T = 8
W2, H2 = 960, 540
cas = [cv2.CascadeClassifier(str(bdcenv.HAAR / 'haarcascade_frontalface_default.xml')),
       cv2.CascadeClassifier(str(bdcenv.HAAR / 'haarcascade_frontalface_alt2.xml'))]


def classify(g):
    """g: gray frame (any size). returns 0=S, 1=K full, 2=P full"""
    return 0  # #45 export: consistently split-screen


def detect(img, minsize=50):
    img = cv2.equalizeHist(img)
    best = None
    for c in cas:
        for (x, y, w, hh) in c.detectMultiScale(img, 1.1, 5, minSize=(minsize, minsize)):
            if best is None or w > best[2]: best = (x + w / 2, y + hh / 2, w)
        if best is not None: break
    return best


if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS_T},scale={W2}:{H2}', '-f', 'rawvideo',
                          '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    lay, KS, PS, KF, PF = [], [], [], [], []
    while True:
        raw = p.stdout.read(W2 * H2)
        if len(raw) < W2 * H2: break
        g = np.frombuffer(raw, np.uint8).reshape(H2, W2)
        c = classify(g); lay.append(c)
        ks = ps = kf = pf = None
        if c == 0:
            if os.environ.get('KSIDE', 'R') == 'R': ks = detect(g[:, 480:]); ps = detect(g[:, :480])   # #50: left = Piotrek, right = Kajetan
            else: ks = detect(g[:, :480]); ps = detect(g[:, 480:])
        else:
            d = detect(g, 70)
            if c == 1: kf = d
            else: pf = d
        KS.append(ks); PS.append(ps); KF.append(kf); PF.append(pf)
    p.wait()
    n = len(lay); lay = np.array(lay)
    print(name, 'frames', n, 'layout S/K/P:', [(lay == i).sum() for i in range(3)])

    def smooth_track(d, valid, default):
        arr = np.full((n, 3), np.nan)
        for i, b in enumerate(d):
            if b is not None: arr[i] = b
        ok = ~np.isnan(arr[:, 0])
        rate = ok[valid].mean() if valid.any() else 0
        idx = np.arange(n)
        if ok.sum() == 0:
            arr[:] = default
        else:
            for k in range(3): arr[:, k] = np.interp(idx, idx[ok], arr[ok, k])
        out = np.zeros_like(arr)
        for k in range(3):
            m = median_filter(arr[:, k], size=int(FPS_T * 1.5) | 1, mode='nearest')
            out[:, k] = gaussian_filter1d(m, FPS_T * 0.5, mode='nearest')
        return out * 2, rate

    res = {}
    for nm, d, v, df in (('KS', KS, lay == 0, (240, 230, 150)), ('PS', PS, lay == 0, (240, 230, 150)),
                         ('KF', KF, lay == 1, (480, 230, 200)), ('PF', PF, lay == 2, (480, 230, 200))):
        res[nm], rate = smooth_track(d, v, df)
        t = res[nm][v] if v.any() else res[nm]
        print(f'  {nm}: det {rate:.2f}  cx {t[:, 0].min():.0f}-{t[:, 0].max():.0f}  cy {t[:, 1].min():.0f}-{t[:, 1].max():.0f}  size {np.median(t[:, 2]):.0f}')
    os.makedirs(bdcenv.WORK, exist_ok=True)
    np.savez(f'{bdcenv.WORK}/{name}_track.npz', fps=FPS_T, lay=lay, **res)
    # layout runs
    runs = []; s = 0
    for i in range(1, n + 1):
        if i == n or lay[i] != lay[s]: runs.append(f"{s / FPS_T:.2f}-{i / FPS_T:.2f}:{'SKP'[lay[s]]}"); s = i
    print('  runs', ' '.join(runs))
