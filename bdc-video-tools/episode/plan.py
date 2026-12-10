"""Full-episode plan: pause cuts, optional cold open, content mutes, camera plan, graphic inserts, video EDL for the device renderer.
Input (BDC_EPDIR): mk.npy, mp.npy, dk5.npy, dp5.npy (speech.py, act.py) + episode.py.
Output: edl_video.json, edl_audio.json, inserts.json, stats.json.   Usage: python3 plan.py"""
import json, math, os
from collections import Counter
import numpy as np
from speech import runs, F
from epcfg import C

FPS = C.FPS
mk0, mp0 = np.load('mk.npy'), np.load('mp.npy')
mk, mp = mk0.copy(), mp0.copy()
N = len(mk)
ti = lambda t: int(round(t / F))

# ---- content edits -------------------------------------------------------
MUTES = C.MUTES
BLEEPS = C.BLEEPS
for who, lst in MUTES.items():
    m = mk if who == 'K' else mp
    for a, b in lst:
        m[ti(a):ti(b)] = False

# ---- ranges ---------------------------------------------------------------
COLD = C.COLD            # (start, end, speaker) frame aligned, chosen on energy minima
MAIN = C.MAIN
STING_NF = C.STING_NF
OUTRO_NF = C.OUTRO_NF
HM = dict(C.HM)          # head mutes (residue of the previous word): {range start: (mute until, fade)}
TMUTE = C.TMUTE          # range start -> tracks muted in that range
NO_STING = not (C.STING and COLD)
CAM = os.environ.get('CAM', C.CAM)   # 'split': split screen by default, full frame only for key lines
KEY = C.KEY              # (source start, source end, speaker) — lines that get a full frame; boundaries snapped to speech

# ---- pause cuts -------------------------------------------------------------
act = mk | mp
dk_, dp_ = np.load('dk5.npy'), np.load('dp5.npy')
for who, lst in MUTES.items():
    d_ = dk_ if who == 'K' else dp_
    for a, b in lst: d_[ti(a):ti(b)] = -120
cuts = []
for s, e in runs(~act):
    if (e - s) * F < 0.30 or s == 0 or e >= N:
        continue
    bk, bp = mk[s - 1], mp[s - 1]
    ak, ap = mk[e], mp[e]
    before = 'B' if bk and bp else ('K' if bk else 'P')
    after = 'B' if ak and ap else ('K' if ak else 'P')
    same = before == after or 'B' in (before, after)
    T = 0.16 if same else 0.22
    g0, g1 = s * F, e * F
    # cut at local energy minima (both tracks), so breaths/noise are not chopped at their loudest
    lin = 10 ** (dk_[s:e] / 10) + 10 ** (dp_[s:e] / 10)

    def amin(t0, t1):
        i0, i1 = int(round((t0 - g0) / F)), int(round((t1 - g0) / F))
        i0, i1 = max(0, i0), min(len(lin), max(i1, i0 + 1))
        w = np.convolve(lin, np.ones(4) / 4, 'same')[i0:i1]
        return g0 + (i0 + int(np.argmin(w))) * F
    c0 = amin(g0 + 0.05, min(g0 + 0.14, g1 - 0.10))
    c1 = amin(max(g1 - 0.12, c0 + 0.02), g1 - 0.04)
    keep = (c0 - g0) + (g1 - c1)
    if keep < T:                       # never shorter than the target pause
        d = T - keep
        c0 += d * 0.6; c1 -= d * 0.4
    q0, q1 = math.ceil(c0 * FPS - 1e-6) / FPS, math.floor(c1 * FPS + 1e-6) / FPS
    if q1 - q0 >= 2 / FPS - 1e-9:
        cuts.append((q0, q1, g0, g1, before, after))


def keep_intervals(a, b):
    out, cur = [], a
    for q0, q1, *_ in cuts:
        if q1 <= a or q0 >= b:
            continue
        if q0 > cur:
            out.append((cur, q0))
        cur = max(cur, q1)
    if cur < b:
        out.append((cur, b))
    return [(x, y) for x, y in out if (y - x) * FPS >= 0.999]


# output segments: dicts with T0, nf, part
segs = []
for i, (a, b, who) in enumerate(COLD):
    for x, y in keep_intervals(a, b):
        sg = dict(T0=round(x * FPS) / FPS, nf=int(round((y - x) * FPS)), part=f'Q{i + 1}', who=who)
        if x == a and a in HM: sg['hm'] = HM[a]
        if a in TMUTE: sg['tmute'] = TMUTE[a]
        segs.append(sg)
if not NO_STING:
    segs.append(dict(gfx='sting', nf=STING_NF, part='STING'))
for j, (x, y) in enumerate(keep_intervals(*MAIN)):
    sg = dict(T0=round(x * FPS) / FPS, nf=int(round((y - x) * FPS)), part='MAIN')
    if j == 0 and MAIN[0] in HM: sg['hm'] = HM[MAIN[0]]
    segs.append(sg)
segs.append(dict(gfx='outro', nf=OUTRO_NF, part='OUTRO'))

o = 0
for s in segs:
    s['o'] = o
    o += s['nf']
TOTAL = o

# ---- camera plan ------------------------------------------------------------
# per output frame: source time and speaker state
src = np.full(TOTAL, -1.0)
segid = np.full(TOTAL, -1)
for k, s in enumerate(segs):
    if 'T0' in s:
        src[s['o']:s['o'] + s['nf']] = s['T0'] + np.arange(s['nf']) / FPS
        segid[s['o']:s['o'] + s['nf']] = k


def state_at(t):
    i = ti(t + 0.5 / FPS)
    a, b = max(0, i - 4), min(N, i + 5)
    k, p = mk[a:b].mean() > 0.4, mp[a:b].mean() > 0.4
    return 'B' if k and p else ('K' if k else ('P' if p else 'N'))


st = np.array([state_at(t) if t >= 0 else 'G' for t in src])
shot = np.array(['' for _ in range(TOTAL)], dtype=object)


def turns_in(f0, f1):
    """dominant-speaker turns inside [f0,f1): list of (start, end, who). N frames join the running turn."""
    out = []
    cur, cs = None, f0
    for f in range(f0, f1):
        s = st[f]
        if s in ('K', 'P'):
            if cur is None:
                cur, cs = s, f0 if not out else f
            elif s != cur:
                # look ahead: does the new speaker hold for >= 0.8 s of speech within the next 2.5 s?
                win = st[f:min(f1, f + 60)]
                if (win == s).sum() >= 19 and (win == cur).sum() < (win == s).sum():
                    out.append([cs, f, cur])
                    cur, cs = s, f
    if cur is None:
        cur = 'B'
    out.append([cs, f1, cur])
    if out:
        out[0][0] = f0
    return out


main_frames = [(s['o'], s['o'] + s['nf']) for s in segs if s['part'] == 'MAIN']
m0, m1 = main_frames[0][0], main_frames[-1][1]
seg_bounds = sorted(set(s['o'] for s in segs if s['part'] == 'MAIN' and s['o'] > m0))
seg_set = set(seg_bounds)
tr = turns_in(m0, m1)
turn_bounds = [t[0] for t in tr[1:]]


def base_of(f0, f1):
    """K / P / S for an interval by speech share"""
    w = st[f0:f1]
    nk, np_, nb = (w == 'K').sum(), (w == 'P').sum(), (w == 'B').sum()
    if nb > 0.25 * (f1 - f0) or (nk > 0.3 * (f1 - f0) and np_ > 0.3 * (f1 - f0)):
        return 'S'
    if nk == 0 and np_ == 0:
        return None
    return 'K' if nk >= np_ else 'P'


def micro_pauses(f0, f1, minlen=3):
    out, run = [], 0
    for f in range(f0, f1):
        if st[f] == 'N':
            run += 1
        else:
            if run >= minlen:
                out.append(f - run // 2)
            run = 0
    return out


turn_bounds = [t for t in turn_bounds if not any(abs(t - j) <= 12 for j in seg_bounds)]
events = sorted(set(seg_bounds) | set(turn_bounds) | {m0})
events = [e for e in events if m0 <= e < m1] + [m1]
# extra events inside long stretches (>12 s without any event): micro pauses
ext = []
for a, b in zip(events[:-1], events[1:]):
    x = a
    while b - x > 12 * FPS:
        mps = micro_pauses(x + 5 * FPS, b - 4 * FPS)
        if not mps: break
        m = min(mps, key=lambda q: abs(q - (x + 8 * FPS)))
        ext.append(m); x = m
events = sorted(set(events) | set(ext))

VAR = {'K': ['KW', 'KZ'], 'P': ['PW', 'PZ'], 'S': ['S', 'SZ']}
vi = {'K': 0, 'P': 1, 'S': 0}
cur, cur_start, last_split = None, m0, m0
MINS = int(1.0 * FPS)
bases = [base_of(a, b) for a, b in zip(events[:-1], events[1:])]
for i in range(len(bases) - 2, -1, -1):
    if bases[i] is None: bases[i] = bases[i + 1]
for i in range(1, len(bases)):
    if bases[i] is None: bases[i] = bases[i - 1]
for (a, b), want in zip(zip(events[:-1], events[1:]), bases):
    want = want or 'S'
    if want == 'S' and (b - a) < 1.2 * FPS and cur and cur[0] in 'KP':
        want = cur[0] if cur[0] != 'S' else want
    jump = a in seg_set
    cb = cur[0] if cur else None
    since = a - cur_start
    new = cur
    if cur is None:
        new = VAR[want][vi[want]]
    elif want != cb:
        if since >= MINS or jump:
            if since >= int(0.7 * FPS):
                vi[want] ^= 1 if want != 'S' else 0
                new = VAR[want][vi[want]]
    elif jump or (a in ext):
        if since >= int(0.9 * FPS):
            # same speaker over a jump cut: change framing; every ~35 s offer the listener (split)
            if want in 'KP' and a - last_split > 35 * FPS and (b - a) >= 2 * FPS:
                new = 'S'
            else:
                vi[want] ^= 1
                new = VAR[want][vi[want]]
    if new != cur:
        cur, cur_start = new, a
        if new in ('S', 'SZ'): last_split = a
    shot[a:b] = cur
    if cur in ('S', 'SZ') and want in 'KP' and (b - a) > 3 * FPS and a - cur_start >= 0:
        # a split chosen for variety should not run long: hand back to the speaker after ~3 s
        cut = a + 3 * FPS
        mps = [m for m in micro_pauses(a + 2 * FPS, min(b, a + 5 * FPS))]
        if mps: cut = mps[0]
        vi[want] ^= 1
        nv = VAR[want][vi[want]]
        shot[cut:b] = nv
        cur, cur_start = nv, cut

# reaction inserts: short listener interjection/laugh during a solo shot -> split for its duration
lis = {'KW': 'P', 'KZ': 'P', 'PW': 'K', 'PZ': 'K'}
f = m0
while f < m1:
    sh = shot[f]
    if sh in lis:
        other = lis[sh]
        if st[f] in (other, 'B') and st[f - 1] not in (other, 'B'):
            g = f
            while g < m1 and st[g] in (other, 'B'):
                g += 1
            if 8 <= g - f < 40:
                a, b = f - 4, min(m1, max(g + 14, f + 36))
                # only if it does not straddle a jump cut and the surrounding shot stays >= 1 s
                jb = [x for x in seg_set if a - 14 <= x <= a]
                if jb: a = max(jb)
                if not any(a < x < b for x in seg_set):
                    shot[a:b] = 'S'
            f = g
            continue
    f += 1

if CAM == 'split':
    # base: split screen; every jump cut (and long stretches via micro pauses) toggles wide/tight split
    ev = sorted(set(seg_bounds) | set(x for x in ext))
    pts = [m0] + [e for e in ev if m0 < e < m1] + [m1]
    extra = []
    for a_, b_ in zip(pts[:-1], pts[1:]):        # no split shot longer than ~14 s: toggle at the quietest frame
        x_ = a_
        while b_ - x_ > 14 * FPS:
            lo, hi = x_ + 8 * FPS, min(b_ - 4 * FPS, x_ + 12 * FPS)
            en = [max(dk_[ti(src[f])], dp_[ti(src[f])]) if src[f] >= 0 else 0 for f in range(lo, hi)]
            x_ = lo + int(np.argmin(en)); extra.append(x_)
    pts = sorted(set(pts) | set(extra))
    tog = 0
    for a_, b_ in zip(pts[:-1], pts[1:]):
        shot[a_:b_] = ('S', 'SZ')[tog]; tog ^= 1
    # key lines: full frame of the speaker (wide/zoom toggled at jump cuts inside)
    kv = {'K': 0, 'P': 1}

    def snap(ka, kb, who):
        m_ = mk if who == 'K' else mp
        i0, i1 = ti(ka - 1.0), ti(ka + 0.5)
        on = [i for i in range(max(1, i0), i1) if m_[i] and not m_[i - 1]]
        if on: ka = on[-1] * F - 0.08
        j0, j1 = ti(kb - 0.5), ti(kb + 1.5)
        off = [i for i in range(j0, min(N - 1, j1)) if m_[i] and not m_[i + 1]]
        if off: kb = off[0] * F + 0.25
        return ka, kb
    for (ka, kb, who) in KEY:
        ka, kb = snap(ka, kb, who)
        fr = np.where((src >= ka) & (src < kb))[0]
        if len(fr) < 36: continue
        fa_, fb_ = int(fr[0]), int(fr[-1]) + 1
        if fb_ - fa_ > int(11.5 * FPS):          # long line: full frame for its first ~9 s, then back to the split
            cap = fa_ + 9 * FPS
            near = [x for x in list(seg_bounds) + micro_pauses(cap - 2 * FPS, cap + 2 * FPS) if cap - 2 * FPS <= x <= cap + 2 * FPS]
            fb_ = min(near, key=lambda x: abs(x - cap)) if near else cap
        cutp = [fa_] + [x for x in seg_bounds if fa_ < x < fb_] + [fb_]
        for a_, b_ in zip(cutp[:-1], cutp[1:]):
            if b_ - a_ < int(1.2 * FPS) and a_ != fa_:
                shot[a_:b_] = 'SZ' if shot[a_ - 1] != 'SZ' else 'S'    # too short for a framing change: show both (reaction)
                continue
            kv[who] ^= 1
            shot[a_:b_] = VAR[who][kv[who]]
# cold open shots
cvi = {'K': 1, 'P': 0}
for s in segs:
    if not s['part'].startswith('Q'):
        continue
    w = s['who']
    cvi[w] ^= 1
    shot[s['o']:s['o'] + s['nf']] = (['KW', 'KZ'] if w == 'K' else ['PW', 'PZ'])[cvi[w]]

# b-roll: reel picture-in-picture while someone talks about the reels
REEL = C.REEL
broll_frames = []
for (a, b, r0) in C.BROLL:
    fr = np.where((src >= a) & (src < b))[0]
    if len(fr):
        shot[fr] = 'PB'
        broll_frames.append((int(fr[0]), int(fr[-1]) + 1, r0))


# final tidy: no shot shorter than 0.75 s
def shots_list():
    out, f = [], m0
    while f < m1:
        g = f
        while g < m1 and shot[g] == shot[f]: g += 1
        out.append([f, g]); f = g
    return out


for _ in range(3):
    L = shots_list()
    for i, (f, g) in enumerate(L):
        if g - f >= 18 or shot[f] == 'PB': continue
        prev = shot[L[i - 1][0]] if i > 0 else None
        nxt = shot[L[i + 1][0]] if i + 1 < len(L) else None
        if f in seg_set and nxt is not None and nxt != prev:
            shot[f:g] = nxt          # next shot starts at the jump instead
        elif prev is not None:
            shot[f:g] = prev

# ---- graphic inserts (real materials), applied after tidy -------------------
INSERTS = C.INSERTS if os.environ.get('INSERTS', '1') == '1' else []
ins_meta = []
gid = np.full(TOTAL, -1)
for j, (iid, a, b, spk, ev) in enumerate(INSERTS):
    fr = np.where((src >= a) & (src < b))[0]
    if not len(fr): continue
    fa, fb = int(fr[0]), int(fr[-1]) + 1
    shot[fa:fb] = 'G' + spk
    gid[fa:fb] = j

    def o_of(t):
        k_ = np.where(src >= t)[0]
        return (int(k_[0]) - fa) / FPS if len(k_) else 0.0
    ins_meta.append(dict(id=iid, fa=fa, fb=fb, nf=fb - fa, spk=spk, events={k: round(o_of(v), 3) for k, v in ev.items()}))
# absorb flashes (< 0.75 s) left next to inserts
for _ in range(2):
    L = shots_list()
    for i, (f_, g_) in enumerate(L):
        if g_ - f_ >= 18 or str(shot[f_]).startswith('G') or shot[f_] == 'PB': continue
        prev = shot[L[i - 1][0]] if i > 0 else None
        nxt = shot[L[i + 1][0]] if i + 1 < len(L) else None
        if prev is not None and str(prev).startswith('G'): shot[f_:g_] = prev; gid[f_:g_] = gid[f_ - 1]
        elif nxt is not None and str(nxt).startswith('G'): shot[f_:g_] = nxt; gid[f_:g_] = gid[g_]
ids = [x[0] for x in INSERTS]
for m in ins_meta:   # inserts may have grown by absorbed flashes: render the graphics from THIS file (inserts.json)
    fr = np.where(gid == ids.index(m['id']))[0]
    na, nb = int(fr[0]), int(fr[-1]) + 1
    shift = (m['fa'] - na) / FPS
    m['events'] = {k: round(v + shift, 3) for k, v in m['events'].items()}
    m['fa'], m['fb'], m['nf'] = na, nb, nb - na
json.dump(ins_meta, open('inserts.json', 'w'), indent=1)

# ---- video pieces ---------------------------------------------------------
pieces = []
f = 0
while f < TOTAL:
    k = segid[f]
    if k < 0:
        s = [x for x in segs if x['o'] <= f < x['o'] + x['nf']][0]
        pieces.append(dict(gfx=s['gfx'], nf=s['nf'], o=f)); f += s['nf']; continue
    g = f
    while g < TOTAL and segid[g] == k and shot[g] == shot[f]:
        g += 1
    p = dict(T0=round(src[f] * FPS) / FPS, nf=g - f, shot=str(shot[f]), o=f)
    if shot[f] == 'PB':
        for (a, b, r0) in broll_frames:
            if a <= f < b:
                p['reel'] = REEL; p['rt'] = round(r0 + (f - a) / FPS, 4)
        if 'rt' not in p:   # a short shot absorbed into the b-roll just before its window
            a, b, r0 = min(broll_frames, key=lambda w: abs(w[0] - f))
            p['reel'] = REEL; p['rt'] = round(max(0.0, r0 + (f - a) / FPS), 4)
    if str(shot[f]).startswith('G'):
        m = [x for x in ins_meta if x['fa'] <= f < x['fb']][0]
        p['gfile'] = f"ins_{m['id']}.mp4"; p['gt'] = round((f - m['fa']) / FPS, 4)
    pieces.append(p)
    f = g

# chunks: <= 2400 frames, contiguous-ish source (span <= out + 30 s), split on a 90 s source grid
# (a local change re-renders only its own chunks)
chunks, cur = [], []
for p in pieces:
    if 'gfx' in p:
        if cur: chunks.append(cur); cur = []
        chunks.append([p]); continue
    if cur:
        nf = sum(x['nf'] for x in cur)
        span = p['T0'] + p['nf'] / FPS - cur[0]['T0']
        grid = int(p['T0'] // 90) != int(cur[0]['T0'] // 90)
        if grid or nf + p['nf'] > 2400 or span > nf / FPS + 30 or p['T0'] < cur[-1]['T0']:
            chunks.append(cur); cur = []
    cur.append(p)
if cur: chunks.append(cur)

json.dump(dict(fps=FPS, total=TOTAL, chunks=chunks), open('edl_video.json', 'w'))
json.dump(dict(segs=segs, cuts=cuts, mutes=MUTES, bleeps=BLEEPS, total=TOTAL), open('edl_audio.json', 'w'))

# ---- report --------------------------------------------------------------
removed = sum((q1 - q0) for q0, q1, *_ in cuts if MAIN[0] <= q0 and q1 <= MAIN[1])
main_out = sum(s['nf'] for s in segs if s['part'] == 'MAIN') / FPS
cold_out = sum(s['nf'] for s in segs if s['part'].startswith('Q')) / FPS
c = Counter(p['shot'] for p in pieces if 'shot' in p)
nshots = sum(1 for i in range(1, TOTAL) if shot[i] != shot[i - 1])
print(f"pause cuts: {len(cuts)}  removed in main: {removed:.1f}s  main: {MAIN[1] - MAIN[0]:.1f}s -> {main_out:.1f}s")
print(f"cold open: {cold_out:.1f}s  total out: {TOTAL / FPS:.1f}s = {TOTAL / FPS / 60:.2f} min")
print('pieces', len(pieces), 'chunks', len(chunks), 'shot changes', nshots, dict(c))
stats = dict(cuts_main=sum(1 for q0, q1, *_ in cuts if MAIN[0] <= q0 and q1 <= MAIN[1]),
             removed_main=removed, main_out=main_out, rec=N * F, shot_changes=int(nshots), total=TOTAL / FPS)
json.dump(stats, open('stats.json', 'w'))
print(stats)
