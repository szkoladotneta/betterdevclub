"""Text / graphics primitives for the reels (PIL -> RGBA)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from functools import lru_cache
from pathlib import Path
import bdcenv
FONTS = bdcenv.FONTS

MONT = bdcenv.MONT
INTER = bdcenv.INTER
MONO = bdcenv.MONO
MONO_B = bdcenv.MONO_B
EMOJI = bdcenv.EMOJI

W, H = 1080, 1920
VIOLET = (124, 58, 237)
VIOLET_D = (81, 43, 212)
YELLOW = (255, 214, 10)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
INK = (12, 10, 22)
GREEN = (52, 211, 153)
RED = (239, 68, 68)
MUTED = (150, 142, 190)


@lru_cache(maxsize=128)
def font(size, weight='Black'):
    f = ImageFont.truetype(MONT, size)
    f.set_variation_by_name(weight)
    return f


@lru_cache(maxsize=64)
def inter(size, w='Bold'):
    f = ImageFont.truetype(INTER, size)
    weights = {'Regular':400, 'Medium':500, 'SemiBold':600, 'Bold':700, 'ExtraBold':800, 'Black':900}
    f.set_variation_by_axes([14, weights.get(w, 700)])
    return f


@lru_cache(maxsize=32)
def mono(size, bold=False):
    return ImageFont.truetype(MONO_B, size, index=bdcenv.MONO_B_INDEX) if bold else ImageFont.truetype(MONO, size)


def text_size(txt, f, stroke=0):
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    return r - l, b - t, l, t


def to_np(img):
    return np.asarray(img, dtype=np.uint8)


def shadowed(img, radius=10, offset=(0, 6), alpha=0.55, pad=30):
    w, h = img.size
    out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: int(v * alpha))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    out = out.filter(ImageFilter.GaussianBlur(radius))
    out.alpha_composite(img, (pad, pad))
    return out


# ---------------------------------------------------------------- captions
CAP_SIZE = 74
CAP_STROKE = 9
CAP_MAXW = 880


def layout_words(words, size=CAP_SIZE, maxw=CAP_MAXW):
    f = font(size)
    space = int(size * 0.28)
    lines, cur, cw = [], [], 0
    for wd in words:
        ww = text_size(wd, f, CAP_STROKE)[0]
        if cur and cw + space + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((wd, ww)); cw += (space if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return lines, space


def render_caption(words, active=-1, keywords=(), size=CAP_SIZE, hl=VIOLET):
    f = font(size)
    lines, space = layout_words(words, size)
    lh = int(size * 1.18)
    widths = [sum(w for _, w in ln) + space * (len(ln) - 1) for ln in lines]
    bw = max(widths) + 60
    bh = lh * len(lines) + 40
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    idx = 0; y = 20
    for ln, lw in zip(lines, widths):
        x = (bw - lw) // 2
        for wd, ww in ln:
            if idx == active:
                pad_x, pad_y = 14, 6
                _, th, _, ty = text_size(wd, f, 0)
                box = [x - pad_x + CAP_STROKE // 2, y + ty - pad_y - 2,
                       x + ww + pad_x - CAP_STROKE // 2, y + ty + th + pad_y + 4]
                d.rounded_rectangle(box, 16, fill=hl + (255,))
            col = WHITE
            key = wd.strip('.,!?:;"„”…').upper()
            if idx != active and key in keywords:
                col = YELLOW
            d.text((x, y), wd, font=f, fill=col, stroke_width=CAP_STROKE, stroke_fill=BLACK)
            x += ww + space
            idx += 1
        y += lh
    return shadowed(img, radius=8, offset=(0, 5), alpha=0.5, pad=24)


# ---------------------------------------------------------------- titles
PAL = {'w': (WHITE, INK), 'v': (VIOLET, WHITE), 'y': (YELLOW, INK), 'k': (INK, WHITE), 'r': (RED, WHITE),
       'g': ((22, 163, 74), WHITE)}


def render_title_block(lines, size=92, styles=None, maxw=920):
    styles = styles or ['w'] * len(lines)
    rows = []
    for ln, st in zip(lines, styles):
        s = size; ff = font(s)
        tw, th, tl, tt = text_size(ln, ff)
        while tw > maxw - 60 and s > 40:
            s -= 4; ff = font(s); tw, th, tl, tt = text_size(ln, ff)
        bg, fg = PAL[st]
        padx, pady = int(s * 0.32), int(s * 0.2)
        box = Image.new('RGBA', (tw + 2 * padx, th + 2 * pady), (0, 0, 0, 0))
        dd = ImageDraw.Draw(box)
        dd.rounded_rectangle([0, 0, box.size[0] - 1, box.size[1] - 1], int(s * 0.22), fill=bg + (255,))
        dd.text((padx - tl, pady - tt), ln, font=ff, fill=fg)
        rows.append(box)
    gap = -6
    bw = max(r.size[0] for r in rows)
    bh = sum(r.size[1] for r in rows) + gap * (len(rows) - 1)
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    y = 0
    for r in rows:
        img.alpha_composite(r, ((bw - r.size[0]) // 2, y))
        y += r.size[1] + gap
    return shadowed(img, radius=14, offset=(0, 10), alpha=0.45, pad=36)


def split_emoji(text):
    if text and ord(text[0]) > 0x2100 and not text[0].isalnum():
        e, rest = (text.split(' ', 1) + [''])[:2]
        return e, rest.strip()
    return None, text


def render_pill(text, size=40, bg=INK, fg=WHITE, dot=None, alpha=235):
    em, text = split_emoji(text)
    f = font(size, 'ExtraBold')
    tw, th, tl, tt = text_size(text, f)
    padx, pady = int(size * 0.6), int(size * 0.4)
    extra = int(size * 0.55) if dot else 0
    eextra = int(size * 1.45) if em else 0
    img = Image.new('RGBA', (tw + 2 * padx + extra + eextra, th + 2 * pady), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], img.size[1] // 2, fill=bg + (alpha,))
    if dot:
        r = int(size * 0.2); cy = img.size[1] // 2; cx = padx + r
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=dot + (255,))
    if em:
        e = render_emoji(em, int(size * 1.15))
        img.alpha_composite(e, (padx + extra, (img.size[1] - e.size[1]) // 2))
    d.text((padx + extra + eextra - tl, pady - tt), text, font=f, fill=fg)
    return shadowed(img, radius=10, offset=(0, 6), alpha=0.4, pad=24)


@lru_cache(maxsize=64)
def render_emoji(ch, size=140):
    f = ImageFont.truetype(EMOJI, 109)
    img = Image.new('RGBA', (180, 180), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10, 10), ch, font=f, embedded_color=True)
    img = img.crop(img.getbbox())
    s = size / max(img.size)
    return img.resize((max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s))), Image.LANCZOS)


# ---------------------------------------------------------------- compositing
def alpha_paste(frame, patch, cx, cy, opacity=1.0):
    """frame: HxWx3 uint8 (in place). patch: hxwx4 uint8. centered at cx,cy"""
    h, w = patch.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    x1, y1 = x0 + w, y0 + h
    fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x1, frame.shape[1]), min(y1, frame.shape[0])
    if fx0 >= fx1 or fy0 >= fy1: return
    p = patch[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = p[..., 3:4].astype(np.float32) * (opacity / 255.0)
    roi = frame[fy0:fy1, fx0:fx1]
    roi[:] = (p[..., :3] * a + roi * (1 - a)).astype(np.uint8)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eob(x, s=1.6): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def ramp(t, t0, d=0.25): return clamp((t - t0) / d)
