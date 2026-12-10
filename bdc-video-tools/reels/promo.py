"""#45 promo overlays: intro cover (first ~0.7 s, readable in IG/TikTok 3:4 grid crop), mid CTA (follow + podcast on YouTube),
and the end card (follow on YouTube / betterdevclub.pl). Brand assets: brand/bdc-logo-backgroundless.png, kajetan.jpg, piotrek.jpg."""
from PIL import Image, ImageDraw
import numpy as np, cv2
from functools import lru_cache
from gfx import (W, H, WHITE, INK, YELLOW, RED, inter, render_title_block, render_pill, to_np, shadowed, alpha_paste,
                 eo, eob, eio, clamp, ramp)
import styles as ST

import bdcenv
BR = str(bdcenv.BRAND)   # repo img/: bdc-logo-backgroundless.png, kajetan.jpg, piotrek.jpg
BLUE = (37, 99, 235)
YT_RED = (220, 38, 38)


@lru_cache(maxsize=8)
def logo(size, color=None):
    im = Image.open(f'{BR}/bdc-logo-backgroundless.png').convert('RGBA')
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    if color:
        a = im.split()[3]; im = Image.new('RGBA', im.size, color + (255,)); im.putalpha(a)
    return im


# ------------------------------------------------------------------ intro cover
@lru_cache(maxsize=4)
def cover_patch(lines, styles, ep):
    tb = to_np(render_title_block(list(lines), 104, list(styles), maxw=1000))
    kick = to_np(render_pill(f"BETTER DEV CLUB #{ep}", 34, INK, WHITE, YELLOW))
    return tb, kick


def draw_intro(out, to, cover, ep, d_full=0.5, d_out=0.2):
    """cover look from frame 0: dimmed middle band + big title block centred at y=980; then shrinks away"""
    if not cover or to >= d_full + d_out: return 0.0
    lines, styles = cover
    tb, kick = cover_patch(tuple(lines.split('|')), tuple(styles.split(',')), ep)
    u = clamp((to - d_full) / d_out)              # 0 = full cover, 1 = gone
    dimk = 0.82 + 0.18 * eio(u)
    if dimk < 0.999:
        band = out[640:1300].astype(np.float32); out[640:1300] = (band * dimk).astype(np.uint8)
    s = 1.0 - 0.35 * eio(u); op = 1.0 - eio(u)
    if op <= 0.02: return 0.0
    tbs = cv2.resize(tb, (max(1, int(tb.shape[1] * s)), max(1, int(tb.shape[0] * s)))) if s < 0.999 else tb
    alpha_paste(out, tbs, 540, 980, op)
    alpha_paste(out, kick, 540, 980 - tb.shape[0] * s / 2 - 30, op)
    return op


# ------------------------------------------------------------------ mid CTA (follow + podcast on YouTube)
def _check(d, x, y, s, col):
    d.line([(x, y + s * 0.5), (x + s * 0.38, y + s * 0.85), (x + s, y + s * 0.1)], fill=col, width=max(3, int(s * 0.2)))


MID_W, MID_H = 960, 128


@lru_cache(maxsize=4)
def mid_card(state):
    w, h = MID_W, MID_H
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=(255, 255, 255, 255), outline=BLUE + (255,), width=4)
    lg = logo(92); img.alpha_composite(lg, (22, int((h - lg.size[1]) / 2)))
    d.text((134, 18), "Better Dev Club", font=inter(42, 'Black'), fill=ST.INKD + (255,))
    d.text((134, 74), "podcast · pełne odcinki na YouTube", font=inter(26, 'SemiBold'), fill=(71, 85, 105, 255))
    bx0, by0, bx1, by1 = w - 262, 26, w - 22, h - 26
    if state == 0:
        d.rounded_rectangle([bx0, by0, bx1, by1], 22, fill=YT_RED + (255,))
        f = inter(38, 'Black'); l, t, r, b = f.getbbox("Obserwuj")
        d.text(((bx0 + bx1) / 2 - (r + l) / 2, (by0 + by1) / 2 - (b + t) / 2), "Obserwuj", font=f, fill=(255, 255, 255, 255))
    else:
        d.rounded_rectangle([bx0, by0, bx1, by1], 22, fill=(226, 232, 240, 255))
        f = inter(31, 'Black'); l, t, r, b = f.getbbox("Obserwujesz")
        _check(d, bx0 + 16, (by0 + by1) / 2 - 13, 26, (22, 163, 74))
        d.text((bx0 + 50 + (bx1 - bx0 - 56) / 2 - (r + l) / 2, (by0 + by1) / 2 - (b + t) / 2), "Obserwujesz", font=f, fill=ST.INKD + (255,))
    return to_np(shadowed(img, 16, (0, 10), 0.35, 30))


@lru_cache(maxsize=1)
def cursor():
    img = Image.new('RGBA', (80, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    x, y = 8, 6
    d.polygon([(x, y), (x, y + 70), (x + 19, y + 53), (x + 33, y + 82), (x + 46, y + 76), (x + 32, y + 48), (x + 56, y + 48)],
              fill=WHITE, outline=INK)
    return to_np(img)


def draw_mid(out, to, t0, y=850, dur=3.0):
    if t0 is None or not (t0 <= to < t0 + dur): return
    lt = to - t0
    kin = eo(clamp(lt / 0.35)); kout = eio(clamp((lt - (dur - 0.3)) / 0.3))
    x = 540 + (1 - kin) * 700 + kout * 700
    state = 1 if lt > 1.45 else 0
    p = mid_card(state)
    s = 0.94 if 1.38 < lt < 1.52 else 1.0
    if s < 1: p = cv2.resize(p, (int(p.shape[1] * s), int(p.shape[0] * s)))
    alpha_paste(out, p, x, y)
    if 0.7 < lt < 2.0:
        k = eo(clamp((lt - 0.7) / 0.6))
        cx = 1010 - 110 * k; cy = y + 130 - 120 * k
        alpha_paste(out, cursor(), cx + 30, cy + 40, 1.0 if lt < 1.8 else (2.0 - lt) / 0.2)


def mid_sfx(t0):
    return [('whoosh', t0 - 0.1, -20), ('tick', t0 + 1.4, -14), ('ding', t0 + 1.45, -18), ('whoosh2', t0 + 2.7, -24)]


# ------------------------------------------------------------------ end card
@lru_cache(maxsize=4)
def photo_circle(path, r, ring, crop):
    im = Image.open(path).convert('RGB')
    x0, y0, x1, y1 = crop
    im = im.crop((x0, y0, x1, y1)).resize((2 * r, 2 * r), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255); im.putalpha(m)
    out = Image.new('RGBA', (2 * r + 16, 2 * r + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse([0, 0, 2 * r + 15, 2 * r + 15], fill=ring + (255,))
    out.alpha_composite(im, (8, 8))
    return to_np(shadowed(out, 14, (0, 10), 0.3, 30))


def pill_np(text, size, bg, fg, padx=34, pady=16, outline=None, weight='Black'):
    f = inter(size, weight); l, t, r, b = f.getbbox(text)
    img = Image.new('RGBA', (r - l + 2 * padx, b - t + 2 * pady), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], img.size[1] // 2, fill=bg + (255,),
                        outline=(outline + (255,)) if outline else None, width=4 if outline else 0)
    d.text((padx - l, pady - t), text, font=f, fill=fg + (255,))
    return to_np(shadowed(img, 12, (0, 8), 0.25, 26))


@lru_cache(maxsize=2)
def yt_button(state):
    txt = "SUBSKRYBUJ NA YOUTUBE" if state == 0 else "SUBSKRYBUJESZ"
    f = inter(50, 'Black'); l, t, r, b = f.getbbox(txt)
    w, h = 860, b - t + 70
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if state == 0:
        d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=YT_RED + (255,))
        cx, cy = 80, h / 2
        d.polygon([(cx - 20, cy - 28), (cx - 20, cy + 28), (cx + 30, cy)], fill=WHITE)
        d.text((140 - l + (w - 160 - (r - l)) / 2, 35 - t), txt, font=f, fill=WHITE)
    else:
        d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=(30, 41, 59, 255))
        _check(d, 70, h / 2 - 26, 50, (74, 222, 128))
        d.text((140 - l + (w - 160 - (r - l)) / 2, 35 - t), txt, font=f, fill=WHITE)
    return to_np(shadowed(img, 16, (0, 12), 0.4, 34))


class EndCard:
    DUR = 3.8

    def __init__(self, ep, title):
        self.BG = np.asarray(ST.wb_background(W, H).convert('RGB')).copy()
        self.LOGO = to_np(logo(230))
        self.H1 = pill_np("To był tylko fragment rozmowy", 36, (239, 246, 255), BLUE, outline=(147, 197, 253), weight='ExtraBold')
        self.H2 = to_np(self._big("CAŁY ODCINEK", 100, ST.INKD))
        self.H3 = to_np(self._big("NA YOUTUBE", 100, YT_RED))
        self.K = photo_circle(f'{BR}/kajetan.jpg', 112, BLUE, (170, 0, 670, 500))
        self.P = photo_circle(f'{BR}/piotrek.jpg', 112, (234, 88, 12), (95, 0, 415, 320))
        self.NK = pill_np("Kajetan", 30, ST.INKD, (255, 255, 255), 24, 10)
        self.NP = pill_np("Piotrek", 30, ST.INKD, (255, 255, 255), 24, 10)
        self.U1 = pill_np("youtube.com/@betterdevclub", 40, (255, 255, 255), ST.INKD, outline=YT_RED)
        self.U2 = pill_np("betterdevclub.pl", 40, (255, 255, 255), ST.INKD, outline=BLUE)
        self.EPI = pill_np(f"#{ep} · {title}", 26, (241, 245, 249), (51, 65, 85), 26, 12, weight='Bold')

    @staticmethod
    def _big(text, size, col):
        f = inter(size, 'Black'); l, t, r, b = f.getbbox(text)
        img = Image.new('RGBA', (r - l + 20, b - t + 20), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((10 - l, 10 - t), text, font=f, fill=col + (255,))
        return img

    @staticmethod
    def put(out, p, x, y, k, op=1.0):
        if k <= 0.02: return
        if abs(k - 1) > 0.01: p = cv2.resize(p, (max(1, int(p.shape[1] * k)), max(1, int(p.shape[0] * k))))
        alpha_paste(out, p, x, y, op)

    def frame(self, t):
        out = self.BG.copy(); put = self.put
        put(out, self.LOGO, 520, 300, eob(ramp(t, 0.0, 0.35)))
        put(out, self.H1, 520, 480, eob(ramp(t, 0.15, 0.3)))
        put(out, self.H2, 520, 585, eob(ramp(t, 0.25, 0.3)))
        put(out, self.H3, 520, 695, eob(ramp(t, 0.35, 0.3)))
        bob = 6 * np.sin(t * 4)
        put(out, self.K, 360, 900 + bob, eob(ramp(t, 0.5, 0.35)))
        put(out, self.P, 680, 900 - bob, eob(ramp(t, 0.62, 0.35)))
        put(out, self.NK, 360, 1040, eob(ramp(t, 0.72, 0.3)))
        put(out, self.NP, 680, 1040, eob(ramp(t, 0.8, 0.3)))
        state = 1 if t > 2.05 else 0
        k = eob(ramp(t, 0.95, 0.35)) * (0.94 if 1.98 < t < 2.12 else 1.0) * (1 + 0.025 * np.sin(max(0, t - 1.3) * 7) if state == 0 else 1)
        put(out, yt_button(state), 520, 1175, k)
        put(out, self.U1, 520, 1312, eob(ramp(t, 1.15, 0.3)))
        put(out, self.U2, 520, 1403, eob(ramp(t, 1.35, 0.3)))
        put(out, self.EPI, 520, 1490, eob(ramp(t, 1.55, 0.3)))
        if 1.2 < t < 2.6:
            kk = eo(clamp((t - 1.2) / 0.7))
            cx = 980 - 250 * kk; cy = 1330 - 160 * kk
            alpha_paste(out, cursor(), cx + 30, cy + 40, 1.0 if t < 2.4 else (2.6 - t) / 0.2)
        return out

    SFX = [('whoosh', 0.0, -14), ('pop', 0.05, -18), ('pop', 0.25, -18), ('pop', 0.35, -19), ('pop', 0.5, -20), ('pop', 0.62, -20),
           ('pop', 0.95, -17), ('tick', 1.15, -18), ('tick', 1.35, -18), ('tick', 2.0, -12), ('ding', 2.05, -16)]
