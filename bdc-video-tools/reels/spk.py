"""Who speaks — from the separate Riverside tracks (no voice classifier needed; #50 onwards).
Needs in BDC_EPDIR: windows.json {"wA1": 1.0, ...} (window start on the export axis, s) and k16.f32 / p16.f32
(mono float32 16 kHz of the raw tracks: ffmpeg -i RAW -vn -ac 1 -ar 16000 -f f32le k16.f32).
Usage: python3 spk.py wB1  -> the window's words in lines with K/P labels; '?' = both tracks within 6 dB (check by ear).
env: BDC_KOFF (s, Kajetan raw = T - KOFF; #50: 2/24), BDC_KGAIN_DB (#50: 4.9)."""
import sys, json, os, numpy as np
import bdcenv

WIN = json.load(open(bdcenv.EPDIR / 'windows.json'))
KOFF = float(os.environ.get('BDC_KOFF', 2 / 24))
KGAIN = float(os.environ.get('BDC_KGAIN_DB', 4.9))
SR = 16000
_x = {}


def track(who):
    if who not in _x: _x[who] = np.fromfile(bdcenv.EPDIR / ('k16.f32' if who == 'K' else 'p16.f32'), dtype=np.float32)
    return _x[who]


def db(who, a, b):
    """mean power dB of a track in export-time interval [a, b]"""
    off = KOFF if who == 'K' else 0.0
    x = track(who)[max(0, int((a - off) * SR)):max(1, int((b - off) * SR))]
    g = 10 ** (KGAIN / 20) if who == 'K' else 1.0
    return 10 * np.log10(np.mean((x * g) ** 2) + 1e-12)


def who_at(win, s, e):
    T = WIN[win]
    k, p = db('K', T + s, T + e), db('P', T + s, T + e)
    return ('K' if k > p else 'P'), k, p


if __name__ == '__main__':
    win = sys.argv[1]
    words = json.load(open(bdcenv.SRC / f'{win}_words.json'))
    line, cur, t0 = [], None, 0
    for w, s, e, pr in words:
        sp, k, p = who_at(win, s, e)
        if cur is not None and (sp != cur or len(line) > 14):
            print(f'{t0:7.2f} {cur} {" ".join(line)}'); line = []
        if not line: t0 = s
        cur = sp; line.append(w if abs(k - p) > 6 else w + '?')
    if line: print(f'{t0:7.2f} {cur} {" ".join(line)}')
