"""Speech masks per track on the common (export) timeline, 5 ms frames -> mk.npy, mp.npy.
K raw time = T - KOFF. Levels (FLOOR / LOUD / QUIET) come from episode.py — measure them with en.py on a quiet stretch."""
import json, numpy as np
from epcfg import C

F = 0.005
KOFF = C.KOFF
FLOOR, LOUD, QUIET = C.FLOOR, C.LOUD, C.QUIET
EXT = 0.12                            # extend loud regions outwards while still audible


def runs(m):
    d = np.diff(np.concatenate([[0], m.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def load_words(who):
    segs = json.load(open(f'asr_{"k16" if who == "K" else "p16"}.json'))
    off = KOFF if who == 'K' else 0.0
    out = []
    for s in segs:
        for (a, b, w, p) in s['w']:
            out.append((a + off, b + off, w.strip(), p))
    return out


def mask(who, d, words):
    n = len(d)
    loud = d > LOUD[who]
    aud = d > QUIET[who]
    m = np.zeros(n, bool)
    ext = int(EXT / F)
    for s, e in runs(loud):
        if e - s < 8:          # < 40 ms: clicks
            continue
        a = s
        while a > 0 and s - a < ext and aud[a - 1]:
            a -= 1
        b = e
        while b < n and b - e < ext and aud[b]:
            b += 1
        m[a:b] = True
    # quiet words recognised by ASR: keep the audible part of the word span
    quiet_words = []
    for (a, b, w, p) in words:
        i0, i1 = max(0, int(a / F) - 4), min(n, int(b / F) + 4)
        if i1 <= i0 or d[i0:i1].max() > LOUD[who]:
            continue          # core of the word is loud -> already covered (+EXT tail)
        quiet_words.append((a, b, w))
        m[i0:i1] |= aud[i0:i1]
    mask.quiet = getattr(mask, 'quiet', {}); mask.quiet[who] = quiet_words
    # close tiny holes inside speech (< 60 ms)
    for s, e in runs(~m):
        if 0 < s and e < n and e - s < 12:
            m[s:e] = True
    return m


def build():
    dk, dp = np.load('dk5.npy'), np.load('dp5.npy')
    wk, wp = load_words('K'), load_words('P')
    mk, mp = mask('K', dk, wk), mask('P', dp, wp)
    np.save('mk.npy', mk); np.save('mp.npy', mp)
    return mk, mp, wk, wp


if __name__ == '__main__':
    mk, mp, wk, wp = build()
    act = mk | mp
    g = [(s, e) for s, e in runs(~act) if (e - s) * F >= 0.30]
    tot = sum((e - s) * F for s, e in g)
    print('K speech %.0fs P speech %.0fs overlap %.0fs' % (mk.sum() * F, mp.sum() * F, (mk & mp).sum() * F))
    print('gaps>=0.3s:', len(g), 'total %.1fs' % tot)
