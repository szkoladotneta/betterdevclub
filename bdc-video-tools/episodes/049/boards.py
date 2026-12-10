"""Whiteboard (bytebytego) boards: f(to, w, h) -> RGB. Times are absolute OUTPUT seconds (board persists across cuts)."""
from PIL import Image, ImageDraw
import numpy as np
from gfx import inter, eo, eob, eio, clamp, render_emoji
import styles as ST
from styles import wb_box, wb_arrow, wb_header, WB, INKD


def pop(to, t0, d=0.35):
    return eob(clamp((to - t0) / d), 1.3) if to >= t0 else 0.0


def draw(to, t0, d=0.6):
    return eio(clamp((to - t0) / d)) if to >= t0 else 0.0


def table_cols(img, d, to, cols, x0, y0, cw, idx_times, title='orders', ink=INKD):
    """generic DB table with columns; index chips pop on columns at idx_times"""
    w = cw * len(cols)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 250], 16, fill=(255, 255, 255), outline=ink, width=4)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 56], 16, fill=(254, 243, 199), outline=ink, width=4)
    d.text((x0 + 18, y0 + 10), title, font=inter(32, 'Black'), fill=(120, 53, 15))
    for i, c in enumerate(cols):
        x = x0 + i * cw
        if i: d.line([(x, y0 + 56), (x, y0 + 250)], fill=(203, 213, 225), width=2)
        f = inter(22, 'Bold'); tw = f.getlength(c)
        d.text((x + cw / 2 - tw / 2, y0 + 72), c, font=f, fill=ink)
        for r in range(3):
            d.rounded_rectangle([x + 16, y0 + 116 + r * 40, x + cw - 16 - (r * 13 % 30), y0 + 132 + r * 40], 6, fill=(226, 232, 240))
        if i < len(idx_times) and to >= idx_times[i]:
            k = pop(to, idx_times[i], 0.25)
            lab = Image.new('RGBA', (110, 48), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rounded_rectangle([0, 0, 109, 47], 12, fill=(219, 234, 254, 255), outline=(37, 99, 235, 255), width=3)
            ld.text((16, 8), "IDX", font=inter(28, 'Black'), fill=(30, 58, 138, 255))
            s = max(0.05, min(k, 1.1)); lab = lab.resize((max(1, int(110 * s)), max(1, int(48 * s))))
            img.alpha_composite(lab, (int(x + cw / 2 - lab.size[0] / 2), int(y0 + 250 + 40 - lab.size[1] / 2)))


def make_r1(T):
    """reel 1 board. T: absolute times: title, boxes, slow, q, pts, key, fail, bad (retort), b (phase B), idx (list), why, cta"""
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        phaseB = to >= T.get('b', 1e9)
        head = T.get("head", "Rekrutacja backendowca: punkt czy fail?") if not phaseB else "Pytanie kontrolne Piotrka"
        wb_header(img, f"SYSTEM DESIGN · BETTER DEV CLUB #45", head, clamp((to - (T['title'] if not phaseB else T['b'])) / 0.3), y=140)
        if not phaseB:
            draw_r1a(img, to, T)
        else:
            d = ImageDraw.Draw(img)
            cols = ['id', 'user_id', 'status', 'created', 'total', 'email']
            k = eo(clamp((to - T['b']) / 0.35))
            table_cols(img, d, to, cols, 60, 300 + (1 - k) * 40, 160, T['idx'])
            if to >= T['why']:
                kk = pop(to, T['why'])
                lab = Image.new('RGBA', (520, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
                ld.rounded_rectangle([0, 0, 519, 119], 22, fill=(254, 243, 199, 255), outline=(217, 119, 6, 255), width=5)
                ld.text((34, 18), "IDX × 6 = ?", font=inter(70, 'Black'), fill=(120, 53, 15, 255))
                lab = lab.rotate(-4, expand=True, resample=Image.BICUBIC)
                s = max(0.05, min(kk, 1.1)); lab = lab.resize((max(1, int(lab.size[0] * s)), max(1, int(lab.size[1] * s))))
                img.alpha_composite(lab, (int(540 - lab.size[0] / 2), int(690 - lab.size[1] / 2)))
        return np.asarray(img.convert('RGB'))
    return board


def draw_r1a(img, to, T):
    d = ImageDraw.Draw(img)
    y = 430
    bx = [(165, 'gray', 'Klient', ''), (540, 'blue', 'API', '/orders'), (915, 'amber', 'Baza', 'SQL')]
    for i, (cx, pal, tl, sb) in enumerate(bx):
        wb_box(d, img, cx, y, 250, 120, pop(to, T['boxes'] + 0.18 * i), pal, tl, sb, tsize=40)
    d = ImageDraw.Draw(img)
    slow = to >= T['slow']
    c1 = (37, 99, 235); c2 = (220, 38, 38) if slow else (37, 99, 235)
    pkt = (to * (0.65 if not slow else 0.22))
    wb_arrow(d, [(290, y), (412, y)], draw(to, T['boxes'] + 0.3, 0.4), c1, packet_t=pkt)
    wb_arrow(d, [(665, y), (787, y)], draw(to, T['boxes'] + 0.5, 0.4), c2, packet_t=pkt + 0.4)
    if slow:
        k = pop(to, T['slow'])
        if k > 0.05:
            lab = Image.new('RGBA', (260, 70), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rounded_rectangle([0, 0, 259, 69], 14, fill=(254, 226, 226, 255), outline=(220, 38, 38, 255), width=3)
            e = render_emoji('🐌', 46); lab.alpha_composite(e, (14, 12))
            ld.text((76, 12), "2,4 s", font=inter(40, 'Black'), fill=(127, 29, 29, 255))
            lab = lab.resize((max(1, int(260 * min(k, 1.1))), max(1, int(70 * min(k, 1.1)))))
            img.alpha_composite(lab, (int(727 - lab.size[0] / 2), int(y + 95 - lab.size[1] / 2)))
    if to >= T['q']:
        d = ImageDraw.Draw(img)
        wb_arrow(d, [(470, 610), (470, 495)], draw(to, T['q'] + 0.25, 0.35), (22, 163, 74))
        wb_box(d, img, 470, 660, 760, 120, pop(to, T['q']), 'green', '„Tylko pod obciążeniem?”', tag='KANDYDAT PYTA', tsize=40)
    if to >= T['pts']:
        k = pop(to, T['pts'])
        lab = Image.new('RGBA', (230, 100), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
        ld.rounded_rectangle([0, 0, 229, 99], 18, fill=(254, 243, 199, 255), outline=(217, 119, 6, 255), width=4)
        ld.text((24, 18), "+1 pkt?", font=inter(50, 'Black'), fill=(120, 53, 15, 255))
        lab = lab.rotate(-6, expand=True, resample=Image.BICUBIC)
        lab = lab.resize((max(1, int(lab.size[0] * min(k, 1.1))), max(1, int(lab.size[1] * min(k, 1.1)))))
        img.alpha_composite(lab, (int(950 - lab.size[0] / 2), int(660 - lab.size[1] / 2)))
    if to >= T.get('key', 1e9):
        d = ImageDraw.Draw(img)
        wb_box(d, img, 470, 835, 760, 110, pop(to, T['key']), 'red', '„dodać indeks”', tag='KLUCZ HR · JEDYNA POPRAWNA', dashed=True, tsize=40)
    import scenes
    if T.get('fail', 1e9) <= to < T.get('bad', 1e9):
        scenes.stamp(img, "FAIL", 900, 830, to, T['fail'], 80, (220, 38, 38), -10)
    if to >= T.get('bad', 1e9):
        d = ImageDraw.Draw(img)
        kx = clamp((to - T['bad']) / 0.3)
        d.line([(95, 835), (95 + 760 * kx, 835)], fill=(220, 38, 38), width=8)
        scenes.stamp(img, "ZŁY KLUCZ", 880, 830, to, T['bad'] + 0.15, 56, (234, 88, 12), -8)


# ================================================================== helpers for reels 2-7
def header(img, to, T, phases):
    """phases: list of (t0, title) — shows latest title"""
    title = phases[0][1]; t0 = phases[0][0]
    for t, ttl in phases:
        if to >= t: title, t0 = ttl, t
    wb_header(img, "SYSTEM DESIGN · BETTER DEV CLUB #45", title, clamp((to - t0) / 0.3), y=140)


def badge(img, text, cx, cy, k, pal='amber', size=56, rot=-5):
    if k <= 0.02: return
    fill, border, ink = WB[pal]
    f = inter(size, 'Black'); tw = f.getlength(text)
    lab = Image.new('RGBA', (int(tw + 60), int(size * 1.6)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
    ld.rounded_rectangle([0, 0, lab.size[0] - 1, lab.size[1] - 1], 18, fill=fill + (255,), outline=border + (255,), width=5)
    ld.text((30, size * 0.22), text, font=f, fill=ink + (255,))
    if rot: lab = lab.rotate(rot, expand=True, resample=Image.BICUBIC)
    s = max(0.05, min(k, 1.12)); lab = lab.resize((max(1, int(lab.size[0] * s)), max(1, int(lab.size[1] * s))))
    img.alpha_composite(lab, (int(cx - lab.size[0] / 2), int(cy - lab.size[1] / 2)))


def tile(img, ch, cx, cy, k, pal, size=150, dim=1.0, sub=None):
    if k <= 0.02: return
    fill, border, ink = WB[pal]
    if dim < 1:
        fill = tuple(int(255 - (255 - c) * dim) for c in fill); border = tuple(int(255 - (255 - c) * dim) for c in border)
        ink = tuple(int(255 - (255 - c) * dim) for c in ink)
    lab = Image.new('RGBA', (size, size), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
    ld.rounded_rectangle([0, 0, size - 1, size - 1], 24, fill=fill + (255,), outline=border + (255,), width=5)
    f = inter(int(size * 0.62), 'Black'); l, t, r, b = f.getbbox(ch)
    ld.text(((size - (r - l)) / 2 - l, (size - (b - t)) / 2 - t - (10 if sub else 0)), ch, font=f, fill=ink + (255,))
    if sub:
        fs = inter(int(size * 0.13), 'Bold'); sw = fs.getlength(sub)
        ld.text(((size - sw) / 2, size * 0.78), sub, font=fs, fill=border + (255,))
    s = max(0.05, min(k, 1.12)); lab = lab.resize((max(1, int(size * s)), max(1, int(size * s))))
    img.alpha_composite(lab, (int(cx - lab.size[0] / 2), int(cy - lab.size[1] / 2)))


def big_x(d, box, k, col=(220, 38, 38), width=12):
    if k <= 0: return
    x0, y0, x1, y1 = box
    k1 = clamp(k * 2); k2 = clamp(k * 2 - 1)
    d.line([(x0, y0), (x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1)], fill=col, width=width)
    if k2 > 0: d.line([(x1, y0), (x1 - (x1 - x0) * k2, y0 + (y1 - y0) * k2)], fill=col, width=width)


def fade_out(to, t, d=0.3):
    return 1.0 - clamp((to - t) / d)


# ================================================================== R2: SOLID / ISP
def make_r2(T):
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "Pytanie do seniora: SOLID?"), (T['b'], "ISP poza kodem")])
        if to < T['b']:
            # S O L I D tiles
            pals = ['blue', 'green', 'orange', 'amber', 'red']
            isp = to >= T['isp']
            for i, ch in enumerate("SOLID"):
                k = pop(to, T['solid'] + 0.09 * i)
                if isp and ch != 'I':
                    tile(img, ch, 130 + i * 205, 400, k, pals[i], 150, dim=0.25 + 0.75 * fade_out(to, T['isp'], 0.4))
                elif isp:
                    s = 1 + 0.25 * eo(clamp((to - T['isp']) / 0.4))
                    tile(img, ch, 130 + i * 205, 400, k * s, 'amber', 150)
                    if to > T['isp'] + 0.3:
                        badge(img, "Interface Segregation Principle", 540, 530, pop(to, T['isp'] + 0.3), 'amber', 34, rot=0)
                else:
                    tile(img, ch, 130 + i * 205, 400, k, pals[i], 150)
            if to >= T['senior']:
                badge(img, "SENIOR", 960, 300, pop(to, T['senior']), 'mint', 30, rot=6)
            if to >= T['p80']:
                d = ImageDraw.Draw(img)
                wb_box(d, img, 540, 610, 520, 100, pop(to, T['p80']), 'gray', 'IOrderService', tag='„TYPOWA ODPOWIEDŹ” · 80%', tsize=36)
                for j, (nm, x) in enumerate([('IOrderReader', 280), ('IOrderWriter', 800)]):
                    tt = T['p80'] + 0.6 + 0.25 * j
                    d = ImageDraw.Draw(img)
                    wb_arrow(d, [(540, 662), (540, 700), (x, 700), (x, 742)], draw(to, tt, 0.4), (100, 116, 139))
                    wb_box(d, img, x, 800, 400, 100, pop(to, tt + 0.3), 'blue', nm, tsize=34)
            if to >= T['bla']:
                badge(img, "bla, bla, bla…", 820, 905, pop(to, T['bla']), 'gray', 40, rot=-3)
            if to >= T['hate']:
                d = ImageDraw.Draw(img)
                big_x(d, (70, 560, 1010, 860), clamp((to - T['hate']) / 0.35))
        else:
            k = eo(clamp((to - T['b']) / 0.35))
            svc = [('Zamówienia', 190, 'blue'), ('Płatności', 540, 'green'), ('Wysyłka', 890, 'orange')]
            for i, (nm, x, pal) in enumerate(svc):
                d = ImageDraw.Draw(img)
                kk = pop(to, T['svc'] + 0.2 * i)
                wb_box(d, img, x, 440, 300, 130, kk, pal, nm, sub='mikroserwis', tsize=38)
                if to >= T['iface']:
                    ki = clamp((to - T['iface'] - 0.15 * i) / 0.3)
                    if ki > 0:
                        ST._dashed_rrect(d, [x - 165, 440 - 80, x + 165, 440 + 80], WB['amber'][1] + (int(255 * ki),), 4)
                        d.text((x - 70, 440 + 88), "interfejs", font=inter(28, 'Black'), fill=WB['amber'][2] + (int(255 * ki),))
            d = ImageDraw.Draw(img)
            wb_arrow(d, [(340, 440), (388, 440)], draw(to, T['svc'] + 0.6, 0.3), (22, 163, 74), packet_t=to * 0.6)
            wb_arrow(d, [(690, 440), (738, 440)], draw(to, T['svc'] + 0.8, 0.3), (22, 163, 74), packet_t=to * 0.6 + 0.5)
            if to >= T['code']:
                wb_box(d, img, 540, 690, 560, 110, pop(to, T['code']), 'gray', 'class / interface', tag='TO, CO ZWYKLE MYŚLIMY', tsize=36)
                d = ImageDraw.Draw(img)
                if to >= T['notcode']:
                    big_x(d, (275, 640, 805, 742), clamp((to - T['notcode']) / 0.3), width=9)
        return np.asarray(img.convert('RGB'))
    return board


# ================================================================== R3: zadanie domowe w czasach AI
def make_r3(T):
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "Zadanie domowe na rekrutacji"), (T['b'], "Zadanie domowe w 2026")])
        dimA = 1.0 if to < T['b'] else 0.45
        # phase A row (kiedyś)
        badge(img, "KIEDYŚ", 120, 300, pop(to, 0.2), 'green', 26, rot=0)
        rowA = [(185, 'Zadanie', 'do domu'), (540, 'Twój kod', 'w spokoju'), (895, 'Rozmowa', 'o Twoim kodzie')]
        for i, (x, t1, t2) in enumerate(rowA):
            tt = [0.3, T['kod'], T['talk']][i]
            k = pop(to, tt)
            if k > 0.02:
                lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                wb_box(ld, lay, x, 390, 300, 110, k, 'green', t1, t2, tsize=34)
                if dimA < 1:
                    a = lay.split()[3].point(lambda v: int(v * dimA)); lay.putalpha(a)
                img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        wb_arrow(d, [(335, 390), (387, 390)], draw(to, T['kod'], 0.3), (22, 163, 74) if dimA == 1 else (167, 210, 180))
        wb_arrow(d, [(690, 390), (742, 390)], draw(to, T['talk'], 0.3), (22, 163, 74) if dimA == 1 else (167, 210, 180))
        if to >= T['x']:
            big_x(d, (40, 330, 1045, 450), clamp((to - T['x']) / 0.35))
        if to >= T['b']:
            badge(img, "DZIŚ", 105, 520, pop(to, T['b']), 'red', 26, rot=0)
            d = ImageDraw.Draw(img)
            wb_box(d, img, 185, 600, 300, 100, pop(to, T['b'] + 0.1), 'gray', 'Zadanie', tsize=36)
            nodes = [(540, 600, 'AI #1', 'pisze kod', T['ai1']), (895, 600, 'AI #2', 'robi review', T['ai2']),
                     (895, 770, 'AI #3', 'sprawdza', T['ai3'])]
            prev = (335, 600)
            for i, (x, y, t1, t2, tt) in enumerate(nodes):
                if to >= tt:
                    d = ImageDraw.Draw(img)
                    if i < 2: wb_arrow(d, [(prev[0], 600), (x - 152, 600)], draw(to, tt - 0.1, 0.3), (124, 58, 237), packet_t=to * 0.7 + i * 0.3)
                    else: wb_arrow(d, [(895, 650), (895, 718)], draw(to, tt - 0.1, 0.3), (124, 58, 237), packet_t=to * 0.7)
                    wb_box(d, img, x, y, 300, 100, pop(to, tt), 'blue' if i != 1 else 'mint', t1, t2, tsize=36)
                prev = (x + 150, y)
            if to >= T['mine']:
                d = ImageDraw.Draw(img)
                wb_arrow(d, [(743, 770), (612, 770)], draw(to, T['mine'] - 0.1, 0.3), (124, 58, 237))
                wb_box(d, img, 470, 770, 280, 100, pop(to, T['mine']), 'amber', '„Twój” kod', 'przepisany', tsize=34)
        if to >= T.get('q', 1e9):
            badge(img, "?", 120, 770, pop(to, T['q']), 'amber', 80, rot=-6)
        return np.asarray(img.convert('RGB'))
    return board


# ================================================================== R4: 100 CV, przejrzeliśmy 30
def cv_icon(d, x, y, col, w=54, h=38, alpha=255):
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=(255, 255, 255, alpha), outline=col + (alpha,), width=3)
    d.ellipse([x + 7, y + 8, x + 19, y + 20], fill=col + (alpha,))
    d.line([(x + 24, y + 11), (x + w - 8, y + 11)], fill=col + (alpha,), width=3)
    d.line([(x + 24, y + 20), (x + w - 16, y + 20)], fill=col + (alpha,), width=3)
    d.line([(x + 8, y + 30), (x + w - 10, y + 30)], fill=col + (alpha,), width=3)


def make_r4(T):
    rng = np.random.default_rng(49)
    land = rng.random(100) < 0.16
    vx = rng.uniform(-260, 260, 100); vy = rng.uniform(-900, -600, 100)
    picked = set(rng.choice(30, 6, replace=False).tolist())
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "100 osób na jedno miejsce?"), (T['real'], "Jak naprawdę czyta się CV")])
        gx, gy, cw, ch = 50, 330, 70, 50
        toss = to >= T['toss'] and to < T['real']
        desk_k = pop(to, T['toss'] + 0.4) if to >= T['toss'] and to < T['real'] else 0
        if desk_k > 0.02:
            d.rounded_rectangle([300, 800, 780, 860], 14, fill=(254, 243, 199), outline=(217, 119, 6), width=4)
            d.text((470, 810), "biurko", font=inter(30, 'Black'), fill=(120, 53, 15))
        for i in range(100):
            r, c = divmod(i, 10)
            x0, y0 = gx + c * cw, gy + r * ch
            appear = T['grid'] + 0.012 * i
            if to < appear: continue
            col = (100, 116, 139); a = 255
            if toss:
                tt = to - T['toss']
                if land[i]:
                    u = clamp(tt / 1.2)
                    tx, ty = 330 + (i * 37) % 400, 750
                    x = x0 + (tx - x0) * eio(u); y = y0 - 260 * np.sin(np.pi * u) + (ty - y0) * eio(u)
                    col = (22, 163, 74)
                else:
                    x = x0 + vx[i] * tt; y = y0 + vy[i] * tt + 1200 * tt * tt
                    a = int(255 * clamp(1 - tt / 1.4))
                    if a <= 5 or y > h: continue
                cv_icon(d, x, y, col, alpha=a); continue
            if to >= T['real']:
                if i < 30 and to >= T['first30'] + 0.02 * i: col = (37, 99, 235)
                if i >= 30: col = (203, 213, 225)
                if i in picked and to >= T['n']: col = (22, 163, 74)
            cv_icon(d, x0, y0, col)
            if to >= T['real'] and i in picked and to >= T['n']:
                d.ellipse([x0 + 36, y0 - 10, x0 + 62, y0 + 16], fill=(22, 163, 74))
                d.line([(x0 + 42, y0 + 3), (x0 + 48, y0 + 9), (x0 + 57, y0 - 3)], fill=(255, 255, 255), width=4)
        if T['one'] <= to < T['toss']:
            badge(img, "1 miejsce", 905, 400, pop(to, T['one']), 'red', 32, rot=6)
        if to >= T['first30'] and to >= T['real']:
            badge(img, "pierwsze 30", 905, 400, pop(to, T['first30']), 'blue', 30, rot=-4)
        if to >= T['n']:
            badge(img, "N = 5–7", 905, 520, pop(to, T['n']), 'green', 30, rot=4)
        if to >= T['auto']:
            badge(img, "300? automat", 905, 640, pop(to, T['auto']), 'gray', 30, rot=-3)
        if to >= T['call']:
            # phone screen: short call timer + red X
            k = pop(to, T['call'])
            lay = Image.new('RGBA', (w, h), (255, 255, 255, int(235 * clamp(k)))); ld = ImageDraw.Draw(lay)
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img)
            wb_box(d, img, 540, 470, 520, 150, k, 'blue', 'Rozmowa wstępna', tag='TELEFON OD REKRUTERA', tsize=40)
            secs = int(clamp((to - T['call']) / 2.0) * 300)
            d = ImageDraw.Draw(img)
            ST.wb_box(d, img, 540, 660, 300, 110, k, 'gray', f"{secs // 60:02d}:{secs % 60:02d}", tsize=56)
            if to >= T['nope']:
                big_x(ImageDraw.Draw(img), (290, 400, 790, 720), clamp((to - T['nope']) / 0.3))
        return np.asarray(img.convert('RGB'))
    return board


# ================================================================== R5: angielski — pink, green, yellow
def make_r5(T):
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "Angielski na rozmowie wstępnej"), (T['joke'], "3 słowa, 1 zdanie")])
        if to < T['joke']:
            d = ImageDraw.Draw(img)
            wb_box(d, img, 300, 380, 480, 120, pop(to, 0.2), 'blue', 'Rozmowa wstępna', tag='SITO #1', tsize=40)
            if to >= T['check']:
                wb_box(d, img, 300, 540, 480, 110, pop(to, T['check']), 'amber', '3 zdania po angielsku', tsize=32)
            if to >= T['accent']:
                badge(img, "akcent: wschodni", 800, 380, pop(to, T['accent']), 'gray', 34, rot=4)
            if to >= T['oxford']:
                k = pop(to, T['oxford'])
                lay = Image.new('RGBA', (360, 250), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                ld.rectangle([0, 0, 359, 249], fill=(255, 251, 235, 255), outline=(180, 140, 60, 255), width=6)
                ld.rectangle([14, 14, 345, 235], outline=(180, 140, 60, 255), width=2)
                ld.text((70, 36), "DYPLOM", font=inter(48, 'Black'), fill=(120, 53, 15, 255))
                ld.text((95, 104), "Oxford", font=ST.serif(44, True), fill=(30, 41, 59, 255))
                ld.line([(60, 190), (300, 190)], fill=(180, 140, 60, 255), width=2)
                ld.ellipse([270, 160, 330, 220], fill=(220, 38, 38, 255))
                lay = lay.rotate(-5, expand=True, resample=Image.BICUBIC)
                s = max(0.05, min(k, 1.1)); lay = lay.resize((max(1, int(lay.size[0] * s)), max(1, int(lay.size[1] * s))))
                img.alpha_composite(lay, (int(800 - lay.size[0] / 2), int(610 - lay.size[1] / 2)))
            if to >= T['crowd']:
                d = ImageDraw.Draw(img)
                for i in range(8):
                    tt = T['crowd'] + 0.08 * i
                    if to < tt: continue
                    x = 90 + i * 60; y = 720
                    d.ellipse([x, y, x + 34, y + 34], fill=(148, 163, 184)); d.rounded_rectangle([x - 6, y + 38, x + 40, y + 84], 12, fill=(148, 163, 184))
                    if to >= T['fail'] + 0.05 * i:
                        d.line([(x - 8, y - 4), (x + 42, y + 84)], fill=(220, 38, 38), width=6)
        else:
            words = [('PINK', (236, 72, 153)), ('GREEN', (22, 163, 74)), ('YELLOW', (234, 179, 8))]
            for i, (wd, col) in enumerate(words):
                k = pop(to, T['w3'][i])
                if k > 0.02:
                    f = inter(62, 'Black'); tw = f.getlength(wd)
                    lab = Image.new('RGBA', (int(tw + 60), 100), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
                    ld.rounded_rectangle([0, 0, lab.size[0] - 1, 99], 20, fill=col + (255,))
                    ld.text((30, 14), wd, font=f, fill=(255, 255, 255, 255))
                    s = max(0.05, min(k, 1.1)); lab = lab.resize((max(1, int(lab.size[0] * s)), max(1, int(100 * s))))
                    img.alpha_composite(lab, (int(200 + i * 340 - lab.size[0] / 2), int(380 - lab.size[1] / 2)))
            if to >= T['line']:
                parts = [("The phone ", None), ("green, green", (22, 163, 74)), (", so I ", None), ("pink", (236, 72, 153)),
                         (" it up", None), (" and say ", None), ("yellow!", (234, 179, 8))]
                f = inter(46, 'Black'); x0, y0 = 70, 520
                full = ''.join(p for p, _ in parts); n = int(len(full) * clamp((to - T['line']) / 2.6)); acc = 0
                x, y = x0, y0
                for p, col in parts:
                    vis = p[:max(0, n - acc)]; acc += len(p)
                    for ch in vis:
                        cw = f.getlength(ch)
                        if x + cw > w - 60 and ch == ' ': x, y = x0, y + 70; continue
                        d.text((x, y), ch, font=f, fill=col if col else INKD); x += cw
            if to >= T['decode']:
                dec = [('green', 'ring', (22, 163, 74)), ('pink', 'pick', (236, 72, 153)), ('yellow', 'hello', (234, 179, 8))]
                for i, (a, b, col) in enumerate(dec):
                    tt = T['decode'] + 0.3 * i
                    if to < tt: continue
                    kk = clamp((to - tt) / 0.25)
                    dd = ImageDraw.Draw(img)
                    xx = 90 + i * 330
                    dd.text((xx, 720), f"{a} → {b}", font=inter(40, 'Black'), fill=col + (int(255 * kk),))
            if to >= T['rim']:
                badge(img, "BA DUM TSS!", 540, 860, pop(to, T['rim']), 'amber', 48, rot=-4)
        return np.asarray(img.convert('RGB'))
    return board


# ================================================================== R6: odrzucam 70–80% kandydatów
def person(d, x, y, col, s=1.0, alpha=255):
    d.ellipse([x - 22 * s, y - 60 * s, x + 22 * s, y - 16 * s], fill=col + (alpha,))
    d.rounded_rectangle([x - 34 * s, y - 10 * s, x + 34 * s, y + 50 * s], int(16 * s), fill=col + (alpha,))


def make_r6(T):
    reject = [0, 1, 3, 4, 5, 7, 8, 9]   # 8 of 10 (≈ 70–80%)
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "Ilu kandydatów odrzucam?"), (T['b'], "Rynek: kiedyś vs teraz")])
        if to < T['b']:
            for i in range(10):
                r, c = divmod(i, 5)
                x, y = 150 + c * 195, 360 + r * 190
                k = pop(to, 0.2 + 0.05 * i)
                if k <= 0.02: continue
                col = (148, 163, 184)
                rej = i in reject and to >= T['pct'] + 0.08 * reject.index(i)
                ok = i not in reject and to >= T['best']
                if rej: col = (252, 165, 165)
                if ok: col = (34, 197, 94)
                person(d, x, y, col, min(k, 1.1))
                if rej:
                    d.line([(x - 40, y - 60), (x + 40, y + 50)], fill=(220, 38, 38), width=7)
                    d.line([(x + 40, y - 60), (x - 40, y + 50)], fill=(220, 38, 38), width=7)
                if ok:
                    badge(img, "★", x + 40, y - 60, pop(to, T['best']), 'amber', 30, rot=0)
                    d = ImageDraw.Draw(img)
            if to >= T['pct']:
                badge(img, "70–80%", 540, 740, pop(to, T['pct']), 'red', 64, rot=-4)
            if to >= T['comfort']:
                badge(img, "komfort rekrutera", 540, 870, pop(to, T['comfort']), 'mint', 36, rot=-3)
            elif to >= T['other']:
                badge(img, "poradzą sobie gdzie indziej", 540, 870, pop(to, T['other']), 'gray', 30, rot=2)
        else:
            # balance: offers vs candidates; tilt flips from "kiedyś" to "teraz"
            u = eio(clamp((to - T['now']) / 0.8)) if to >= T['now'] else 0.0
            ang = (-12 + 24 * u) * np.pi / 180            # kiedyś: oferty cięższe (left down); teraz: kandydaci cięższe (right down)
            cx, cy, L = 540, 540, 330
            d.polygon([(cx - 40, 830), (cx + 40, 830), (cx, cy + 10)], fill=(100, 116, 139))
            x1, y1 = cx - L * np.cos(ang), cy - L * np.sin(ang) * -1
            x2, y2 = cx + L * np.cos(ang), cy + L * np.sin(ang)
            y1 = cy - (y2 - cy)
            d.line([(x1, y1), (x2, y2)], fill=INKD, width=10)
            for (x, y, lab, pal) in ((x1, y1, 'Oferty', 'blue'), (x2, y2, 'Kandydaci', 'green')):
                d.line([(x, y), (x, y + 70)], fill=INKD, width=4)
                d = ImageDraw.Draw(img)
                wb_box(d, img, x, y + 125, 250, 100, pop(to, T['b']), pal, lab, tsize=34)
            badge(img, "KIEDYŚ" if to < T['now'] else "TERAZ", 540, 400, 1.0 if to < T['now'] else pop(to, T['now']),
                  'gray' if to < T['now'] else 'amber', 36, rot=0)
        return np.asarray(img.convert('RGB'))
    return board


# ================================================================== R7: AI na rozmowie? 5 lat temu Google
def make_r7(T):
    def board(to, w, h):
        img = ST.wb_background(w, h).copy().convert('RGBA'); d = ImageDraw.Draw(img)
        header(img, to, T, [(0.0, "AI na rozmowie technicznej?")])
        dimYN = 0.35 if to >= T['dep'] else 1.0
        for i, (lab, x) in enumerate([('TAK', 230), ('NIE', 850)]):
            k = pop(to, T['q'] + 0.15 * i)
            if k > 0.02:
                lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                wb_box(ld, lay, x, 340, 220, 100, k, 'gray', lab, tsize=44)
                if dimYN < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * dimYN)))
                img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        if to >= T['dep']:
            wb_box(d, img, 540, 340, 300, 110, pop(to, T['dep']), 'amber', 'TO ZALEŻY', tsize=46)
        if T['kons'] <= to < T['what']:
            badge(img, "100% KONSULTANT", 540, 520, pop(to, T['kons']), 'red', 44, rot=-6)
        if to >= T['what']:
            d = ImageDraw.Draw(img)
            wb_box(d, img, 540, 520, 420, 100, pop(to, T['what']), 'blue', 'Co sprawdzam?', tsize=40)
        if to >= T['under']:
            d = ImageDraw.Draw(img)
            wb_arrow(d, [(420, 572), (420, 610), (265, 610), (265, 650)], draw(to, T['under'] - 0.1, 0.35), (37, 99, 235))
            wb_box(d, img, 265, 715, 400, 110, pop(to, T['under']), 'gray', 'Czy rozumie?', sub='wiedza, nie definicje', tsize=36)
        if to >= T['noai']:
            badge(img, "BEZ AI", 265, 845, pop(to, T['noai']), 'red', 40, rot=-4)
        if T['google'] <= to < T['parts']:
            badge(img, "5 lat temu: Google?", 815, 715, pop(to, T['google']), 'amber', 34, rot=4)
        if to >= T['parts']:
            d = ImageDraw.Draw(img)
            wb_arrow(d, [(660, 572), (660, 610), (815, 610), (815, 650)], draw(to, T['parts'] - 0.1, 0.35), (22, 163, 74))
            wb_box(d, img, 815, 715, 400, 110, pop(to, T['parts']), 'green', 'Inne części', sub='rozmowy / zadania', tsize=36)
        if to >= T['ai_ok']:
            badge(img, "AI OK = Google OK", 815, 845, pop(to, T['ai_ok']), 'green', 36, rot=3)
        return np.asarray(img.convert('RGB'))
    return board
