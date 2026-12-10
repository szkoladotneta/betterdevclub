"""Motion-graphics b-roll scenes (BDC #45). Each: f(t, dur, w, h, **kw) -> RGB uint8 (h, w, 3).
Generic illustrative UI only: no logos, no real outlets/products imitated."""
from PIL import Image, ImageDraw
import numpy as np
from functools import lru_cache
from gfx import (VIOLET, VIOLET_D, YELLOW, WHITE, INK, GREEN, RED, MUTED, font as mfont, inter, mono, render_emoji,
                 shadowed, eo, eob, eio, ramp, clamp)

BG0 = (11, 9, 22)
CARD = (22, 19, 40)
CARD2 = (30, 26, 54)
LINE = (52, 45, 90)
TEAL = (45, 212, 191)
PINK = (217, 70, 239)
ORANGE = (251, 146, 60)


@lru_cache(maxsize=4)
def background(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.zeros((h, w, 3), np.float32) + np.array(BG0, np.float32)
    for cx, cy, r, col, k in [(w * 0.78, h * 0.18, max(w, h) * 0.75, VIOLET_D, 0.55),
                              (w * 0.12, h * 0.85, max(w, h) * 0.7, (20, 90, 120), 0.35)]:
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        g = np.clip(1 - d, 0, 1) ** 2 * k
        img += g[..., None] * (np.array(col, np.float32) - img) * 0.9
    dots = ((x % 48 < 3) & (y % 48 < 3)).astype(np.float32) * 16
    img += dots[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def base(w, h):
    img = background(w, h).copy()
    return img, ImageDraw.Draw(img)


def card(d, box, r=34, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def chip(d, xy, text, f, bg, fg=WHITE, padx=18, pady=10, r=None):
    l, t, rr, b = f.getbbox(text)
    w, h = rr - l + 2 * padx, b - t + 2 * pady
    x, y = xy
    d.rounded_rectangle([x, y, x + w, y + h], r if r is not None else h // 2, fill=bg)
    d.text((x + padx - l, y + pady - t), text, font=f, fill=fg)
    return w, h


def ctext(d, cx, y, text, f, fill, stroke=0, sfill=INK):
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    d.text((cx - (r - l) / 2 - l, y - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return r - l, b - t


def paste_emoji(img, ch, cx, cy, size, scale=1.0):
    if scale <= 0.02: return
    e = render_emoji(ch, max(8, int(size * scale)))
    img.alpha_composite(e, (int(cx - e.size[0] / 2), int(cy - e.size[1] / 2)))


def badge(img, text, cx, cy, k, size=56, bg=YELLOW, fg=INK, emoji=None, rot=0):
    if k <= 0.02: return
    f = mfont(size, 'Black')
    l, t, r, b = f.getbbox(text)
    ew = int(size * 1.25) if emoji else 0
    bw, bh = r - l + 2 * int(size * 0.5) + ew, b - t + 2 * int(size * 0.32)
    lab = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
    ld.rounded_rectangle([0, 0, bw - 1, bh - 1], int(size * 0.3), fill=bg)
    ld.text((int(size * 0.5) + ew - l, int(size * 0.32) - t), text, font=f, fill=fg)
    if emoji: paste_emoji(lab, emoji, int(size * 0.5) + ew / 2 - 6, bh / 2, size * 1.0)
    if rot: lab = lab.rotate(rot, resample=Image.BICUBIC, expand=True)
    lab = shadowed(lab, 12, (0, 8), 0.5, 30)
    lab = lab.resize((max(1, int(lab.size[0] * k)), max(1, int(lab.size[1] * k))), Image.BILINEAR)
    img.alpha_composite(lab, (int(cx - lab.size[0] / 2), int(cy - lab.size[1] / 2)))


def finish(img, t, intro=0.16, push=0.012):
    a = np.asarray(img.convert('RGB'))
    s = 1.0 + 0.06 * (1 - eo(t / intro)) + push * t
    if s > 1.0005:
        import cv2
        h, w = a.shape[:2]
        M = np.array([[s, 0, w / 2 * (1 - s)], [0, s, h * 0.45 * (1 - s)]], np.float32)
        a = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return a


def fmt(n): return f"{int(n):,}".replace(',', ' ')


def stamp(img, text, cx, cy, t, t0, size=70, col=RED, rot=-8):
    """rubber stamp slam (outlined)"""
    if t < t0: return
    k = clamp((t - t0) / 0.18)
    s = 1.6 - 0.6 * eo(k)
    f = mfont(size, 'Black')
    l, tt, r, b = f.getbbox(text)
    bw, bh = r - l + 70, b - tt + 50
    lab = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
    a = int(255 * min(1, k * 1.5))
    ld.rounded_rectangle([4, 4, bw - 5, bh - 5], 18, outline=col + (a,), width=9, fill=(col[0] // 6, col[1] // 6, col[2] // 6, int(a * 0.75)))
    ld.text((35 - l, 25 - tt), text, font=f, fill=col + (a,))
    lab = lab.rotate(rot, resample=Image.BICUBIC, expand=True)
    lab = lab.resize((max(1, int(lab.size[0] * s)), max(1, int(lab.size[1] * s))), Image.BILINEAR)
    img.alpha_composite(lab, (int(cx - lab.size[0] / 2), int(cy - lab.size[1] / 2)))


# ================================================================== reel 1: AI i architektura
ARCH = [("API", 540, 300, VIOLET), ("Kolejka", 250, 520, TEAL), ("Serwis", 830, 520, PINK),
        ("Baza", 250, 740, ORANGE), ("Cache", 830, 740, (59, 130, 246))]
EDGES = [(0, 1), (0, 2), (1, 3), (2, 4), (1, 2)]


def s_aiarch(t, dur, w, h, pct_t=1.6):
    img, d = base(w, h)
    k = eo(t / 0.3); oy = int(40 * (1 - k))
    card(d, [60, 60 + oy, w - 60, 170 + oy], r=50, fill=(245, 244, 250), outline=(245, 244, 250))
    q = "Zaproponuj architekturę systemu"
    n = int(len(q) * clamp(t / 0.8))
    paste_emoji(img, '🤖', 120, 115 + oy, 60)
    d.text((170, 92 + oy), q[:n] + ('|' if n < len(q) and (t * 3) % 1 < 0.5 else ''), font=inter(40, 'SemiBold'), fill=INK)
    sc = h / 960
    for i, j in EDGES:
        ke = eio(clamp((t - 0.9 - 0.12 * i) / 0.4))
        if ke <= 0: continue
        x0, y0 = ARCH[i][1], ARCH[i][2] * sc; x1, y1 = ARCH[j][1], ARCH[j][2] * sc
        d.line([(x0, y0), (x0 + (x1 - x0) * ke, y0 + (y1 - y0) * ke)], fill=(120, 110, 180), width=6)
    for i, (lab, x, y, col) in enumerate(ARCH):
        kk = eob(ramp(t, 0.8 + 0.15 * i, 0.3))
        if kk <= 0.02: continue
        bw, bh = 260 * kk, 110 * kk; y *= sc
        d.rounded_rectangle([x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2], 24 * kk, fill=CARD2, outline=col, width=5)
        if kk > 0.6: ctext(d, x, y - 24, lab, mfont(42, 'Black'), WHITE)
    badge(img, "99%", w - 170, 230 * sc, eob(ramp(t, pct_t, 0.3)) * 1.1, 96, YELLOW, INK, rot=-6)
    return finish(img, t)


DOTS = [("wymagania", 200, 260), ("domena", 820, 220), ("dane", 300, 660), ("klient", 860, 640), ("firma", 560, 450)]


def s_dots(t, dur, w, h):
    img, d = base(w, h)
    sc = h / 960
    ctext(d, w / 2, 110, "AI ŁĄCZY KROPKI", mfont(64, 'Black'), WHITE)
    order = [0, 4, 1, 3, 2, 0]
    for k in range(len(order) - 1):
        kl = eio(clamp((t - 0.6 - k * 0.3) / 0.3))
        if kl <= 0: continue
        a, b = DOTS[order[k]], DOTS[order[k + 1]]
        x0, y0, x1, y1 = a[1], a[2] * sc, b[1], b[2] * sc
        d.line([(x0, y0), (x0 + (x1 - x0) * kl, y0 + (y1 - y0) * kl)], fill=YELLOW, width=8)
    for i, (lab, x, y) in enumerate(DOTS):
        kk = eob(ramp(t, 0.1 + 0.1 * i, 0.3))
        if kk <= 0.02: continue
        y *= sc; r = 30 * kk
        d.ellipse([x - r, y - r, x + r, y + r], fill=VIOLET, outline=WHITE, width=5)
        f = inter(38, 'Bold'); tw = f.getlength(lab)
        chip(d, (x - tw / 2 - 18, y + 42), lab, f, (38, 34, 60), WHITE, 18, 8)
    return finish(img, t)


FEED = ["wymagania", "dane", "informacje", "domena", "kontekst"]


def s_feed(t, dur, w, h, bulb_t=3.0):
    img, d = base(w, h)
    cx, cy = w / 2, h * 0.52
    pulse = 1 + 0.04 * np.sin(t * 8)
    R = 150 * pulse
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(49, 38, 99), outline=VIOLET, width=8)
    paste_emoji(img, '🤖', cx, cy, 170)
    for i in range(int(t / 0.28) + 2):
        lab = FEED[i % len(FEED)]
        t0 = 0.15 + i * 0.28
        k = clamp((t - t0) / 0.7)
        if k <= 0 or k >= 1: continue
        ang = i * 1.3
        sx, sy = cx + np.cos(ang) * 620, cy + np.sin(ang) * 520
        x = sx + (cx - sx) * eio(k); y = sy + (cy - sy) * eio(k)
        f = inter(36, 'Bold'); tw = f.getlength(lab)
        chip(d, (x - tw / 2 - 16, y - 24), lab, f, YELLOW if i % 2 else WHITE, INK, 16, 8)
    d.rectangle([0, 0, w, 190], fill=BG0 + (200,))
    ctext(d, w / 2, 110, "ZAWAL MODEL KONTEKSTEM", mfont(56, 'Black'), WHITE)
    if t > bulb_t:
        badge(img, "COŚ, CZEGO NIE ZAUWAŻYŁEŚ", w / 2, h - 110, eob(ramp(t, bulb_t, 0.3)), 46, YELLOW, INK, emoji='💡')
    return finish(img, t)


def s_info(t, dur, w, h, stamp1=1.2, stamp2=2.4):
    img, d = base(w, h)
    k = eo(t / 0.3); oy = int(40 * (1 - k))
    card(d, [70, 70 + oy, w - 70, 330 + oy])
    d.text((120, 105 + oy), "Wiedza architekta na starcie", font=inter(42, 'Bold'), fill=MUTED)
    kk = eio(clamp((t - 0.2) / 0.8)) * 0.16
    d.rounded_rectangle([120, 190 + oy, w - 120, 260 + oy], 35, fill=(40, 35, 70))
    d.rounded_rectangle([120, 190 + oy, 120 + (w - 240) * max(kk, 0.03), 260 + oy], 35, fill=RED)
    d.text((440, 200 + oy), "ZA MAŁO INFORMACJI", font=mfont(40, 'Black'), fill=(252, 165, 165))
    stamp(img, "NIEDOWOŻONE", w / 2, 440 + oy, t, stamp1, 68, RED, -6)
    stamp(img, "CIĘŻKIE W UTRZYMANIU", w / 2, 610 + oy, t, stamp2, 56, ORANGE, 4)
    return finish(img, t)


# ================================================================== reel 2: infra i koszty
LAYERS = [("TWOJA APLIKACJA", VIOLET, '🧑‍💻'), ("BAZA DANYCH", ORANGE, '🗄️'), ("SIEĆ · DNS", TEAL, '🌐'),
          ("CHMURA / ON-PREM", (59, 130, 246), '☁️')]


def s_layers(t, dur, w, h):
    img, d = base(w, h)
    sc = h / 960
    ctext(d, w / 2, 105, "CO JEST POD SPODEM?", mfont(60, 'Black'), WHITE)
    for i, (lab, col, em) in enumerate(LAYERS):
        k = eo((t - 0.15 - i * 0.3) / 0.35)
        if k <= 0: continue
        y = (215 + i * 170) * sc + (1 - k) * 80
        x0, x1 = 110 + i * 25, w - 110 - i * 25
        d.rounded_rectangle([x0, y, x1, y + 140 * sc], 30, fill=CARD2, outline=col, width=6)
        paste_emoji(img, em, x0 + 80, y + 70 * sc, 76)
        d.text((x0 + 150, y + 70 * sc - 30), lab, font=mfont(52, 'Black'), fill=WHITE)
    return finish(img, t)


def s_leak(t, dur, w, h, ram_t=0.2, money_t=2.0, cross_t=None):
    img, d = base(w, h)
    sc = h / 960
    for i, (lab, x) in enumerate([("RAM", 290), ("CPU", 790)]):
        k = eob(ramp(t, ram_t + 0.25 * i, 0.3))
        if k <= 0.02: continue
        bw = 330 * k
        d.rounded_rectangle([x - bw / 2, 90 * sc, x + bw / 2, 90 * sc + 150 * k], 26, fill=CARD2, outline=LINE, width=4)
        if k > 0.6: ctext(d, x, 90 * sc + 40, lab, mfont(72, 'Black'), MUTED)
        ct = cross_t if cross_t is not None else ram_t + 0.9
        if t > ct + 0.25 * i:
            kx = clamp((t - ct - 0.25 * i) / 0.25)
            d.line([(x - 150, 90 * sc + 10), (x - 150 + 300 * kx, 90 * sc + 140)], fill=RED, width=12)
    if t > money_t:
        k = eo((t - money_t) / 0.3)
        y0 = 420 * sc
        d.rounded_rectangle([200, y0, w - 200, y0 + 220], 40, fill=(49, 38, 99), outline=VIOLET, width=6)
        ctext(d, w / 2, y0 + 30, "aplikacja", inter(44, 'Bold'), WHITE)
        paste_emoji(img, '📦', w / 2, y0 + 140, 90)
        for i in range(7):
            tt = (t - money_t - i * 0.25) % 1.6
            if t - money_t < i * 0.25: continue
            x = w / 2 + (i - 3) * 95; y = y0 + 220 + tt * 260
            paste_emoji(img, '💸', x, y, 80, max(0.05, 1 - tt / 1.6))
    return finish(img, t)


def s_tier(t, dur, w, h, scale_t=1.6):
    img, d = base(w, h)
    k = eo(t / 0.3); oy = int(40 * (1 - k))
    card(d, [60, 60 + oy, w - 60, 470 + oy])
    d.text((100, 90 + oy), "Schemat bazy", font=inter(40, 'Bold'), fill=MUTED)
    rng = np.random.default_rng(3)
    for i in range(6):
        x = 110 + (i % 3) * 300 + rng.uniform(-20, 20); y = 170 + oy + (i // 3) * 140 + rng.uniform(-15, 15)
        d.rounded_rectangle([x, y, x + 240, y + 100], 14, fill=CARD2, outline=(252, 165, 165), width=3)
        for r in range(3): d.line([(x + 15, y + 25 + r * 25), (x + 200 - r * 40, y + 25 + r * 25)], fill=(110, 100, 150), width=6)
    for i in range(5):
        a = (110 + rng.uniform(0, 800), 220 + oy + rng.uniform(0, 160)); b = (110 + rng.uniform(0, 800), 220 + oy + rng.uniform(0, 160))
        d.line([a, b], fill=(239, 68, 68), width=3)
    paste_emoji(img, '🍝', w - 140, 120 + oy, 90)
    tiers = ["S", "M", "L", "XL"]
    kk = clamp((t - scale_t) / 1.4)
    cur = int(kk * 3.999)
    y0 = 560
    d.text((100, y0), "Rozmiar serwera bazy", font=inter(40, 'Bold'), fill=MUTED)
    for i, tr in enumerate(tiers):
        x = 100 + i * 225
        on = i <= cur and t > scale_t
        d.rounded_rectangle([x, y0 + 70, x + 200, y0 + 200], 24, fill=RED if on and i == cur else (CARD2 if not on else (90, 40, 50)),
                            outline=LINE, width=3)
        ctext(d, x + 100, y0 + 105, tr, mfont(60, 'Black'), WHITE)
    if t > scale_t + 0.3:
        badge(img, "SKALUJ W GÓRĘ", w / 2, y0 + 300, eob(ramp(t, scale_t + 0.3, 0.3)), 50, YELLOW, INK, emoji='📈')
    return finish(img, t)


def s_bill(t, dur, w, h, small_t=0.0, big_t=99, week_t=99):
    img, d = base(w, h)
    top = 230 if h > 1200 else 110
    base_y = h * 0.66 if h > 1200 else h * 0.92
    maxh = h * 0.30 if h > 1200 else h * 0.55
    ctext(d, w / 2, top, "RACHUNEK ZA CHMURĘ", mfont(64, 'Black'), WHITE)
    if t < big_t:
        for i, (v, col) in enumerate([(20, TEAL), (30, ORANGE)]):
            x = 300 + i * 480
            bh = maxh * 0.55 * (v / 30) * eio(clamp((t - small_t - 0.1 * i) / 0.6))
            d.rounded_rectangle([x - 110, base_y - bh, x + 110, base_y], 24, fill=col)
            ctext(d, x, base_y - bh - 100, f"{v} $", mfont(80, 'Black'), WHITE)
        paste_emoji(img, '🤷', w / 2, base_y - maxh * 0.45, 130, eob(ramp(t, small_t + 0.8, 0.3)))
    else:
        for i, (v, col) in enumerate([(300, TEAL), (500, RED)]):
            x = 300 + i * 480
            kk = eio(clamp((t - big_t - 0.15 * i) / 0.7))
            bh = maxh * (v / 500) * kk
            d.rounded_rectangle([x - 120, base_y - bh, x + 120, base_y], 26, fill=col)
            ctext(d, x, base_y - bh - 110, f"{fmt(v * kk)} $", mfont(84, 'Black'), WHITE, 6)
        if t > week_t:
            badge(img, "TYGODNIOWO", w / 2, top + 150, eob(ramp(t, week_t, 0.3)) * 1.05, 64, YELLOW, INK, emoji='📅', rot=-3)
    return finish(img, t)


def s_ticket(t, dur, w, h):
    img, d = base(w, h)
    k = eo(t / 0.35); oy = int(80 * (1 - k))
    card(d, [80, 140 + oy, w - 80, 760 + oy], fill=(246, 244, 250), outline=(246, 244, 250))
    chip(d, (130, 190 + oy), "NOWY PROJEKT", inter(32, 'Bold'), RED, WHITE, 18, 10)
    d.text((130, 280 + oy), "Optymalizacja bazy", font=mfont(66, 'Black'), fill=INK)
    d.text((130, 370 + oy), "bo trochę za dużo kosztuje…", font=inter(40, 'SemiBold'), fill=(100, 92, 140))
    for i, (lab, v) in enumerate([("Priorytet", "WYSOKI"), ("Powód", "koszty bazy"), ("Termin", "na wczoraj")]):
        y = 470 + oy + i * 85
        d.text((130, y), lab, font=inter(38, 'Bold'), fill=(120, 112, 160))
        d.text((520, y), v, font=inter(40, 'ExtraBold'), fill=INK)
    paste_emoji(img, '🔥', w - 170, 230 + oy, 110, eob(ramp(t, 0.5, 0.3)))
    return finish(img, t)


# ================================================================== reel 3: architekt
def s_wrong(t, dur, w, h, times=(0.2, 0.6, 1.0, 1.4)):
    img, d = base(w, h)
    k = eo(t / 0.3); oy = int(40 * (1 - k))
    card(d, [60, 60 + oy, w - 60, 900 + oy])
    d.text((110, 95 + oy), "Review architekta", font=inter(46, 'ExtraBold'), fill=WHITE)
    items = ["Struktura projektu", "Komunikacja serwisów", "Model danych", "Wdrożenia"]
    for i, (it, tt) in enumerate(zip(items, times)):
        y = 200 + oy + i * 170
        d.rounded_rectangle([110, y, w - 110, y + 130], 24, fill=CARD2)
        d.text((150, y + 42), it, font=inter(44, 'Bold'), fill=WHITE)
        if t > tt:
            kk = eob(ramp(t, tt, 0.2))
            r = 46 * kk; cx, cy = w - 190, y + 65
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
            if kk > 0.5:
                q = 18 * kk
                d.line([(cx - q, cy - q), (cx + q, cy + q)], fill=WHITE, width=9)
                d.line([(cx - q, cy + q), (cx + q, cy - q)], fill=WHITE, width=9)
    stamp(img, "ŹLE", w / 2 - 40, 560 + oy, t, times[-1] + 0.4, 150, RED, -10)
    return finish(img, t)


def s_chat(t, dur, w, h, reply_t=1.6):
    img, d = base(w, h)
    k = eo(t / 0.3)
    f = inter(44, 'Bold')
    y0 = 150 + int(40 * (1 - k))
    msg = "To jak zrobić, żeby było dobrze?"
    tw = f.getlength(msg)
    d.rounded_rectangle([w - 110 - tw - 60, y0, w - 110, y0 + 120], 40, fill=VIOLET)
    d.text((w - 110 - tw - 30, y0 + 36), msg, font=f, fill=WHITE)
    d.text((w - 330, y0 + 135), "zespół", font=inter(32, 'SemiBold'), fill=MUTED)
    if t > reply_t - 0.6 and t < reply_t:
        for i in range(3):
            a = 0.5 + 0.5 * np.sin(t * 12 - i)
            d.ellipse([140 + i * 40, 420, 165 + i * 40, 445], fill=(int(150 + 100 * a),) * 3)
    if t >= reply_t:
        for j in range(3):
            tj = reply_t + j * 0.45
            if t < tj: break
            kk = eob(ramp(t, tj, 0.25)); yy = 360 + j * 160
            m2 = "To macie źle." if j < 2 else "Jak poprawicie, będzie super 👍"[:-2]
            tw2 = f.getlength(m2)
            bw = (tw2 + 60) * kk
            d.rounded_rectangle([110, yy, 110 + bw, yy + 120], 40, fill=(246, 244, 250))
            if kk > 0.8: d.text((140, yy + 36), m2, font=f, fill=INK)
        d.text((110, 840), "architekt", font=inter(32, 'SemiBold'), fill=MUTED)
        if t > reply_t + 1.0: paste_emoji(img, '👍', 900, 700, 120, eob(ramp(t, reply_t + 1.0, 0.3)))
    return finish(img, t)


def s_salary(t, dur, w, h, q_t=1.2):
    img, d = base(w, h)
    sc = h / 960
    ctext(d, w / 2, 110, "KTO ZARABIA NAJWIĘCEJ?", mfont(58, 'Black'), WHITE)
    roles = [("DEV", 0.55, TEAL, '🧑‍💻'), ("ARCHITEKT", 1.0, YELLOW, '🏛️')]
    for i, (lab, v, col, em) in enumerate(roles):
        x = 300 + i * 480
        kk = eio(clamp((t - 0.2 - 0.2 * i) / 0.8))
        bh = 520 * sc * v * kk
        base_y = 820 * sc
        d.rounded_rectangle([x - 130, base_y - bh, x + 130, base_y], 28, fill=col)
        ctext(d, x, base_y + 20, lab, mfont(48, 'Black'), WHITE)
        paste_emoji(img, em, x, base_y - bh - 70, 100, eob(ramp(t, 0.6 + 0.2 * i, 0.3)))
    if t > q_t:
        badge(img, "…A CO ON ROBI?", 560, 260 * sc, eob(ramp(t, q_t, 0.3)), 48, (38, 34, 60), WHITE, emoji='🤔', rot=4)
    return finish(img, t)


def s_vacation(t, dur, w, h, msg_t=0.4, stamp_t=99):
    img, d = base(w, h)
    k = eo(t / 0.3); oy = int(40 * (1 - k))
    card(d, [70, 60 + oy, w - 70, 400 + oy], fill=(246, 244, 250), outline=(246, 244, 250))
    d.text((120, 95 + oy), "Urlop · 2 tygodnie", font=inter(42, 'ExtraBold'), fill=INK)
    for i in range(14):
        x = 120 + (i % 7) * 120; y = 175 + oy + (i // 7) * 100
        on = i < int(14 * clamp((t - 0.2) / 0.8))
        d.rounded_rectangle([x, y, x + 100, y + 80], 14, fill=(34, 197, 94) if on else (220, 218, 230))
        if on: paste_emoji(img, '🏖️', x + 50, y + 40, 46)
    if t > msg_t + 0.6:
        kk = eob(ramp(t, msg_t + 0.6, 0.3))
        y0 = 470 + oy
        d.rounded_rectangle([110, y0, 110 + 860 * kk, y0 + 160], 40, fill=VIOLET)
        if kk > 0.8:
            d.text((150, y0 + 22), "Team leader", font=inter(32, 'Bold'), fill=(205, 190, 255))
            d.text((150, y0 + 72), "Kajetan, zastępujesz mnie 🙂"[:-2], font=inter(48, 'ExtraBold'), fill=WHITE)
    stamp(img, "NIGDY WIĘCEJ", w / 2, 740, t, stamp_t, 84, RED, -7)
    return finish(img, t)


def s_zero(t, dur, w, h, big="99%", top="AI vs ARCHITEKT", sub="lepsza architektura na start", col=YELLOW):
    img, d = base(w, h)
    cy = h * 0.40
    ctext(d, w / 2, cy - 420, top, mfont(62, 'Black'), WHITE)
    ctext(d, w / 2, cy - 340, sub, inter(44, 'SemiBold'), MUTED)
    k = clamp(t / 0.22)
    s = 2.2 - 1.2 * eo(k)
    f = mfont(max(10, int(330 * s)), 'Black')
    ctext(d, w / 2, cy - 180 * s, big, f, col, stroke=10, sfill=INK)
    if t < 0.6:
        r = 200 + 900 * eo(t / 0.6); a = int(200 * (1 - t / 0.6))
        d.ellipse([w / 2 - r, cy - r, w / 2 + r, cy + r], outline=col + (a,), width=10)
    paste_emoji(img, '🤖', w / 2 + 330, cy - 250, 150, eob(ramp(t, 0.35, 0.3)))
    return finish(img, t, intro=0.01, push=0.02)


SCENES = dict(aiarch=s_aiarch, dots=s_dots, feed=s_feed, info=s_info, layers=s_layers, leak=s_leak, tier=s_tier,
              bill=s_bill, ticket=s_ticket, wrong=s_wrong, chat=s_chat, salary=s_salary, vacation=s_vacation,
              zero=s_zero)
