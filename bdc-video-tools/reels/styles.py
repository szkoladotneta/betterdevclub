"""Style primitives for BDC reels beyond bdc-split:
 - diary  (diary-of-a-ceo): cinematic full-face, serif titles, calm captions, impact cards, gold accents
 - wb     (bytebytego-whiteboard): white dotted board on top + speaker below, pastel blocks, drawn arrows, packet dots
 - retro  (retro-8bit-v2): 8-bit scene on top 1/3 (own generic pixel mascots), speaker 2/3, arcade karaoke
All drawn in PIL/numpy. No logos of other companies, no brand mascots."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, cv2
from functools import lru_cache
from gfx import inter, mono, to_np, shadowed, eo, eob, eio, ramp, clamp, render_emoji, W, H

import bdcenv
LORA = bdcenv.LORA
LORA_I = bdcenv.LORA_I
GOLD = (250, 204, 21)
INKD = (15, 23, 42)          # #0f172a


@lru_cache(maxsize=64)
def serif(size, italic=False, weight='Bold'):
    f = ImageFont.truetype(LORA_I if italic else LORA, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def blur_shadow(img, radius=14, alpha=0.9, pad=30, offset=(0, 4)):
    return shadowed(img, radius=radius, offset=offset, alpha=alpha, pad=pad)


# =============================================================== DIARY
_MASK = {}


def diary_mask(w=W, h=H):
    """vignette * top/bottom gradients as uint16 multiplier (0..256)"""
    if (w, h) not in _MASK:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        # radial vignette: ellipse 90% x 75% at (50%, 42%), clear until 35%, 0.78 dark at 100%
        dx = (x - 0.5 * w) / (0.9 * w / 2 * 1.0); dy = (y - 0.42 * h) / (0.75 * h / 2 * 1.0)
        r = np.sqrt(dx * dx + dy * dy)
        v = 1 - 0.70 * np.clip((r - 0.40) / 0.60, 0, 1) ** 1.3
        g = np.ones(h, np.float32); yy = np.arange(h) / h
        g = np.where(yy < 0.24, 1 - 0.62 * (1 - yy / 0.24), g)
        g = np.where(yy > 0.56, 1 - 0.88 * np.clip((yy - 0.56) / 0.44, 0, 1) ** 1.1, g)
        m = v * g[:, None]
        _MASK[(w, h)] = (m * 256).astype(np.uint16)[..., None]
    return _MASK[(w, h)]


@lru_cache(maxsize=4)
def diary_lut(bright=0.92):
    x = np.arange(256, dtype=np.float32)
    y = ((x - 128) * 1.14 + 128) * bright
    return np.clip(y, 0, 255).astype(np.uint8)


def diary_grade(img, sat=0.84, bright=0.92):
    out = cv2.LUT(img, diary_lut(bright))
    g = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)
    g3 = cv2.cvtColor(g, cv2.COLOR_GRAY2RGB)
    out = cv2.addWeighted(out, sat, g3, 1 - sat, 0)
    out = ((out.astype(np.uint16) * diary_mask(img.shape[1], img.shape[0])) >> 8).astype(np.uint8)
    return out


def diary_brand():
    """minimal top branding: letter-spaced BETTER DEV CLUB + gold hairline"""
    f = inter(24, 'Bold')
    txt = "BETTER DEV CLUB"
    sp = 7
    widths = [f.getlength(c) for c in txt]
    tw = int(sum(widths) + sp * (len(txt) - 1))
    img = Image.new('RGBA', (tw + 20, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    x = 10
    for c, cw in zip(txt, widths):
        d.text((x, 4), c, font=f, fill=(255, 255, 255, 190)); x += cw + sp
    d.rectangle([(tw + 20) / 2 - 24, 44, (tw + 20) / 2 + 24, 46], fill=GOLD + (255,))
    return to_np(img)


def rich_line(d, x, y, segs, size, color=(255, 255, 255), accent=GOLD):
    """segs: list of (text, accent_bool). returns width"""
    for txt, acc in segs:
        f = serif(size, italic=acc, weight='Bold')
        d.text((x, y), txt, font=f, fill=(accent if acc else color) + (255,))
        x += f.getlength(txt)
    return x


def rich_width(segs, size):
    return sum(serif(size, italic=a, weight='Bold').getlength(t) for t, a in segs)


def diary_title(lines, size=70, maxw=940):
    """lines: list of list[(text, accent)] — centered serif block with soft dark shadow"""
    s = size
    while max(rich_width(l, s) for l in lines) > maxw and s > 36: s -= 2
    lh = int(s * 1.12)
    bw = int(max(rich_width(l, s) for l in lines)) + 40
    img = Image.new('RGBA', (bw, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        lw = rich_width(l, s)
        rich_line(d, (bw - lw) / 2, 14 + i * lh, l, s)
    return to_np(blur_shadow(img, 18, 0.95, 40, (0, 8)))


def diary_caption(words, active, maxw=940, size=60, spk_label=None):
    f = inter(size, 'ExtraBold')
    sp = int(size * 0.30)
    lines, cur, cw = [], [], 0
    for i, wd in enumerate(words):
        ww = f.getlength(wd)
        if cur and cw + sp + ww > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((i, wd, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    lh = int(size * 1.18)
    top = 44 if spk_label else 0
    bw = int(max(sum(x[2] for x in l) + sp * (len(l) - 1) for l in lines)) + 40
    img = Image.new('RGBA', (max(bw, 300), top + lh * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if spk_label:
        fl = inter(24, 'Bold'); s2 = 6
        lw = sum(fl.getlength(c) for c in spk_label) + s2 * (len(spk_label) - 1)
        x = (img.size[0] - lw) / 2
        for c in spk_label:
            d.text((x, 0), c, font=fl, fill=GOLD + (255,)); x += fl.getlength(c) + s2
    for li, l in enumerate(lines):
        lw = sum(x[2] for x in l) + sp * (len(l) - 1)
        x = (img.size[0] - lw) / 2
        for i, wd, ww in l:
            col = GOLD if i == active else (255, 255, 255)
            d.text((x, top + 6 + li * lh), wd, font=f, fill=col + (255,))
            x += ww + sp
    # double soft shadow (0 4 20 + 0 2 6 @ .95)
    a = img.split()[3]
    sh1 = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh1.putalpha(a.point(lambda v: int(v * 0.95)))
    out = Image.new('RGBA', (img.size[0] + 80, img.size[1] + 80), (0, 0, 0, 0))
    big = Image.new('RGBA', out.size, (0, 0, 0, 0)); big.alpha_composite(sh1, (40, 44))
    big = big.filter(ImageFilter.GaussianBlur(14))
    small = Image.new('RGBA', out.size, (0, 0, 0, 0)); small.alpha_composite(sh1, (40, 42))
    small = small.filter(ImageFilter.GaussianBlur(4))
    out.alpha_composite(big); out.alpha_composite(big); out.alpha_composite(small); out.alpha_composite(img, (40, 40))
    return to_np(out)


def diary_card(t, eyebrow, head_segs, sub, w=W, h=H, bg=(9, 9, 13)):
    """full-screen impact card; head_segs: list of lines, each list[(text, accent)]"""
    img = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(img)
    k = eo(t / 0.35)
    s = 104
    while max(rich_width(l, s) for l in head_segs) > w - 140 and s > 50: s -= 4
    lh = int(s * 1.04)
    blockh = 60 + lh * len(head_segs) + 80
    y0 = h * 0.44 - blockh / 2 + (1 - k) * 24
    fe = inter(28, 'Bold'); s2 = 8
    ew = sum(fe.getlength(c) for c in eyebrow) + s2 * (len(eyebrow) - 1)
    x = (w - ew) / 2
    a = int(255 * k)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for c in eyebrow:
        ld.text((x, y0), c, font=fe, fill=GOLD + (a,)); x += fe.getlength(c) + s2
    for i, l in enumerate(head_segs):
        lw = rich_width(l, s); xx = (w - lw) / 2
        for txt, acc in l:
            f = serif(s, italic=acc, weight='Bold')
            ld.text((xx, y0 + 60 + i * lh), txt, font=f, fill=(GOLD if acc else (255, 255, 255)) + (a,))
            xx += f.getlength(txt)
    if sub:
        fs = inter(36, 'Medium')
        sw = fs.getlength(sub)
        ld.text(((w - sw) / 2, y0 + 60 + lh * len(head_segs) + 30), sub, font=fs, fill=(255, 255, 255, int(184 * k)))
    sc = 0.9 + 0.1 * eob(clamp(t / 0.35), 1.2)
    if sc < 0.999:
        lay = lay.resize((int(w * sc), int(h * sc)), Image.BILINEAR)
        base = Image.new('RGBA', (w, h), (0, 0, 0, 0)); base.alpha_composite(lay, (int((w - lay.size[0]) / 2), int((h - lay.size[1]) * 0.44)))
        lay = base
    img = img.convert('RGBA'); img.alpha_composite(lay)
    a = np.asarray(img.convert('RGB'))
    return ((a.astype(np.uint16) * diary_mask(w, h)) >> 8).astype(np.uint8)


# =============================================================== WHITEBOARD (bytebytego)
WB = dict(ink=INKD, blue=((219, 234, 254), (37, 99, 235), (30, 58, 138)), green=((220, 252, 231), (22, 163, 74), (20, 83, 45)),
          orange=((255, 237, 213), (234, 88, 12), (124, 45, 18)), red=((254, 226, 226), (220, 38, 38), (127, 29, 29)),
          mint=((209, 250, 229), (5, 150, 105), (6, 78, 59)), amber=((254, 243, 199), (217, 119, 6), (120, 53, 15)),
          gray=((241, 245, 249), (100, 116, 139), (30, 41, 59)))
SPK_COL = {'K': (37, 99, 235), 'P': (234, 88, 12)}


@lru_cache(maxsize=4)
def wb_background(w, h):
    img = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(img)
    for yy in range(16, h, 32):
        for xx in range(16, w, 32):
            d.ellipse([xx - 1.4, yy - 1.4, xx + 1.4, yy + 1.4], fill=(214, 222, 232))
    return img


def wb_box(d, img, cx, cy, bw, bh, k, pal='blue', title='', sub='', tag='', dashed=False, icon=None, tsize=36):
    """pastel block with 4px border, popping in with scale k (0..1+)"""
    if k <= 0.02: return
    fill, border, text = WB[pal]
    s = 0.85 + 0.15 * min(k, 1.15)
    ww, hh = bw * s, bh * s
    x0, y0, x1, y1 = cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2
    a = int(255 * clamp(k * 1.4))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([x0, y0, x1, y1], 20, fill=fill + (a,), outline=None)
    if dashed:
        _dashed_rrect(ld, [x0, y0, x1, y1], border + (a,), 4)
    else:
        ld.rounded_rectangle([x0, y0, x1, y1], 20, outline=border + (a,), width=4)
    tx = x0 + 28
    if icon:
        ld.rounded_rectangle([x0 + 22, cy - 38 * s, x0 + 22 + 76 * s, cy + 38 * s], 16, fill=border + (a,))
        e = render_emoji(icon, int(50 * s))
        lay.alpha_composite(e, (int(x0 + 22 + 38 * s - e.size[0] / 2), int(cy - e.size[1] / 2)))
        tx = x0 + 22 + 76 * s + 22
    yy = cy - (tsize * s) * (0.95 if sub or tag else 0.6)
    if tag:
        ld.text((tx, cy - tsize * s * 1.55), tag, font=inter(int(21 * s), 'ExtraBold'), fill=border + (a,))
        yy = cy - tsize * s * 0.75
    ld.text((tx, yy), title, font=inter(int(tsize * s), 'Black'), fill=text + (a,))
    if sub:
        ld.text((tx, yy + tsize * s * 1.25), sub, font=inter(int(23 * s), 'SemiBold'), fill=border + (a,))
    img.alpha_composite(lay)


def _dashed_rrect(d, box, col, width, dash=14, gap=9):
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in [(x0 + 20, y0, x1 - 20, y0), (x1, y0 + 20, x1, y1 - 20), (x1 - 20, y1, x0 + 20, y1), (x0, y1 - 20, x0, y0 + 20)]:
        L = np.hypot(bx - ax, by - ay); n = int(L // (dash + gap)) + 1
        for i in range(n):
            s0 = i * (dash + gap) / L; s1 = min(1, (i * (dash + gap) + dash) / L)
            d.line([(ax + (bx - ax) * s0, ay + (by - ay) * s0), (ax + (bx - ax) * s1, ay + (by - ay) * s1)], fill=col, width=width)


def poly_len(pts):
    return sum(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def poly_at(pts, u):
    L = poly_len(pts); target = u * L; acc = 0
    for i in range(len(pts) - 1):
        seg = np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        if acc + seg >= target or i == len(pts) - 2:
            f = 0 if seg == 0 else (target - acc) / seg
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f), i
        acc += seg
    return pts[-1], len(pts) - 2


def wb_arrow(d, pts, k, col, width=5, head=True, packet_t=None):
    """draws polyline progressively (k 0..1) with arrowhead; optional moving packet dot"""
    if k <= 0.01: return
    end, idx = poly_at(pts, clamp(k))
    path = pts[:idx + 1] + [end]
    d.line(path, fill=col, width=width, joint='curve')
    if head and k > 0.85:
        (px, py) = path[-2] if len(path) >= 2 else pts[0]
        ang = np.arctan2(end[1] - py, end[0] - px)
        L = 18
        p1 = (end[0] - L * np.cos(ang - 0.45), end[1] - L * np.sin(ang - 0.45))
        p2 = (end[0] - L * np.cos(ang + 0.45), end[1] - L * np.sin(ang + 0.45))
        d.polygon([end, p1, p2], fill=col)
    if packet_t is not None and k >= 1:
        (qx, qy), _ = poly_at(pts, packet_t % 1)
        d.ellipse([qx - 10, qy - 10, qx + 10, qy + 10], fill=col)


def wb_header(img, tag, title, k=1.0, x=52, y=40):
    if k <= 0.02: return
    d = ImageDraw.Draw(img)
    a = int(255 * clamp(k))
    f = inter(21, 'ExtraBold'); tw = f.getlength(tag)
    d.rounded_rectangle([x, y, x + tw + 30, y + 40], 8, fill=(239, 246, 255, a), outline=(147, 197, 253, a), width=2)
    d.text((x + 15, y + 8), tag, font=f, fill=(37, 99, 235, a))
    s = 56; ft = inter(s, 'Black')
    while ft.getlength(title) > img.size[0] - 2 * x and s > 34: s -= 2; ft = inter(s, 'Black')
    d.text((x, y + 56), title, font=ft, fill=INKD + (a,))


def wb_caption(words, active, spk, size=62, maxw=960):
    f = inter(size, 'Black'); sp = int(size * 0.28)
    lines, cur, cw = [], [], 0
    for i, wd in enumerate(words):
        ww = f.getlength(wd)
        if cur and cw + sp + ww > maxw - 60: lines.append(cur); cur, cw = [], 0
        cur.append((i, wd, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    lh = int(size * 1.22)
    bw = int(max(sum(x[2] for x in l) + sp * (len(l) - 1) for l in lines)) + 64
    bh = lh * len(lines) + 34
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], 18, fill=INKD + (240,))
    col = SPK_COL[spk]
    for li, l in enumerate(lines):
        lw = sum(x[2] for x in l) + sp * (len(l) - 1)
        x = (bw - lw) / 2; y = 17 + li * lh
        for i, wd, ww in l:
            if i == active:
                l0, t0, r0, b0 = f.getbbox(wd)
                d.rounded_rectangle([x - 10, y + t0 - 8, x + ww + 10, y + b0 + 8], 10, fill=col + (255,))
            d.text((x, y), wd, font=f, fill=(255, 255, 255, 255))
            x += ww + sp
    return to_np(shadowed(img, 14, (0, 8), 0.35, 30))


def wb_avatar_ring(frame_rgb, cx, cy, r, col):
    """circular crop helper: returns RGBA patch (2r x 2r) of frame_rgb center crop with colored ring"""
    hh, ww = frame_rgb.shape[:2]
    sq = Image.fromarray(frame_rgb).resize((2 * r, 2 * r), Image.BILINEAR).convert('RGBA')
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    sq.putalpha(m)
    ImageDraw.Draw(sq).ellipse([2, 2, 2 * r - 3, 2 * r - 3], outline=col + (255,), width=6)
    return to_np(shadowed(sq, 12, (0, 8), 0.3, 24))


# =============================================================== RETRO 8-bit
PIX = {'.': None, 'H': (60, 40, 30), 'S': (252, 200, 160), 'E': (20, 20, 30), 'M': (190, 90, 80), 'P': (239, 68, 68),
       'V': (124, 58, 237), 'B': (37, 99, 235), 'K': (30, 30, 40), 'A': (148, 163, 184), 'G': (100, 116, 139),
       'C': (34, 211, 238), 'D': (15, 23, 42), 'L': (203, 213, 225), 'Y': (250, 204, 21), 'W': (255, 255, 255),
       'N': (20, 83, 45), 'R': (34, 197, 94), 'T': (134, 239, 172), 'O': (249, 115, 22), 'U': (254, 215, 170)}
SPR_DEV = ["....HHHH....", "...HHHHHH...", "..PHSSSSHP..", "..PSESSESP..", "..PSSSSSSP..", "...SSMMSS...",
           "....SSSS....", "..VVVVVVVV..", ".VVVVVVVVVV.", ".SVVVVVVVVS.", "..VVVVVVVV..", "..BB....BB..",
           "..BB....BB..", ".KKK....KKK."]
SPR_BOT = [".....A......", ".....Y......", "...GGGGGG...", "..GCCCCCCG..", "..GCDCCDCG..", "..GGGGGGGG..",
           "...GGGGGG...", "..LLLLLLLL..", ".LLLYLLYLLL.", ".LLLLLLLLLL.", "..LLLLLLLL..", "..GG....GG..",
           "..GG....GG..", ".DDD....DDD."]
SPR_BUG = ["............", "...A....A...", "....A..A....", "...DDDDDD...", "..DWDDDDWD..", "..DDDDDDDD..",
           ".NRRRRRRRRN.", "..RRRTTRRR..", ".NRRRTTRRRN.", "..RRRTTRRR..", ".NRRRRRRRRN.", "...RRRRRR...",
           "............", "............"]
SPR_COFFEE = ["............", "...W..W.....", "....W..W....", "..UUUUUUU...", "..OOOOOOOOO.", "..OEOOOEOO.O",
              "..OOOOOOOO.O", "..OOMMMOOOO.", "..OOOOOOOO..", "...OOOOOO...", "...OO..OO...", "...OO..OO...",
              "..KKK..KKK..", "............"]


@lru_cache(maxsize=32)
def sprite(name, scale=7, step=0, flip=False):
    rows = {'dev': SPR_DEV, 'bot': SPR_BOT, 'bug': SPR_BUG, 'coffee': SPR_COFFEE}[name]
    rows = list(rows)
    if step == 1:   # walking: legs alternate
        rows[-2] = rows[-2].replace('..BB....BB..', '...BB..BB...').replace('..GG....GG..', '...GG..GG...').replace('...OO..OO...', '..OO....OO..')
        rows[-1] = rows[-1].replace('.KKK....KKK.', '..KKK..KKK..').replace('.DDD....DDD.', '..DDD..DDD..').replace('..KKK..KKK..', '.KKK....KKK.')
    h, w = len(rows), len(rows[0])
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = img.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if PIX.get(c): px[x, y] = PIX[c] + (255,)
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img.resize((w * scale, h * scale), Image.NEAREST)


CLOUD = ["....WWW.....", "..WWWWWWW...", ".WWWWWWWWWW.", "WWWWWWWWWWWW", ".LLLLLLLLLL."]


@lru_cache(maxsize=4)
def cloud(scale=10):
    rows = CLOUD; h, w = len(rows), len(rows[0])
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = img.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == 'W': px[x, y] = (255, 255, 255, 255)
            elif c == 'L': px[x, y] = (219, 234, 254, 255)
    return img.resize((w * scale, h * scale), Image.NEAREST)


@lru_cache(maxsize=2)
def retro_bg(w=1080, h=640):
    img = Image.new('RGB', (w, h)); d = ImageDraw.Draw(img)
    top, bot = np.array((59, 130, 246)), np.array((147, 197, 253))
    bands = 10; gy = h - 110
    for i in range(bands):
        c = tuple(int(v) for v in top + (bot - top) * i / (bands - 1))
        d.rectangle([0, i * gy / bands, w, (i + 1) * gy / bands + 1], fill=c)
    # grass
    d.rectangle([0, gy, w, gy + 22], fill=(34, 197, 94))
    for x in range(0, w, 16): d.rectangle([x, gy, x + 7, gy + 7], fill=(21, 128, 61))
    # bricks
    for r, y in enumerate(range(gy + 22, h, 22)):
        d.rectangle([0, y, w, y + 22], fill=(194, 65, 12))
        d.line([(0, y), (w, y)], fill=(124, 45, 18), width=3)
        off = 0 if r % 2 == 0 else 32
        for x in range(off, w, 64): d.line([(x, y), (x, y + 22)], fill=(124, 45, 18), width=3)
    return img


@lru_cache(maxsize=256)
def pixel_text(text, size=16, color=(15, 23, 42), scale=3):
    """crisp pixel text: render tiny without AA, upscale nearest"""
    f = ImageFont.truetype(bdcenv.MONO_B, size, index=bdcenv.MONO_B_INDEX)
    l, t, r, b = f.getbbox(text)
    img = Image.new('RGBA', (r - l + 2, b - t + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.fontmode = "1"
    d.text((1 - l, 1 - t), text, font=f, fill=color + (255,))
    return img.resize((img.size[0] * scale, img.size[1] * scale), Image.NEAREST)


def pixel_card(lines, k=1.0, pad=26, bg=(255, 253, 245), border=INKD, colors=None, size=14, scale=3, maxw=None):
    """RPG dialog card: cream bg, 4px dark border, pixel text lines. lines: list of str; colors per line"""
    colors = colors or [INKD] * len(lines)
    ims = [pixel_text(l, size, c, scale) for l, c in zip(lines, colors)]
    bw = max(i.size[0] for i in ims) + 2 * pad
    if maxw: bw = max(bw, maxw)
    bh = sum(i.size[1] for i in ims) + 2 * pad + 10 * (len(ims) - 1)
    img = Image.new('RGBA', (bw + 8, bh + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([8, 8, bw + 7, bh + 7], fill=INKD + (255,))                 # hard pixel drop shadow
    d.rectangle([0, 0, bw - 1, bh - 1], fill=bg + (255,), outline=border + (255,), width=4)
    y = pad
    for im in ims:
        img.alpha_composite(im, (int((bw - im.size[0]) / 2), y)); y += im.size[1] + 10
    if k < 0.999:
        s = max(0.05, k)
        img = img.resize((max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s))), Image.NEAREST)
    return img


def retro_scene(t, frame_i, w=1080, h=640, card=None, card_t0=0.0, cast=('dev', 'bot', 'bug'), extra=None):
    img = retro_bg(w, h).copy().convert('RGBA')
    c = cloud(10)
    for speed, off, y in ((0.8, 0, 70), (0.5, 580, 150), (0.65, 300, 40)):
        x = ((frame_i * speed + off) % (w + 260)) - 160
        img.alpha_composite(c, (int(x), y))
    gy = h - 110
    xs = [130 + np.sin(t * 1.15) * 65, 540 + np.cos(t * 1.0) * 80, 930 + np.sin(t * 1.2 + 1.5) * 60]
    vels = [np.cos(t * 1.15), -np.sin(t * 1.0), np.cos(t * 1.2 + 1.5)]
    for i, (nm, x, v) in enumerate(zip(cast, xs, vels)):
        step = (frame_i // 6 + i) % 2
        sp = sprite(nm, 10, step, v < 0)
        bob = -3 if step else 0
        img.alpha_composite(sp, (int(x - sp.size[0] / 2), int(gy - sp.size[1] + 4 + bob)))
    if extra: extra(img, t)
    if card:
        k = eob(clamp((t - card_t0) / 0.28), 1.4)
        if k > 0.02:
            cd = pixel_card(card['lines'], k, colors=card.get('colors'), size=card.get('size', 14), maxw=card.get('maxw'))
            img.alpha_composite(cd, (int(w / 2 - cd.size[0] / 2), int(card.get('y', 205) - cd.size[1] / 2)))
    return np.asarray(img.convert('RGB'))


def retro_seam(label, w=1080):
    """pixel seam bar between scene and speaker"""
    img = Image.new('RGBA', (w, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 55], fill=INKD + (255,))
    d.rectangle([0, 0, w, 5], fill=(250, 204, 21, 255))
    tx = pixel_text(label, 12, (250, 204, 21), 3)
    img.alpha_composite(tx, (int(w / 2 - tx.size[0] / 2), int(30 - tx.size[1] / 2)))
    return to_np(img)


def retro_karaoke(words, cur, spk, t_rel=None):
    """dark pixel box with 4px cream border; current word yellow block; past white; future dim. Tag P1/P2 above."""
    f = mono(44, True); fc = mono(50, True); sp = 22
    items = []
    for i, wd in enumerate(words):
        ff = fc if i == cur else f
        l, tt, r, b = ff.getbbox(wd)
        items.append((i, wd, ff, r - l + (24 if i == cur else 0)))
    maxw = 920
    lines, line, cw = [], [], 0
    for it in items:
        if line and cw + sp + it[3] > maxw - 60: lines.append(line); line, cw = [], 0
        line.append(it); cw += (sp if len(line) > 1 else 0) + it[3]
    if line: lines.append(line)
    lh = 74
    bw = int(max(sum(x[3] for x in l) + sp * (len(l) - 1) for l in lines)) + 64
    bh = lh * len(lines) + 30
    tag = 'P1 · PIOTREK' if spk == 'P' else 'P2 · KAJETAN'
    tcol = (34, 197, 94) if spk == 'P' else (249, 115, 22)
    ft = mono(22, True); tw = int(ft.getlength(tag)) + 28
    img = Image.new('RGBA', (max(bw, tw) + 8, bh + 52 + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    ox = (img.size[0] - 8 - bw) // 2
    d.rectangle([ox + 8, 52 + 8, ox + bw + 7, 52 + bh + 7], fill=(0, 0, 0, 160))
    d.rectangle([ox, 52, ox + bw - 1, 52 + bh - 1], fill=(15, 23, 42, 235), outline=(255, 253, 245, 255), width=4)
    tx0 = ox + 20
    d.rectangle([tx0, 8, tx0 + tw, 48], fill=tcol + (255,), outline=INKD + (255,), width=3)
    d.text((tx0 + 14, 14), tag, font=ft, fill=INKD + (255,))
    for li, l in enumerate(lines):
        lw = sum(x[3] for x in l) + sp * (len(l) - 1)
        x = ox + (bw - lw) / 2; y = 52 + 15 + li * lh
        for i, wd, ff, ww in l:
            if i == cur:
                d.rectangle([x, y + 2, x + ww, y + 64], fill=(253, 224, 71, 255), outline=INKD + (255,), width=3)
                d.text((x + 12, y + 6), wd, font=ff, fill=INKD + (255,))
            else:
                col = (255, 255, 255, 255) if i < cur else (255, 255, 255, 150)
                d.text((x, y + 10), wd, font=ff, fill=col)
            x += ww + sp
    return to_np(img)


def retro_curtain(t, ep, minutes, w=1080, h=640):
    """end CTA curtain on the top 1/3 (GAME OVER? NIE!)"""
    img = Image.new('RGBA', (w, h), (30, 27, 75, 255)); d = ImageDraw.Draw(img)
    for x in range(0, w, 40): d.line([(x, 0), (x, h)], fill=(49, 46, 129, 255), width=2)
    d.rectangle([0, h - 8, w, h], fill=(253, 224, 71, 255))
    blink = int(t * 3) % 2 == 0
    st = pixel_text('★ ★ ★', 14, (253, 224, 71), 3); img.alpha_composite(st, (int(w / 2 - st.size[0] / 2), 60))
    b = pixel_card(['GAME OVER? NIE!'], bg=(34, 197, 94), size=12, pad=14); img.alpha_composite(b, (int(w / 2 - b.size[0] / 2), 140))
    tt = pixel_text(f'BETTER DEV CLUB #{ep}', 18, (255, 255, 255), 3); img.alpha_composite(tt, (int(w / 2 - tt.size[0] / 2), 250))
    st2 = pixel_text(f'Pełna {minutes}-min rozmowa czeka na kanale', 9, (226, 232, 240), 3)
    img.alpha_composite(st2, (int(w / 2 - st2.size[0] / 2), 350))
    btn = pixel_card([f'▶ BETTER DEV CLUB #{ep} ↓'], bg=(253, 224, 71) if blink else (249, 115, 22), size=12, pad=16)
    img.alpha_composite(btn, (int(w / 2 - btn.size[0] / 2), 440))
    return np.asarray(img.convert('RGB'))
