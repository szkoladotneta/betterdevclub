"""Render a podcast reel: python3 render.py clip1 [out.mp4]
env PREVIEW="t0,t1" -> video-only range;  STILLS="t1,t2,..." -> tile sheet of composed frames.
clip.STYLE: 'split' (bdc-split, #45-#45) | 'diary' (diary-of-a-ceo) | 'wb' (bytebytego-whiteboard) | 'retro' (retro-8bit-v2)"""
import sys, os, importlib, subprocess, time
import numpy as np, cv2
from PIL import Image, ImageDraw
import engine, gfx, styles as ST
import promo
import ide as IDE
from gfx import (W, H, VIOLET, YELLOW, WHITE, INK, RED, render_caption, render_title_block, render_pill, render_emoji,
                 alpha_paste, to_np, shadowed, eo, eob, eio, clamp, inter)
import scenes

CLIP = sys.argv[1]
clip = importlib.import_module(CLIP)
import bdcenv
WORK = bdcenv.clip_work(CLIP)
OUT = sys.argv[2] if len(sys.argv) > 2 else f'{WORK}/{clip.NAME}.mp4'
PREVIEW = os.environ.get('PREVIEW')
FPS = engine.FPS
STYLE = getattr(clip, 'STYLE', 'split')
EP = getattr(clip, 'EP', os.environ.get('BDC_EP', '00'))
SIDES = getattr(clip, 'SIDES', {'K': 'R', 'P': 'L'})   # check the contact sheet every episode (#45: K left; #48-#50: K right)
GRADED = os.environ.get('GRADED', engine.UP)

PIECES, CAPW, DUR = engine.build(clip.SEGS)
CH_ARGS = {'split': (3, 14), 'diary': (5, 30), 'wb': (4, 24), 'retro': (4, 24), 'ide': (4, 24)}[STYLE]
CHUNKS = engine.chunk(CAPW, DUR, *CH_ARGS)
TOP = clip.TOP
BOT = 'P' if TOP == 'K' else 'K'


class T:
    dur = DUR
    words = CAPW

    @staticmethod
    def w(text, occ=1, after=0.0, end=False):
        k = 0
        for x in CAPW:
            if x['os'] < after - 1e-6: continue
            if engine.norm(x['text']) == engine.norm(text):
                k += 1
                if k == occ: return x['oe'] if end else x['os']
        raise KeyError(text)

    @staticmethod
    def seg(i):
        ps = [p for p in PIECES if p['seg'] == i]
        return ps[0]['o'], ps[-1]['o'] + ps[-1]['d']


V = clip.visuals(T)
LAYOUT = sorted(V.get('layout', []), key=lambda x: x[0])
PUNCH = sorted(V.get('punch', []), key=lambda x: x[0])
TITLES = V.get('titles', [])
EMOJIS = V.get('emojis', [])
CHIPS = V.get('chips', [])
FX = V.get('fx', [])
CTA = V.get('cta')
COLD = V.get('cold', [])          # diary serif titles
RPG = V.get('rpg', [])            # retro dialog cards
SEAM = sorted(V.get('seam', []), key=lambda x: x[0])   # retro seam labels
KEYWORDS = clip.KEYWORDS
COVER = getattr(clip, 'COVER', None)
MID_T = V.get('mid', getattr(clip, 'MID_T', None))
MID_Y = getattr(clip, 'MID_Y', 796)

# ------------------------------------------------------------------ face tracks + dynamic source layout (#45)
# npz: lay (0=S split, 1=K full, 2=P full), KS/PS split tracks (half-local), KF/PF full-frame tracks
TR = {}
for p in PIECES:
    if p['win'] not in TR:
        d = np.load(f'{bdcenv.WORK}/{p["win"]}_track.npz')
        TR[p['win']] = dict(fps=int(d['fps']), lay=d['lay'], KS=d['KS'], PS=d['PS'], KF=d['KF'], PF=d['PF'])


def track_at(win, key, t):
    d = TR[win]; arr = d[key]; x = t * d['fps']
    i = int(np.clip(np.floor(x), 0, len(arr) - 2)); f = np.clip(x - i, 0, 1)
    return arr[i] * (1 - f) + arr[i + 1] * f


def src_mode(frame):
    """classify the actual (ungraded) source frame: 0=S, 1=K full, 2=P full"""
    return 0  # #45 export: consistently split-screen


def visible(frame, who):
    m = src_mode(frame)
    return m == 0 or m == (1 if who == 'K' else 2)


def pick(frame, pref):
    """preferred person if visible in this source frame, otherwise the one that is (Riverside cutaway)"""
    if visible(frame, pref): return pref
    return 'K' if pref == 'P' else 'P'


# per-person grading (#45 values, accepted by Kajetan): applied to the crop, not to frame sides
from scipy.interpolate import PchipInterpolator
def _curve(pts):
    xs, ys = zip(*pts); f = PchipInterpolator(xs, ys)
    return np.clip(f(np.arange(256) / 255.0) * 255, 0, 255).astype(np.uint8)
GRADE = {'P': _curve([(0, 0), (0.15, 0.17), (0.35, 0.41), (0.6, 0.66), (1, 1)]),
         'K': _curve([(0, 0), (0.25, 0.235), (0.5, 0.465), (0.8, 0.76), (1, 0.96)])}


def grade(img, who):
    out = cv2.LUT(img, GRADE[who])
    if who == 'P':
        g = cv2.cvtColor(cv2.cvtColor(out, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        out = cv2.addWeighted(out, 1.06, g, -0.06, 0)
        out = cv2.convertScaleAbs(out, alpha=1.03, beta=-128 * 0.03)
    return out


# ------------------------------------------------------------------ timeline helpers
def piece_at(to):
    for i, p in enumerate(PIECES):
        if to < p['o'] + p['d']: return i
    return len(PIECES) - 1


DEFAULT_MODE = {'split': 'split', 'diary': 'full', 'wb': 'wb', 'retro': 'retro', 'ide': 'ide'}[STYLE]


def layout_at(to):
    cur = (0.0, DEFAULT_MODE, {}); nxt = DUR
    for k, ev in enumerate(LAYOUT):
        if ev[0] <= to + 1e-6:
            cur = ev; nxt = LAYOUT[k + 1][0] if k + 1 < len(LAYOUT) else DUR
    return cur[0], nxt, cur[1], cur[2]


ZCYCLE = [1.0, 1.10, 1.03, 1.15, 1.0, 1.08] if STYLE == 'split' else [1.0, 1.05, 1.0, 1.07, 1.02, 1.04]
TITLE_Y = getattr(clip, 'TITLE_Y', 190)


def zoom_at(to, pi):
    p = PIECES[pi]
    z = ZCYCLE[pi % len(ZCYCLE)]
    if STYLE == 'diary': z = 1.0
    for t, pz, *mode in PUNCH:
        if p['o'] - 1e-6 <= t <= to:
            m = mode[0] if mode else 'cut'
            if m == 'cut': z = pz
            else: z = z + (pz - z) * eo((to - t) / 0.4)
    push = 0.025 if STYLE != 'diary' else 0.0
    return z * (1 + push * (to - p['o']) / max(p['d'], 0.1))


def speaking(to):
    return PIECES[piece_at(to)]['spk']


# ------------------------------------------------------------------ camera
PANEL_S = {'K': 1.18, 'P': 1.125}
FULL_S = 1.80
TARGET = {'top': (0.48, 0.64), 'bottom': (0.46, 0.40), 'full': (0.48, 0.47), 'diary': (0.48, 0.42),
          'wb': (0.48, 0.40), 'retro': (0.48, 0.38)}


def cam(frame, who, win, ts, ow, oh, s, target, interp=cv2.INTER_LINEAR):
    m = src_mode(frame)
    if m == 0:
        src = frame[:, :960] if SIDES[who] == 'L' else frame[:, 960:]
        fx, fy, fs = track_at(win, who + 'S', ts)
    else:
        vis = 'K' if m == 1 else 'P'
        who = vis
        src = frame
        fx, fy, fs = track_at(win, who + 'F', ts)
    sw = src.shape[1]
    s = max(s, ow / sw, oh / 1080)
    cw, ch = ow / s, oh / s
    x0 = np.clip(fx - target[0] * cw, 0, sw - cw)
    y0 = np.clip(fy - target[1] * ch, 0, 1080 - ch)
    M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], np.float32)
    out = cv2.warpAffine(src, M, (ow, oh), flags=interp, borderMode=cv2.BORDER_REPLICATE)
    return grade(out, who)


# ------------------------------------------------------------------ overlay caches
_cap, _tit, _emo, _misc = {}, {}, {}, {}
NAMES = {'K': 'KAJETAN', 'P': 'PIOTREK'}
FULLNAMES = {'K': 'KAJETAN DUSZYŃSKI', 'P': 'PIOTREK STAPP'}
FIRST = {}
for p in PIECES:
    if p['spk'] not in FIRST: FIRST[p['spk']] = p['o']


def active_chunk(to):
    for ci, c in enumerate(CHUNKS):
        if c['s'] <= to < c['e']:
            act = 0
            for i, st in enumerate(c['starts']):
                if to >= st - 0.03: act = i
            return ci, act
    return None, None


def caption_patch(ci, act):
    k = (STYLE, ci, act)
    if k not in _cap:
        c = CHUNKS[ci]
        if STYLE == 'split':
            hl = VIOLET if c['spk'] == 'K' else (217, 70, 239)
            _cap[k] = to_np(render_caption(c['words'], act, KEYWORDS, hl=hl))
        elif STYLE == 'diary':
            words = [w.capitalize() if False else w for w in c['words']]
            lab = NAMES[c['spk']] if FIRST[c['spk']] <= c['s'] < FIRST[c['spk']] + 3.0 else None
            _cap[k] = ST.diary_caption(CHUNKS_RAW[ci], act, spk_label=lab)
        elif STYLE == 'wb':
            _cap[k] = ST.wb_caption(c['words'], act, c['spk'])
        elif STYLE == 'retro':
            _cap[k] = ST.retro_karaoke(c['words'], act, c['spk'])
        elif STYLE == 'ide':
            _cap[k] = IDE.ide_caption(c['words'], act, c['spk'])
    return _cap[k]


# diary keeps natural case (calm captions); others uppercase
CHUNKS_RAW = []
_wi = 0
for c in CHUNKS:
    n = len(c['words']); CHUNKS_RAW.append([w['text'] for w in CAPW[_wi:_wi + n]]); _wi += n


def title_patch(ti, nvis):
    k = (ti, nvis)
    if k not in _tit:
        tt = TITLES[ti]; vis = tt['lines'][:nvis]
        _tit[k] = to_np(render_title_block([l for l, _, _ in vis], tt.get('size', 84), [s for _, s, _ in vis]))
    return _tit[k]


def emoji_patch(e, size):
    k = (e, size)
    if k not in _emo: _emo[k] = to_np(shadowed(render_emoji(e, size), 8, (0, 6), 0.4, 20))
    return _emo[k]


def chip_patch(text, size, bg, fg, dot):
    k = ('chip', text, size, bg, fg, dot)
    if k not in _misc: _misc[k] = to_np(render_pill(text, size, bg, fg, dot))
    return _misc[k]


def scale_patch(p, s):
    if abs(s - 1) < 0.01: return p
    h, w = p.shape[:2]
    return cv2.resize(p, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR)


def cta_patch(state):
    k = ('cta', state)
    if k not in _misc:
        img = Image.new('RGBA', (700, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        if state == 0:
            w, h = scenes.chip(d, (10, 10), "+  Obserwuj", inter(56, 'ExtraBold'), VIOLET, WHITE, 44, 24, 26)
        else:
            w, h = scenes.chip(d, (10, 10), "✓ Obserwujesz", inter(56, 'ExtraBold'), (38, 34, 60), WHITE, 44, 24, 26)
        img = img.crop((0, 0, w + 20, h + 20))
        _misc[k] = to_np(shadowed(img, 12, (0, 8), 0.5, 26))
    return _misc[k]


def cursor_patch():
    if 'cur' not in _misc:
        img = Image.new('RGBA', (80, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        x, y = 8, 6
        d.polygon([(x, y), (x, y + 70), (x + 19, y + 53), (x + 33, y + 82), (x + 46, y + 76), (x + 32, y + 48),
                   (x + 56, y + 48)], fill=WHITE, outline=INK)
        _misc['cur'] = to_np(img)
    return _misc['cur']


def dim(img, k):
    if k >= 0.999: return img
    return (img.astype(np.float32) * k).astype(np.uint8)


def pop_k(to, a, b, din=0.25, dout=0.12):
    k = eob(min(1, (to - a) / din))
    if to > b - dout: k *= max(0.0, (b - to) / dout)
    return max(0.05, k)


# ------------------------------------------------------------------ shared overlays
def draw_emojis(out, to):
    for ea, eb, e, x, y, sz in EMOJIS:
        if ea <= to < eb:
            pp = scale_patch(emoji_patch(e, sz), pop_k(to, ea, eb))
            alpha_paste(out, pp, x, y + 8 * np.sin((to - ea) * 5))


def draw_chips(out, to, mode):
    for c in CHIPS:
        if c['t0'] <= to < c['t1']:
            if mode in ('bfull', 'card') and not c.get('force'): continue
            pp = chip_patch(c['text'], c.get('size', 44), c.get('bg', INK), c.get('fg', WHITE), c.get('dot'))
            alpha_paste(out, scale_patch(pp, pop_k(to, c['t0'], c['t1'], 0.22, 0.1)), c.get('x', 540), c.get('y', 230))


def draw_titles(out, to, mode):
    for ti, tt in enumerate(TITLES):
        a, b = tt['t0'], tt['t1']
        if a <= to < b and (mode not in ('bfull', 'card') or tt.get('force')):
            nvis = sum(1 for _, _, ta in tt['lines'] if ta <= to + 1e-6) or 1
            pp = title_patch(ti, nvis)
            last_t = max(ta for _, _, ta in tt['lines'][:nvis])
            if tt.get('slam') and to - a < 0.25:
                s = 1.25 - 0.25 * eo((to - a) / 0.2)
            else:
                s = eob(min(1, (to - a) / 0.22)) if to - a < 0.22 else 1.0
            if nvis > 1 and to - last_t < 0.2: s *= 1 + 0.05 * np.sin(np.pi * (to - last_t) / 0.2)
            if b - to < 0.1: s *= max(0.05, (b - to) / 0.1)
            h0 = pp.shape[0]
            pp = scale_patch(pp, max(0.05, s))
            alpha_paste(out, pp, W / 2, tt.get('y', TITLE_Y) + h0 / 2)


def draw_cold(out, to):
    """diary serif titles: fade + rise"""
    for ci, c in enumerate(COLD):
        a, b = c['t0'], c['t1']
        if a <= to < b:
            k = ('cold', ci)
            if k not in _misc: _misc[k] = ST.diary_title(c['lines'], c.get('size', 70))
            op = clamp((to - a) / 0.35) * clamp((b - to) / 0.5)
            alpha_paste(out, _misc[k], W / 2, c.get('y', 330) + (1 - op) * 16, op)


def draw_fx(out, to):
    for t, kind, *a in FX:
        if kind == 'flash' and t <= to < t + 0.18:
            k = (1 - (to - t) / 0.18) * (a[0] if a else 0.7)
            out = (out.astype(np.float32) * (1 - k) + 255 * k).astype(np.uint8)
        if kind == 'dip' and t <= to < t + 0.3:           # soft dip to black (diary)
            k = np.sin(np.pi * (to - t) / 0.3) * (a[0] if a else 0.6)
            out = (out.astype(np.float32) * (1 - k)).astype(np.uint8)
        if kind == 'shake' and t <= to < t + 0.35:
            amp = (a[0] if a else 18) * (1 - (to - t) / 0.35)
            rng = np.random.default_rng(int(to * 1000))
            dx, dy = rng.uniform(-amp, amp, 2)
            M = np.array([[1.02, 0, -10.8 + dx], [0, 1.02, -19.2 + dy]], np.float32)
            out = cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return out


def draw_caption(out, to, y):
    if COVER and to < 0.68: return
    ci, act = active_chunk(to)
    if ci is None: return
    pp = caption_patch(ci, act)
    c = CHUNKS[ci]
    s = 1.0
    if STYLE in ('split', 'retro', 'wb', 'ide') and to - c['s'] < 0.12: s = 0.85 + 0.15 * eob((to - c['s']) / 0.12, 2.2)
    op = 1.0
    if STYLE == 'diary': op = clamp((to - c['s']) / 0.12)
    alpha_paste(out, scale_patch(pp, s), CAP_X if STYLE == 'split' else W / 2, y, op)


CAP_X = 520


# ------------------------------------------------------------------ style: split (bdc-split)
def compose_split(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw):
    lt = to - l0
    z = zoom_at(to, pi)
    out = np.zeros((H, W, 3), np.uint8)
    cap_y = 960
    if mode == 'split' and src_mode(frame) != 0:      # Riverside full-frame shot: no second camera -> full
        mode, kw = 'full', {}
    if mode in ('split', 'bhalf'):
        pos_of = {TOP: 'top', BOT: 'bottom'}
        for who in (TOP, BOT):
            pos = pos_of[who]; y0 = 0 if pos == 'top' else 960
            if mode == 'bhalf' and kw.get('pos', pos_of['P' if spk == 'K' else 'K']) == pos:
                out[y0:y0 + 960] = scenes.SCENES[kw['scene']](lt, l1 - l0, 1080, 960, **kw.get('args', {}))
                continue
            zz = z if who == spk else 1.0 + 0.02 * ((to - p['o']) / max(p['d'], .1))
            img = cam(frame, who, win, ts, 1080, 960, PANEL_S[who] * zz, TARGET[pos])
            if mode == 'split': img = dim(img, 1.0 if who == spk else 0.74)
            out[y0:y0 + 960] = img
        out[955:965] = (14, 12, 26)
        out[959:961] = VIOLET
    elif mode == 'full':
        who = kw.get('who', spk)
        out = cam(frame, who, win, ts, 1080, 1920, FULL_S * z, (kw.get('tx', TARGET['full'][0]), TARGET['full'][1]), cv2.INTER_CUBIC)
        cap_y = 1330
    elif mode == 'bfull':
        out = scenes.SCENES[kw['scene']](lt, l1 - l0, 1080, 1920, **kw.get('args', {})).copy()
        cap_y = kw.get('cap_y', 1480)
    out = np.ascontiguousarray(out)
    draw_emojis(out, to)
    if mode in ('split', 'bhalf'):
        for who, t0 in FIRST.items():
            if t0 <= to < t0 + 2.8:
                pos = 'top' if who == TOP else 'bottom'
                if mode == 'bhalf' and kw.get('pos', 'bottom' if spk == TOP else 'top') == pos: continue
                k = eob(min(1, (to - t0) / 0.3)); ok = 1 - eo((to - (t0 + 2.6)) / 0.2) if to > t0 + 2.6 else 1
                pp = chip_patch(FULLNAMES[who], 34, INK, WHITE, VIOLET if who == 'K' else (217, 70, 239))
                y = 800 if pos == 'top' else 1120
                alpha_paste(out, scale_patch(pp, max(0.05, k * ok)), 60 + pp.shape[1] / 2 - 24, y)
    draw_chips(out, to, mode)
    draw_titles(out, to, mode)
    draw_cta_split(out, to)
    draw_caption(out, to, cap_y)
    return out


def draw_cta_split(out, to):
    if not (CTA and to >= CTA['t']): return
    lt2 = to - CTA['t']
    if CTA.get('text'):
        pp = chip_patch(CTA['text'], 40, INK, WHITE, YELLOW)
        alpha_paste(out, scale_patch(pp, max(0.05, eob(min(1, lt2 / 0.25)))), W / 2, CTA.get('y', 250))
    state = 1 if lt2 > 0.95 else 0
    pp = cta_patch(state); s = eob(min(1, max(0, lt2 - 0.2) / 0.25))
    if 0.88 < lt2 < 1.02: s *= 0.93
    yb = CTA.get('y', 250) + 120
    if s > 0.02: alpha_paste(out, scale_patch(pp, max(0.05, s)), W / 2, yb)
    if 0.45 < lt2 < 1.5:
        k = eo((lt2 - 0.45) / 0.4)
        cx = 780 - 140 * k; cy = yb + 150 - 120 * k
        alpha_paste(out, cursor_patch(), cx + 30, cy + 40, 1.0 if lt2 < 1.35 else (1.5 - lt2) / 0.15)


# ------------------------------------------------------------------ style: diary
_brand = None


def shot_start(to):
    """start of current continuous shot (same speaker & same layout segment) for the slow push-in"""
    l0, _, mode, kw = layout_at(to)
    who = kw.get('who') or speaking(to)
    t = to
    pi = piece_at(to)
    while pi > 0 and PIECES[pi - 1]['spk'] == who and PIECES[pi - 1]['o'] >= l0 - 1e-6 and not kw.get('who'):
        pi -= 1
    return max(l0, PIECES[pi]['o'] if not kw.get('who') else l0)


def compose_diary(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw):
    global _brand
    if mode == 'card':
        out = ST.diary_card(to - l0, kw.get('eyebrow', ''), kw['head'], kw.get('sub', '')).copy()
    else:
        who = kw.get('who', spk)
        s0 = shot_start(to)
        push = 1.0 + 0.055 * clamp((to - s0) / 9.0)
        z = zoom_at(to, pi) * push * kw.get('z', 1.0)
        shown = pick(frame, who)
        out = cam(frame, shown, win, ts, 1080, 1920, FULL_S * z, (kw.get('tx', TARGET['diary'][0]), TARGET['diary'][1]), cv2.INTER_CUBIC)
        out = ST.diary_grade(out, bright=1.10 if shown == 'P' else 0.98)
    out = np.ascontiguousarray(out)
    if _brand is None: _brand = ST.diary_brand()
    if mode != 'card': alpha_paste(out, _brand, W / 2, 196)
    draw_emojis(out, to)
    draw_cold(out, to)
    draw_titles(out, to, mode)
    if mode != 'card':
        draw_caption(out, to, V.get('cap_y', 1400))
    if CTA and to >= CTA['t'] and mode != 'card':
        k = ('dcta',)
        if k not in _misc: _misc[k] = diary_cta_patch()
        op = clamp((to - CTA['t']) / 0.4)
        alpha_paste(out, _misc[k], W / 2, CTA.get('y', 1180) + (1 - op) * 18, op)
    # gold hairline progress bar
    out[0:6, :int(W * to / DUR)] = ST.GOLD
    return out


def diary_cta_patch():
    img = Image.new('RGBA', (860, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 859, 149], 16, fill=(14, 14, 20, 225), outline=(250, 204, 21, 150), width=2)
    d.rounded_rectangle([26, 30, 116, 120], 12, fill=(245, 245, 245, 255))
    d.text((40, 52), "BDC", font=inter(34, 'Black'), fill=(14, 14, 20, 255))
    d.text((140, 34), CTA.get('eyebrow', f'CAŁA ROZMOWA · ODCINEK #{EP}'), font=inter(22, 'Bold'), fill=ST.GOLD + (255,))
    d.text((140, 70), CTA.get('text', 'Pytanie do Ciebie w komentarzu ↓'), font=inter(34, 'ExtraBold'), fill=(255, 255, 255, 255))
    return to_np(shadowed(img, 16, (0, 10), 0.5, 30))


# ------------------------------------------------------------------ style: whiteboard
WB_H = getattr(clip, 'WB_H', 1000)


def compose_wb(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw):
    z = zoom_at(to, pi)
    out = np.zeros((H, W, 3), np.uint8)
    board = V.get('board')
    cap_y = WB_H
    if mode == 'wb':
        out[:WB_H] = board(to, 1080, WB_H)
        who = kw.get('who', spk)
        out[WB_H:] = cam(frame, who, win, ts, 1080, H - WB_H, PANEL_S[who] * z, TARGET['wb'])
        out[WB_H - 2:WB_H + 2] = ST.INKD
    elif mode == 'wbfull':
        out[:] = board(to, 1080, H)
        who = kw.get('who', spk)
        sub = cam(frame, who, win, ts, 300, 300, 1.0, (0.5, 0.45))
        if ('av', who) not in _misc or True:
            av = ST.wb_avatar_ring(sub, 0, 0, 90, ST.SPK_COL[who])
        alpha_paste(out, av, W - 150, H - 470)
        cap_y = kw.get('cap_y', 1380)
    elif mode == 'full':
        who = kw.get('who', spk)
        out = cam(frame, who, win, ts, 1080, 1920, FULL_S * z, TARGET['full'], cv2.INTER_CUBIC)
        cap_y = 1330
    out = np.ascontiguousarray(out)
    draw_emojis(out, to)
    if mode == 'wb':
        for who, t0 in FIRST.items():
            if t0 <= to < t0 + 2.8 and pick(frame, kw.get('who', spk)) == who:
                pp = chip_patch(FULLNAMES[who], 30, ST.INKD, WHITE, ST.SPK_COL[who])
                alpha_paste(out, scale_patch(pp, pop_k(to, t0, t0 + 2.8, 0.3, 0.2)), 60 + pp.shape[1] / 2 - 24, WB_H + 175)
    draw_chips(out, to, mode)
    draw_titles(out, to, mode)
    draw_caption(out, to, cap_y)
    if CTA and to >= CTA['t']:
        k = ('wcta',)
        if k not in _misc: _misc[k] = wb_cta_patch()
        alpha_paste(out, scale_patch(_misc[k], pop_k(to, CTA['t'], 1e9)), W / 2, CTA.get('y', 1300))
    return out


def wb_cta_patch():
    img = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 899, 169], 20, fill=(255, 255, 255, 255), outline=(37, 99, 235, 255), width=4)
    d.text((34, 26), CTA.get('eyebrow', f'BETTER DEV CLUB #{EP} · CAŁY ODCINEK NA KANALE'), font=inter(22, 'ExtraBold'), fill=(37, 99, 235, 255))
    txt = CTA.get('text', 'A Ty? Napisz w komentarzu ↓')
    fs = 44
    while inter(fs, 'Black').getlength(txt) > 825 and fs > 26: fs -= 1
    d.text((34, 70), txt, font=inter(fs, 'Black'), fill=ST.INKD + (255,))
    return to_np(shadowed(img, 14, (0, 8), 0.3, 30))


# ------------------------------------------------------------------ style: retro
RT_H = 640


def compose_retro(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw):
    fi = int(to * FPS)
    z = zoom_at(to, pi)
    out = np.zeros((H, W, 3), np.uint8)
    if mode in ('retro', 'curtain'):
        if mode == 'curtain':
            k = eob(clamp((to - l0) / 0.5), 1.2)
            sc = retro_top(to, fi)
            cur = ST.retro_curtain(to - l0, EP, V.get('minutes', 42))
            y = int(-RT_H + RT_H * k)
            sc = sc.copy()
            if y > -RT_H:
                ys = max(0, y)
                sc[ys:y + RT_H] = cur[ys - y:RT_H]
            out[:RT_H] = sc
        else:
            out[:RT_H] = retro_top(to, fi)
        who = kw.get('who', spk)
        out[RT_H:] = cam(frame, who, win, ts, 1080, H - RT_H, 1.22 * z, TARGET['retro'])
        lab = None
        for t0, label in SEAM:
            if t0 <= to: lab = label
        if lab:
            k = ('seam', lab)
            if k not in _misc: _misc[k] = ST.retro_seam(lab)
            alpha_paste(out, _misc[k], W / 2, RT_H + 26)
    elif mode == 'full':
        who = kw.get('who', spk)
        out = cam(frame, who, win, ts, 1080, 1920, FULL_S * z, TARGET['full'], cv2.INTER_CUBIC)
    out = np.ascontiguousarray(out)
    draw_emojis(out, to)
    draw_chips(out, to, mode)
    draw_titles(out, to, mode)
    draw_caption(out, to, V.get('cap_y', 1430))
    return out


def retro_top(to, fi):
    card = None; t0 = 0
    for c in RPG:
        if c['t0'] <= to < c['t1']: card = c; t0 = c['t0']
    return ST.retro_scene(to, fi, 1080, RT_H, card=card, card_t0=t0, cast=V.get('cast', ('dev', 'bot', 'bug')),
                          extra=V.get('scene_extra'))


# ------------------------------------------------------------------ style: fireship-ide (#50)
IDE_H = getattr(clip, 'IDE_H', 1000)


def compose_ide(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw):
    z = zoom_at(to, pi)
    out = np.zeros((H, W, 3), np.uint8)
    board = V.get('board')
    cap_y = IDE_H
    who = kw.get('who', spk)
    if mode == 'ide':
        out[:IDE_H] = board(to, 1080, IDE_H)
        out[IDE_H:] = cam(frame, who, win, ts, 1080, H - IDE_H, PANEL_S[who] * z, TARGET['wb'])
        out[IDE_H - 2:IDE_H + 2] = IDE.BORDER
    elif mode == 'full':
        out = cam(frame, who, win, ts, 1080, 1920, FULL_S * z, TARGET['full'], cv2.INTER_CUBIC)
        cap_y = 1330
    out = np.ascontiguousarray(out)
    draw_emojis(out, to)
    if mode == 'ide':
        shown = pick(frame, who)
        hp = IDE.handle_patch(shown)
        alpha_paste(out, hp, 52 + hp.shape[1] / 2, 1500)
        for w_, t0 in FIRST.items():
            if t0 <= to < t0 + 2.8 and shown == w_:
                pp = IDE.name_patch(w_, FULLNAMES[w_])
                alpha_paste(out, scale_patch(pp, pop_k(to, t0, t0 + 2.8, 0.3, 0.2)), 40 + pp.shape[1] / 2, IDE_H + 175)
    draw_chips(out, to, mode)
    draw_titles(out, to, mode)
    draw_caption(out, to, cap_y)
    if CTA and to >= CTA['t']:
        k = ('icta',)
        if k not in _misc: _misc[k] = IDE.cta_patch(CTA.get('eyebrow', f'BETTER DEV CLUB #{EP} · CAŁY ODCINEK NA KANALE'),
                                                    CTA.get('text', 'A Ty? Napisz w komentarzu ↓'))
        alpha_paste(out, scale_patch(_misc[k], pop_k(to, CTA['t'], CTA.get('t1', 1e9))), W / 2, CTA.get('y', 236))
    out[0:5, :int(W * to / DUR)] = IDE.BLUE
    return out


COMPOSE = {'split': compose_split, 'diary': compose_diary, 'wb': compose_wb, 'retro': compose_retro, 'ide': compose_ide}[STYLE]


def compose(frame, win, ts, to):
    pi = piece_at(to); p = PIECES[pi]; spk = p['spk']
    l0, l1, mode, kw = layout_at(to)
    out = COMPOSE(frame, win, ts, to, pi, p, spk, l0, l1, mode, kw)
    promo.draw_mid(out, to, MID_T, y=MID_Y)
    promo.draw_intro(out, to, COVER, EP)
    return draw_fx(out, to)


# ------------------------------------------------------------------ sfx plan (auto + explicit)
def sfx_plan():
    ev = [(n, t, db) for n, t, db in V.get('sfx', [])]
    prev = None
    for t, mode, kw in LAYOUT:
        key = (mode, kw.get('scene'), kw.get('who'))
        if key != prev and t > 0.05:
            if STYLE == 'split':
                if mode in ('bhalf', 'bfull'): ev.append(('whoosh', t - 0.16, -17))
                elif mode == 'full': ev.append(('snap', t, -20))
                elif prev and prev[0] in ('bhalf', 'bfull'): ev.append(('whoosh2', t - 0.1, -22))
            elif STYLE == 'diary':
                if mode == 'card': ev.append(('boom_soft', t, -14))
            elif STYLE == 'wb':
                if mode == 'wbfull': ev.append(('whoosh', t - 0.16, -20))
            elif STYLE == 'ide':
                if mode == 'full': ev.append(('snap', t, -21))
                elif prev and prev[0] == 'full': ev.append(('whoosh2', t - 0.1, -24))
            elif STYLE == 'retro':
                if mode == 'curtain': ev.append(('clear8', t + 0.1, -16))
        prev = key
    for tt in TITLES:
        for k, (_, _, ta) in enumerate(tt['lines']):
            if tt.get('nosfx'): continue
            ev.append(('pop' if not tt.get('slam') else 'hit', ta, -17 if k == 0 else -19))
    for c in CHIPS:
        if not c.get('nosfx'): ev.append(('pop', c['t0'], -20))
    for c in RPG:
        if not c.get('nosfx'): ev.append((c.get('sfx', 'coin8'), c['t0'], -19))
    for ea, eb, e, x, y, sz in EMOJIS: ev.append(('pop', ea, -21))
    for t, kind, *a in FX:
        if kind == 'shake': ev.append(('hit', t, -13))
    if CTA and STYLE == 'split': ev += [('tick', CTA['t'] + 0.95, -12), ('ding', CTA['t'] + 0.98, -16)]
    if MID_T is not None: ev += promo.mid_sfx(MID_T)
    if COVER: ev += [('whoosh2', 0.5, -24)]
    return ev


# ------------------------------------------------------------------ main loop
def frames():
    nf = int(round(DUR * FPS))
    f0, f1 = 0, nf
    if PREVIEW: f0, f1 = [int(float(x) * FPS) for x in PREVIEW.split(',')]
    fsz = 1920 * 1080 * 3
    cur_pi, dec, dec_t, frame = None, None, None, None
    for fi in range(f0, f1):
        to = (fi + 0.5) / FPS
        pi = piece_at(to); p = PIECES[pi]
        ts = p['a'] + (to - p['o'])
        if pi != cur_pi:
            if dec: dec.kill()
            dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ts:.4f}', '-threads', '2', '-i', f'{GRADED}/{p["win"]}.mp4',
                                    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=fsz * 2)
            dec_t = ts - 1.0 / FPS; cur_pi = pi; frame = None
        while dec_t + 1.0 / FPS <= ts + 1e-6 or frame is None:
            raw = dec.stdout.read(fsz)
            if len(raw) < fsz: break
            frame = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3); dec_t += 1.0 / FPS
        yield fi, frame, p['win'], ts, to
    if dec: dec.kill()


def render():
    enc_cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if not PREVIEW:
        enc_cmd += ['-i', f'{WORK}/final_audio.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000']
    enc_cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                '-color_trc', 'bt709', '-color_range', 'tv',
                '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '5', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', '-shortest', OUT]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    tt = time.time()
    for fi, frame, win, ts, to in frames():
        out = compose(frame, win, ts, to)
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        if fi % 240 == 0: print(f'frame {fi}  {time.time() - tt:.0f}s', flush=True)
    enc.stdin.close(); enc.wait()


def grab(ts, win):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ts:.3f}', '-i', f'{GRADED}/{win}.mp4',
                          '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)


def still(ts_list, path, size=(360, 640)):
    tiles = []
    for to in ts_list:
        pi = piece_at(to); p = PIECES[pi]; ts = p['a'] + (to - p['o'])
        o = compose(grab(ts, p['win']), p['win'], ts, to)
        o = cv2.resize(o, size, interpolation=cv2.INTER_AREA)
        cv2.putText(o, f"{to:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(o)
    cols = min(len(tiles), 6)
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    img = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    cv2.imwrite(path, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == '__main__':
    print(f'{CLIP} [{STYLE}]: duration {DUR:.2f}s, {len(PIECES)} pieces, {len(CHUNKS)} caption chunks')
    if os.environ.get('STILLS'):
        ts = [float(x) for x in os.environ['STILLS'].split(',')]
        still(ts, f'{WORK}/stills.jpg'); print('stills', f'{WORK}/stills.jpg'); sys.exit()
    if not PREVIEW:
        voice = engine.build_voice(PIECES, DUR, WORK)
        engine.mix_audio(voice, sfx_plan(), DUR, WORK)
    render()
    print('done', OUT)
