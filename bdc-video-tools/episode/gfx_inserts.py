"""Full-screen graphic inserts from REAL materials (screenshots, covers, sample videos) for the full episode.
Each clip has exactly the output length of its insert from inserts.json (plan.py); the device renderer puts the speaker
PiP at 1404:760 (456x260), so content stays left of x=1390 below y=750.

Jobs come from episode.py INSERT_JOBS = {id: (kind, kwargs)}; files are relative to C.MATERIALS. Kinds (#50 originals in brackets):
  still   file, label=None, w=1240, h=700, cy=430                   one picture, slow push-in            (discord, covers)
  swap    a, b, label_big, label_a, label_b, event='swap'           A full -> A left + B right           (HTML cover -> GPT Image)
  scroll  file, crop_top=140, event='scroll'                        long screenshot scrolled             (reel preview page)
  pair    a, b, label_a, value_a, label_b, value_b, event='second'  two screenshots with big values      (usage: prompt vs skill)
  videos3 files[3], names[3], ss=5, on='hl_on', off='hl_off'        three vertical videos, centre highlighted (reel style samples)
  trio    main, others[2], labels[3], event='trio'                  one picture -> row of three          (Gemini vs Qwen vs GPT)
Usage: python3 gfx_inserts.py [id ...]   -> gfx/ins_<id>.mp4"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import bdcenv
from epcfg import C

R = str(bdcenv.REPO) + '/'
D = C.MATERIALS or ''
W, H, FPS = 1920, 1080, 24
CX = 760
os.makedirs('gfx', exist_ok=True)
META = {m['id']: m for m in json.load(open('inserts.json'))}     # render from the SAME plan as the EDL
bg0 = Image.open(R + 'thumbnails/assets/backgrounds/background.png').convert('RGB').resize((W, H), Image.LANCZOS)
bg0 = Image.eval(bg0, lambda v: int(v * 0.85))
FONT = R + 'thumbnails/assets/fonts/LibreFranklin.ttf'


def font(sz, wght=750):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


fChip, fLab, fBig = font(30, 750), font(34, 800), font(60, 850)
BLU, YEL, WHITE, GREY = (46, 190, 247), (249, 250, 48), (255, 255, 255), (175, 186, 205)


def ease(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def rounded(im, r=18):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = im.convert('RGBA'); out.putalpha(m)
    return out


def shadow(size, r=22, blur=24, alpha=150):
    w, h = size
    s = Image.new('RGBA', (w + 2 * blur * 2, h + 2 * blur * 2), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((blur * 2, blur * 2, blur * 2 + w, blur * 2 + h), radius=r, fill=(0, 0, 0, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur)), blur * 2


def place(canvas, im, cx, cy, scale=1.0, op=1.0, border=None, r=18):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    im = rounded(im, int(r * scale))
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    sh, off = shadow(im.size, int(r * scale))
    if op < 1:
        sh.putalpha(sh.split()[3].point(lambda v: int(v * op)))
        im.putalpha(im.split()[3].point(lambda v: int(v * op)))
    canvas.alpha_composite(sh, (x - off, y - off + 8))
    canvas.alpha_composite(im, (x, y))
    if border:
        ImageDraw.Draw(canvas).rounded_rectangle((x - 3, y - 3, x + im.width + 2, y + im.height + 2), radius=int(r * scale) + 3,
                                                 outline=(*border, int(255 * op)), width=4)
    return (x, y, x + im.width, y + im.height)


def chip(canvas, cx, y, text, op=1.0, col=BLU, f=None):
    f = f or fChip
    d = ImageDraw.Draw(canvas)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((cx - tw / 2 - 22, y, cx + tw / 2 + 22, y + f.size + 20), radius=(f.size + 20) // 2,
                        fill=(8, 18, 40, int(220 * op)), outline=(*col, int(255 * op)), width=3)
    d.text((cx - tw / 2, y + 8), text, font=f, fill=(*WHITE, int(255 * op)))


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def img(name):
    return Image.open(D + name).convert('RGB')


def enc(frames, out, nf):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out], stdin=subprocess.PIPE)
    n = 0
    for fr in frames:
        p.stdin.write(fr.convert('RGB').tobytes()); n += 1
    p.stdin.close(); p.wait()
    assert n == nf, (out, n, nf)


def base():
    return bg0.convert('RGBA').copy()


def intro(t):            # content pop-in
    return ease(t / 0.25), 0.97 + 0.03 * ease(t / 0.25)


# ---------------------------------------------------------------------------------------------
def still(iid, file, label=None, w=1240, h=700, cy=430):
    nf = META[iid]['nf']
    im = fit(img(file), w, h)

    def gen():
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            c = base()
            z = sc * (1 + 0.025 * t / (nf / FPS))           # slow push-in
            box = place(c, im, CX, cy, z, op)
            if label: chip(c, CX, box[3] + 22, label, op)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)


def swap(iid, a, b, label_big, label_a, label_b, event='swap'):
    m = META[iid]; nf = m['nf']; ts = m['events'][event]
    a = fit(img(a), 1240, 698); b = fit(img(b), 1240, 698)

    def gen():
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            k = ease((t - ts) / 0.6)
            c = base()
            s1 = (1 - k) * 1.0 + k * (600 / a.width)
            x1 = (1 - k) * CX + k * (CX - 320)
            box1 = place(c, a, x1, 430 + 40 * k, s1 * sc, op)
            if k < 0.05:
                chip(c, CX, box1[3] + 22, label_big, op)
            else:
                chip(c, x1, box1[3] + 22, label_a, k)
                box2 = place(c, b, CX + 320, 470, (600 / b.width) * (0.92 + 0.08 * k), k)
                chip(c, CX + 320, box2[3] + 22, label_b, k, col=YEL)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)


def scroll(iid, file, crop_top=140, event='scroll'):
    m = META[iid]; nf = m['nf']; ts = m['events'][event]
    im = img(file)
    im = im.crop((0, crop_top, im.width, im.height))                    # no URL / bookmarks bar
    s = 1180 / im.width
    im = im.resize((1180, int(im.height * s)), Image.LANCZOS)
    VH = 690
    maxoff = im.height - VH

    def gen():
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            off = int(maxoff * ease((t - ts) / max(1.0, (nf / FPS - ts - 0.8))))
            c = base()
            place(c, im.crop((0, off, im.width, off + VH)), CX, 430, sc, op)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)


def pair(iid, a, b, label_a, value_a, label_b, value_b, event='second'):
    m = META[iid]; nf = m['nf']; t2 = m['events'][event]
    a = img(a); b = img(b)
    a = a.resize((int(a.width * 1.05), int(a.height * 1.05)), Image.LANCZOS)
    b = b.resize((int(b.width * 1.05), int(b.height * 1.05)), Image.LANCZOS)

    def gen():
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            c = base()
            d = ImageDraw.Draw(c)
            d.text((CX - a.width / 2, 250), label_a, font=fLab, fill=(*YEL, int(255 * op)))
            pw = d.textlength(value_a, font=fBig)
            d.text((CX + a.width / 2 - pw, 222), value_a, font=fBig, fill=(*YEL, int(255 * op)))
            place(c, a, CX, 360, sc, op, r=10)
            k = ease((t - min(t2, 1.2)) / 0.3)
            if k > 0:
                d.text((CX - b.width / 2, 470), label_b, font=fLab, fill=(*BLU, int(255 * k)))
                pw = d.textlength(value_b, font=fBig)
                d.text((CX + b.width / 2 - pw, 442), value_b, font=fBig, fill=(*BLU, int(255 * k)))
                place(c, b, CX, 570, 0.97 + 0.03 * k, k, r=10)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)


def videos3(iid, files, names, ss=5, on='hl_on', off='hl_off'):
    m = META[iid]; nf = m['nf']; ton, toff = m['events'][on], m['events'][off]
    RW, RH = 440, 782
    pipes = [subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', D + f, '-t', str(nf / FPS + 1), '-vf', f'scale={RW}:{RH}',
                               '-r', str(FPS), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE) for f in files]

    def gen():
        last = [None] * 3
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            hl = ease((t - ton) / 0.45) * (1 - ease((t - toff) / 0.45))
            c = base()
            for j, pp in enumerate(pipes):
                raw = pp.stdout.read(RW * RH * 3)
                if len(raw) == RW * RH * 3:
                    last[j] = Image.frombytes('RGB', (RW, RH), raw)
            for j in (0, 2, 1):                                  # centre drawn last (on top)
                fr = last[j]
                if fr is None: continue
                base_s = 360 / RW
                if j == 1:
                    s = base_s * (1 + 0.24 * hl); o = op
                else:
                    s = base_s; o = op * (1 - 0.6 * hl)
                cx = CX + (j - 1) * 410
                box = place(c, fr, cx, 430, s * sc, o, border=YEL if (j == 1 and hl > 0.05) else None, r=16)
                chip(c, cx, max(box[3], 750) + 18, names[j], o if j != 1 else op, col=YEL if (j == 1 and hl > 0.3) else BLU)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)
    for p in pipes: p.kill()


def trio(iid, main, others, labels, event='trio'):
    m = META[iid]; nf = m['nf']; tt = m['events'][event]
    g = fit(img(main), 1240, 698)
    q, o = [fit(img(x), 1240, 698) for x in others]
    TW = 400

    def gen():
        for i in range(nf):
            t = i / FPS
            op, sc = intro(t)
            k = ease((t - tt) / 0.6)
            c = base()
            sg = (1 - k) * 1.0 + k * (TW / g.width)
            xg = (1 - k) * CX + k * (CX - 430)
            boxg = place(c, g, xg, 430 + 40 * k, sg * sc, op)
            if k < 0.05:
                chip(c, CX, boxg[3] + 22, labels[0], op)
            else:
                chip(c, xg, boxg[3] + 22, labels[0], k)
                bq = place(c, q, CX, 470, TW / q.width, k); chip(c, CX, bq[3] + 22, labels[1], k)
                bo = place(c, o, CX + 430, 470, TW / o.width, k); chip(c, CX + 430, bo[3] + 22, labels[2], k, col=YEL)
            yield c
    enc(gen(), f'gfx/ins_{iid}.mp4', nf)


KINDS = dict(still=still, swap=swap, scroll=scroll, pair=pair, videos3=videos3, trio=trio)

if __name__ == '__main__':
    only = sys.argv[1:]
    for iid, (kind, kw) in C.INSERT_JOBS.items():
        if only and iid not in only: continue
        if iid not in META:
            print('skip', iid, '(not in inserts.json — time range outside the cut?)'); continue
        KINDS[kind](iid, **kw); print('ok', iid, META[iid]['nf'], flush=True)
