"""fireship-ide style (#50): dark code-editor panel (GitHub-dark palette, JetBrains Mono) above the speaker.
A board is built from a declarative spec (see IDEBoard) and called as board(t, w, h) -> RGB uint8, like the whiteboard boards.
Typing is driven by output time, so every line / command can land on a spoken word."""
import re
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gfx import inter, to_np, shadowed, eo, eob, eio, clamp, render_emoji

import bdcenv
FONTS = bdcenv.JB


@lru_cache(maxsize=32)
def jb(size, w='Medium'):
    return ImageFont.truetype(FONTS + f'JetBrainsMono-{w}.woff2', size)


BG = (13, 17, 23)            # #0d1117
PANEL = (22, 27, 34)         # #161b22
PANEL2 = (1, 4, 9)           # #010409 terminal
BORDER = (48, 54, 61)        # #30363d
TXT = (230, 237, 243)        # #e6edf3
MUTED = (139, 148, 158)      # #8b949e
LN = (72, 79, 88)            # #484f58
BLUE = (88, 166, 255)        # #58a6ff
BLUE_D = (31, 111, 235)      # #1f6feb
GREEN = (126, 231, 135)      # #7ee787
GREEN_D = (46, 160, 67)      # #2ea043
RED = (255, 123, 114)        # #ff7b72
RED_L = (255, 161, 152)      # #ffa198
RED_D = (248, 81, 73)        # #f85149
ORANGE = (240, 136, 62)      # #f0883e
ORANGE_D = (219, 109, 40)
PURPLE = (210, 168, 255)     # #d2a8ff
STR = (165, 214, 255)        # #a5d6ff
KEY = (121, 192, 255)        # #79c0ff
YEL = (227, 179, 65)         # #e3b341
SPK = {'K': BLUE, 'P': ORANGE}
SPK_D = {'K': BLUE_D, 'P': ORANGE_D}
HANDLE = {'K': '@kajetan', 'P': '@piotrek'}

# ---------------------------------------------------------------- syntax colouring
_TOK = {
    'yaml': [(r'#.*$', MUTED), (r'^\s*-\s', TXT), (r'[A-Za-z_][\w.\-]*(?=\s*:)', KEY), (r'"[^"]*"|\'[^\']*\'', STR),
             (r'\b(true|false|null|yes|no)\b', PURPLE), (r'\b\d+(\.\d+)?\b', BLUE), (r'[:\[\]{},]', MUTED)],
    'sh': [(r'#.*$', MUTED), (r'^\$', GREEN), (r'^>', MUTED), (r'\s--?[\w-]+', KEY), (r'"[^"]*"|\'[^\']*\'', STR),
           (r'\b(git|bash|rm|curl|apt|npm|ffmpeg|python3|ls|cat|sudo)\b', PURPLE), (r'✓.*$', GREEN), (r'✗.*$', RED)],
    'md': [(r'^#+ .*$', PURPLE), (r'^\s*[-*] ', ORANGE), (r'`[^`]*`', STR), (r'\*\*[^*]*\*\*', TXT), (r'\b\d+\b', BLUE)],
    'js': [(r'//.*$', MUTED), (r'"[^"]*"|\'[^\']*\'|`[^`]*`', STR), (r'\b(const|let|await|return|if|else|new|function|true|false|null)\b', PURPLE),
           (r'\b\d+(\.\d+)?\b', BLUE), (r'[A-Za-z_]\w*(?=\()', KEY)],
    'txt': [],
}


def tokens(text, lang, base=TXT):
    """-> list of (substring, colour)"""
    rules = _TOK.get(lang, [])
    cols = [base] * len(text)
    taken = [False] * len(text)
    for pat, col in rules:
        for m in re.finditer(pat, text):
            if any(taken[m.start():m.end()]): continue
            for i in range(m.start(), m.end()): cols[i] = col; taken[i] = True
    out = []
    for i, ch in enumerate(text):
        if out and out[-1][1] == cols[i]: out[-1][0] += ch
        else: out.append([ch, cols[i]])
    return [(a, b) for a, b in out]


# ---------------------------------------------------------------- small widgets
def pill(d, x, y, text, f, fg, bg, outline=None, padx=14, pady=7, r=8):
    l, t, rr, b = f.getbbox(text)
    w, h = rr - l + 2 * padx, b - t + 2 * pady
    d.rounded_rectangle([x, y, x + w, y + h], r, fill=bg, outline=outline, width=2 if outline else 0)
    d.text((x + padx - l, y + pady - t), text, font=f, fill=fg)
    return w, h


def ide_caption(words, active, spk, size=60, maxw=980):
    f = inter(size, 'Black'); sp = int(size * 0.28)
    lines, cur, cw = [], [], 0
    for i, wd in enumerate(words):
        ww = f.getlength(wd)
        if cur and cw + sp + ww > maxw - 70: lines.append(cur); cur, cw = [], 0
        cur.append((i, wd, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    lh = int(size * 1.22)
    bw = int(max(sum(x[2] for x in l) + sp * (len(l) - 1) for l in lines)) + 70
    bh = lh * len(lines) + 36
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], 16, fill=PANEL + (246,), outline=BORDER + (255,), width=3)
    d.rectangle([0, 14, 5, bh - 15], fill=SPK[spk] + (255,))
    for li, l in enumerate(lines):
        lw = sum(x[2] for x in l) + sp * (len(l) - 1)
        x = (bw - lw) / 2; y = 18 + li * lh
        for i, wd, ww in l:
            if i == active:
                l0, t0, r0, b0 = f.getbbox(wd)
                d.rounded_rectangle([x - 10, y + t0 - 8, x + ww + 10, y + b0 + 8], 10, fill=SPK_D[spk] + (255,))
            d.text((x, y), wd, font=f, fill=(255, 255, 255, 255))
            x += ww + sp
    return to_np(shadowed(img, 14, (0, 8), 0.45, 30))


@lru_cache(maxsize=8)
def handle_patch(spk):
    f = jb(26, 'Bold'); l, t, r, b = f.getbbox(HANDLE[spk])
    img = Image.new('RGBA', (r - l + 34, b - t + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], 9, fill=(13, 17, 23, 225), outline=BORDER + (255,), width=2)
    d.text((17 - l, 11 - t), HANDLE[spk], font=f, fill=SPK[spk] + (255,))
    return to_np(img)


@lru_cache(maxsize=8)
def name_patch(spk, full):
    f = inter(30, 'ExtraBold'); l, t, r, b = f.getbbox(full)
    img = Image.new('RGBA', (r - l + 72, b - t + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], 12, fill=PANEL + (240,), outline=SPK[spk] + (255,), width=3)
    d.ellipse([18, img.size[1] / 2 - 8, 34, img.size[1] / 2 + 8], fill=SPK[spk] + (255,))
    d.text((48 - l, 15 - t), full, font=f, fill=(255, 255, 255, 255))
    return to_np(shadowed(img, 10, (0, 6), 0.4, 22))


def cta_patch(eyebrow, text):
    w = 960
    fs = 44
    while inter(fs, 'Black').getlength(text) > w - 90 and fs > 26: fs -= 1
    h = 150
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 16, fill=BLUE_D + (255,))
    d.text((34, 24), '▶ ' + eyebrow, font=jb(22, 'Bold'), fill=(255, 255, 255, 220))
    d.text((34, 66), text, font=inter(fs, 'Black'), fill=(255, 255, 255, 255))
    return to_np(shadowed(img, 16, (0, 10), 0.5, 30))


# ---------------------------------------------------------------- the board
class IDEBoard:
    """spec keys:
      tag, title            header chip + big headline above the window (title may be [(t, text)] to change)
      file, tabs            window file name and tab strip (tabs: list of names or [(t, [names], active)])
      status                [(t, text, colour)] pill in the title bar
      code                  [dict(at, text, kind='ctx|add|del|warn|cmt', lang, del_at, hl_at, hl_until, speed)]
      term                  dict(at, h, lines=[dict(at, text, kind='cmd|out|ok|err', speed)])
      cards                 [dict(at, until, who='K'|'P'|None, head, body, col, y)] review-comment style popups
      stamps                [dict(at, until, text, col, y, rot, size)]
      emojis                [(at, until, ch, x, y, size)]
      lh, fs                line height / font size
    """
    X0, X1 = 38, 1042

    def __init__(self, spec, h=1000):
        self.s = spec
        self.H = h
        self.WY0 = spec.get('win_y', 300)
        self.WY1 = spec.get('win_y1', h - 34)
        self.fs = spec.get('fs', 38)
        self.lh = spec.get('lh', 56)
        self._cache = {}

    # --------------------------------------------------------- static parts
    @lru_cache(maxsize=16)
    def _chrome(self, w, h, title, tag, file, tabs_key, active):
        img = Image.new('RGB', (w, h), BG)
        a = np.asarray(img).astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w]
        g = np.clip(1 - np.hypot((xx - w * 0.85) / (w * 0.9), (yy - h * 0.05) / (h * 0.9)), 0, 1) ** 2 * 0.55
        a += g[..., None] * (np.array([31, 60, 120], np.float32) - a) * 0.35
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(img)
        # header chip + headline
        if tag:
            pill(d, 52, 150, tag, jb(22, 'Bold'), BLUE, (13, 30, 54), outline=(31, 78, 140), padx=14, pady=8)
        if title:
            s = 54; ft = inter(s, 'Black')
            while ft.getlength(title) > w - 104 and s > 34: s -= 2; ft = inter(s, 'Black')
            d.text((52, 206), title, font=ft, fill=(255, 255, 255))
        # window
        x0, x1, y0, y1 = self.X0, self.X1, self.WY0, self.WY1
        d.rounded_rectangle([x0, y0, x1, y1], 16, fill=BG, outline=BORDER, width=2)
        d.rounded_rectangle([x0, y0, x1, y0 + 58], 16, fill=PANEL)
        d.rectangle([x0, y0 + 40, x1, y0 + 58], fill=PANEL)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([x0 + 22 + i * 26, y0 + 22, x0 + 36 + i * 26, y0 + 36], fill=c)
        d.text((x0 + 112, y0 + 16), file, font=jb(24, 'Bold'), fill=TXT)
        # tabs
        ty = y0 + 58
        d.rectangle([x0 + 2, ty, x1 - 2, ty + 48], fill=(1, 4, 9))
        d.line([(x0 + 2, ty + 48), (x1 - 2, ty + 48)], fill=BORDER, width=2)
        tx = x0 + 2
        for name in tabs_key:
            f = jb(22, 'Medium'); tw = f.getlength(name) + 44
            on = name == active
            d.rectangle([tx, ty, tx + tw, ty + 48], fill=BG if on else (1, 4, 9))
            if on: d.rectangle([tx, ty, tx + tw, ty + 3], fill=BLUE)
            d.line([(tx + tw, ty), (tx + tw, ty + 48)], fill=BORDER, width=1)
            d.text((tx + 22, ty + 12), name, font=f, fill=TXT if on else MUTED)
            tx += tw
        return img

    # --------------------------------------------------------- helpers
    def _at(self, key, t, default=None):
        cur = default
        for item in self.s.get(key, []):
            if item[0] <= t: cur = item
        return cur

    def _typed(self, text, at, t, speed=55):
        n = int((t - at) * speed) + 2
        return text[:max(0, min(len(text), n))], n < len(text)

    def _draw_line(self, d, x, y, text, lang, kind, typing, cursor_on, f, strike=False, fade=1.0):
        base = {'add': GREEN, 'del': RED_L, 'warn': RED, 'cmt': MUTED}.get(kind)
        toks = [(text, base)] if base is not None and kind != 'ctx' else tokens(text, lang)
        xx = x
        for s, col in toks:
            c = tuple(int(v * fade + BG[i] * (1 - fade)) for i, v in enumerate(col))
            d.text((xx, y), s, font=f, fill=c)
            xx += f.getlength(s)
        if strike:
            d.line([(x, y + self.fs * 0.62), (xx, y + self.fs * 0.62)], fill=RED_D, width=3)
        if typing and cursor_on:
            d.rectangle([xx + 2, y + 2, xx + 16, y + self.fs + 4], fill=BLUE)
        return xx

    # --------------------------------------------------------- frame
    def __call__(self, t, w, h):
        s = self.s
        title = s.get('title', '')
        if isinstance(title, list):
            cur = title[0][1]
            for tt, txt in title:
                if tt <= t: cur = txt
            title = cur
        tabs = s.get('tabs', [s.get('file', 'main')])
        active = s.get('file', tabs[0] if tabs and isinstance(tabs[0], str) else 'main')
        if tabs and not isinstance(tabs[0], str):
            cur = tabs[0]
            for it in tabs:
                if it[0] <= t: cur = it
            tabs, active = cur[1], cur[2]
        file = active
        img = self._chrome(w, h, title, s.get('tag', ''), file, tuple(tabs), active).copy()
        d = ImageDraw.Draw(img)
        x0, x1, y0, y1 = self.X0, self.X1, self.WY0, self.WY1
        # status pill (title bar, right)
        st = self._at('status', t)
        if st:
            _, txt, col = st[:3]
            f = jb(24, 'Bold'); tw = f.getlength(txt)
            k = eob(clamp((t - st[0]) / 0.25))
            bx1 = x1 - 18; bx0 = bx1 - (tw + 28) * max(0.2, min(1, k))
            d.rounded_rectangle([bx0, y0 + 10, bx1, y0 + 48], 7, fill=tuple(int(c * 0.22 + PANEL[i] * 0.78) for i, c in enumerate(col)),
                                outline=col, width=2)
            if k > 0.6: d.text((bx0 + 14, y0 + 14), txt, font=f, fill=col)
        cursor_on = (t * 2.2) % 1 < 0.6
        # editor area
        terms = s.get('term') or []
        if isinstance(terms, dict): terms = [terms]
        term = None
        for tm in terms:
            if tm['at'] <= t < tm.get('until', 1e9) + 0.3: term = tm
        ty0 = y1
        if term:
            kk = eo(clamp((t - term['at']) / 0.3)) * (1 - eo(clamp((t - term.get('until', 1e9)) / 0.3)))
            ty0 = int(y1 - term.get('h', 300) * kk)
        cy0 = y0 + 58 + 48 + 16
        f = jb(self.fs, 'Medium'); fl = jb(int(self.fs * 0.8), 'Medium')
        tab0 = s.get('file', 'main')
        lines = [c for c in s.get('code', []) if c['at'] <= t and c.get('tab', tab0) == active]
        # scroll so the newest line stays visible above the terminal
        avail = int((ty0 - 12 - cy0) // self.lh)
        first = max(0, len(lines) - avail)
        scroll_px = 0
        if first > 0:
            scroll_px = 0
        for i, c in enumerate(lines[first:]):
            y = cy0 + i * self.lh
            if y + self.lh > ty0 - 4: break
            kind = c.get('kind', 'ctx')
            if c.get('del_at') is not None and t >= c['del_at']: kind = 'del'
            txt, typing = self._typed(c['text'], c['at'], t, c.get('speed', 55))
            rowbg = {'add': (18, 42, 30), 'del': (54, 22, 26), 'warn': (74, 24, 26)}.get(kind)
            hl = c.get('hl_at') is not None and c['hl_at'] <= t < c.get('hl_until', 1e9)
            if hl: rowbg = (56, 46, 14)
            if rowbg:
                k = eo(clamp((t - (c.get('del_at') or c['at'])) / 0.18))
                rb = tuple(int(rowbg[j] * k + BG[j] * (1 - k)) for j in range(3))
                d.rectangle([x0 + 2, y - 6, x1 - 2, y + self.lh - 8], fill=rb)
                edge = {'add': GREEN_D, 'del': RED_D, 'warn': RED_D}.get(kind, YEL)
                d.rectangle([x0 + 2, y - 6, x0 + 7, y + self.lh - 8], fill=edge)
            ln = c.get('ln', first + i + 1)
            d.text((x0 + 22, y + 4), f'{ln:>2}', font=fl, fill=LN)
            mark = {'add': '+', 'del': '-', 'warn': '!'}.get(kind)
            if mark: d.text((x0 + 78, y), mark, font=f, fill={'+': GREEN, '-': RED_L, '!': RED}[mark])
            self._draw_line(d, x0 + 104, y, txt, c.get('lang', 'yaml'), kind, typing, cursor_on, f,
                            strike=c.get('del_at') is not None and t >= c['del_at'] + 0.12)
        # idle cursor on the empty line after the last typed one
        if s.get('idle_cursor', True) and lines and cursor_on:
            last = lines[-1]
            _, typing = self._typed(last['text'], last['at'], t, last.get('speed', 55))
            nshown = len(lines) - first
            yy = cy0 + nshown * self.lh
            if not typing and yy + self.lh < ty0 - 4 and term is None:
                d.rectangle([x0 + 106, yy + 2, x0 + 120, yy + self.fs + 4], fill=BLUE)
        # terminal
        if term and ty0 < y1 - 8:
            d.rectangle([x0 + 2, ty0, x1 - 2, y1 - 2], fill=PANEL2)
            d.line([(x0 + 2, ty0), (x1 - 2, ty0)], fill=BORDER, width=2)
            d.text((x0 + 24, ty0 + 12), 'TERMINAL', font=jb(19, 'Bold'), fill=TXT)
            d.rectangle([x0 + 24, ty0 + 38, x0 + 128, ty0 + 40], fill=BLUE)
            d.text((x0 + 150, ty0 + 12), 'bash', font=jb(19, 'Medium'), fill=MUTED)
            tf = jb(int(self.fs * 0.9), 'Medium'); tlh = int(self.lh * 0.88)
            tl = [l for l in term['lines'] if l['at'] <= t]
            avail = max(1, int((y1 - 14 - (ty0 + 56)) // tlh))
            tl = tl[-avail:]
            for i, l in enumerate(tl):
                y = ty0 + 56 + i * tlh
                txt, typing = self._typed(l['text'], l['at'], t, l.get('speed', 40 if l.get('kind', 'cmd') == 'cmd' else 400))
                kind = l.get('kind', 'cmd')
                if kind == 'cmd':
                    d.text((x0 + 24, y), '$', font=tf, fill=GREEN)
                    self._draw_line(d, x0 + 24 + tf.getlength('$ '), y, txt, 'sh', 'ctx', typing, cursor_on, tf)
                else:
                    col = {'ok': GREEN, 'err': RED, 'out': MUTED, 'warn': YEL}.get(kind, MUTED)
                    d.text((x0 + 24, y), txt, font=tf, fill=col)
            if tl and cursor_on:
                last = tl[-1]
                txt, typing = self._typed(last['text'], last['at'], t, last.get('speed', 40))
                if not typing and last.get('kind', 'cmd') != 'cmd' and len(tl) < avail:
                    y = ty0 + 56 + len(tl) * tlh
                    d.text((x0 + 24, y), '$', font=tf, fill=GREEN)
                    d.rectangle([x0 + 24 + tf.getlength('$ '), y + 2, x0 + 38 + tf.getlength('$ '), y + int(self.fs * 0.9) + 2], fill=BLUE)
        # review-comment cards
        for c in s.get('cards', []):
            if not (c['at'] <= t < c.get('until', 1e9)): continue
            k = eob(clamp((t - c['at']) / 0.3), 1.3)
            if t > c.get('until', 1e9) - 0.15: k *= max(0, (c['until'] - t) / 0.15)
            self._card(img, c, k)
        for st_ in s.get('stamps', []):
            if not (st_['at'] <= t < st_.get('until', 1e9)): continue
            k = eob(clamp((t - st_['at']) / 0.22), 1.6)
            if t > st_.get('until', 1e9) - 0.12: k *= max(0, (st_['until'] - t) / 0.12)
            self._stamp(img, st_, k)
        for im_ in s.get('images', []):
            if not (im_['at'] <= t < im_.get('until', 1e9)): continue
            k = eob(clamp((t - im_['at']) / 0.3), 1.3)
            if t > im_.get('until', 1e9) - 0.15: k *= max(0, (im_['until'] - t) / 0.15)
            self._image(img, im_, k, t)
        for m_ in s.get('meters', []):
            if not (m_['at'] <= t < m_.get('until', 1e9)): continue
            self._meter(img, m_, t)
        for at, until, ch, x, y, size in s.get('emojis', []):
            if at <= t < until:
                k = eob(clamp((t - at) / 0.25))
                e = render_emoji(ch, max(8, int(size * k)))
                img.alpha_composite(e, (int(x - e.size[0] / 2), int(y - e.size[1] / 2 + 6 * np.sin((t - at) * 5))))
        return np.asarray(img.convert('RGB'))

    def _card(self, img, c, k):
        if k <= 0.02: return
        w = c.get('w', 860)
        col = c.get('col') or (SPK[c['who']] if c.get('who') else BLUE)
        head = c.get('head', HANDLE.get(c.get('who'), ''))
        body = c.get('body', '')
        fb = inter(c.get('size', 40), 'Black')
        # wrap body
        words, lines, cur = body.split(), [], ''
        for wd in words:
            if fb.getlength((cur + ' ' + wd).strip()) > w - 70: lines.append(cur); cur = wd
            else: cur = (cur + ' ' + wd).strip()
        if cur: lines.append(cur)
        hh = 70 + len(lines) * int(fb.size * 1.2) + 26
        lay = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([0, 0, w - 1, hh - 1], 14, fill=PANEL + (250,), outline=col + (255,), width=3)
        d.text((28, 20), head, font=jb(24, 'Bold'), fill=col + (255,))
        if c.get('meta'):
            d.text((28 + jb(24, 'Bold').getlength(head) + 16, 23), c['meta'], font=inter(20, 'SemiBold'), fill=MUTED + (255,))
        for i, l in enumerate(lines):
            d.text((28, 62 + i * int(fb.size * 1.2)), l, font=fb, fill=(255, 255, 255, 255))
        lay = shadowed(lay, 16, (0, 10), 0.55, 30)
        s = 0.9 + 0.1 * min(k, 1.2)
        lay = lay.resize((max(1, int(lay.size[0] * s)), max(1, int(lay.size[1] * s))), Image.BILINEAR)
        if k < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * clamp(k))))
        cx, cy = c.get('x', 540), c.get('y', 700)
        img.alpha_composite(lay, (int(cx - lay.size[0] / 2), int(cy - lay.size[1] / 2)))

    def _stamp(self, img, st, k):
        if k <= 0.02: return
        col = st.get('col', GREEN)
        f = inter(st.get('size', 64), 'Black'); txt = st['text']
        l, t0, r, b = f.getbbox(txt)
        w, h = r - l + 60, b - t0 + 40
        lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([0, 0, w - 1, h - 1], 12, fill=tuple(int(c * 0.18 + BG[i] * 0.82) for i, c in enumerate(col)) + (245,),
                            outline=col + (255,), width=5)
        d.text((30 - l, 20 - t0), txt, font=f, fill=col + (255,))
        lay = lay.rotate(st.get('rot', -4), resample=Image.BICUBIC, expand=True)
        lay = shadowed(lay, 14, (0, 10), 0.6, 30)
        lay = lay.resize((max(1, int(lay.size[0] * k)), max(1, int(lay.size[1] * k))), Image.BILINEAR)
        img.alpha_composite(lay, (int(st.get('x', 540) - lay.size[0] / 2), int(st.get('y', 640) - lay.size[1] / 2)))


@lru_cache(maxsize=16)
def _img_patch(path, w, label, col, r=14):
    im = Image.open(path).convert('RGB')
    s = w / im.width
    im = im.resize((w, int(im.height * s)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    im.putalpha(m)
    pad = 6
    out = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad + (58 if label else 0)), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([0, 0, out.width - 1, im.height + 2 * pad - 1], r + 4, fill=col + (255,))
    out.alpha_composite(im, (pad, pad))
    if label:
        f = jb(26, 'Bold'); l, t, rr, b = f.getbbox(label); tw = rr - l
        x0 = (out.width - tw) / 2 - 16; y0 = im.height + 2 * pad + 10
        d.rounded_rectangle([x0, y0, x0 + tw + 32, y0 + 42], 9, fill=PANEL + (250,), outline=col + (255,), width=2)
        d.text((x0 + 16 - l, y0 + 21 - (b + t) / 2), label, font=f, fill=col + (255,))
    return shadowed(out, 18, (0, 12), 0.6, 34)


def _image(self, img, im_, k, t):
    if k <= 0.02: return
    p = _img_patch(im_['path'], im_.get('w', 600), im_.get('label', ''), im_.get('col', BLUE))
    sc = (0.88 + 0.12 * min(k, 1.2)) * (1 + 0.02 * (t - im_['at']))
    p = p.resize((max(1, int(p.size[0] * sc)), max(1, int(p.size[1] * sc))), Image.BILINEAR)
    if k < 1: p.putalpha(p.split()[3].point(lambda v: int(v * clamp(k))))
    if im_.get('dim_at') is not None and t >= im_['dim_at']:
        a = p.split()[3].point(lambda v: int(v * 0.35)); p.putalpha(a)
    img.alpha_composite(p, (int(im_.get('cx', 540) - p.size[0] / 2), int(im_.get('cy', 640) - p.size[1] / 2)))
    if im_.get('x_at') is not None and t >= im_['x_at']:
        d = ImageDraw.Draw(img); kk = eo(clamp((t - im_['x_at']) / 0.25))
        cx, cy, r = im_.get('cx', 540), im_.get('cy', 640), int(min(p.size) * 0.32)
        d.line([(cx - r, cy - r), (cx - r + 2 * r * kk, cy - r + 2 * r * kk)], fill=RED_D, width=14)
        if kk > 0.5: d.line([(cx + r, cy - r), (cx + r - 2 * r * (kk - 0.5) * 2, cy - r + 2 * r * (kk - 0.5) * 2)], fill=RED_D, width=14)


def _meter(self, img, m_, t):
    k = eo(clamp((t - m_['at']) / 0.3))
    d = ImageDraw.Draw(img)
    x0, x1 = 80, 1000
    y = m_.get('y', 780)
    a = int(250 * k)
    d.rounded_rectangle([x0 - 20, y - 66, x1 + 20, y + 58], 14, fill=PANEL + (a,), outline=BORDER + (a,), width=2)
    d.text((x0, y - 54), m_.get('label', ''), font=jb(24, 'Bold'), fill=TXT + (a,))
    d.rounded_rectangle([x0, y, x1, y + 34], 10, fill=(1, 4, 9, a))
    acc = 0.0
    for seg in m_['segs']:
        frac, col, name = seg[0], seg[1], seg[2]
        at = seg[3] if len(seg) > 3 else m_['at']
        g = eo(clamp((t - at) / 0.6)) * frac
        if len(seg) > 5:                      # (frac, col, name, at, frac_end, at_end): animate to frac_end
            g = frac + (seg[4] - frac) * eio(clamp((t - seg[5]) / seg[6] if len(seg) > 6 else (t - seg[5]) / 1.2))
        if g <= 0: continue
        xa = x0 + (x1 - x0) * acc; xb = x0 + (x1 - x0) * (acc + g)
        d.rounded_rectangle([xa, y, max(xa + 4, xb), y + 34], 10, fill=col + (a,))
        if name and g > 0.08:
            f = jb(20, 'Bold'); d.text((xa + 12, y + 6), name, font=f, fill=(13, 17, 23, a))
        acc += g


IDEBoard._image = _image
IDEBoard._meter = _meter
