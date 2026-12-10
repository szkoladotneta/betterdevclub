"""Logo sting (1.5 s, only with a cold open) and the 20 s outro under the YouTube end screen -> gfx/sting.mp4, gfx/outro.mp4.
Background, logo and font from the repo (thumbnails/assets, img/).   Usage: python3 gfx.py"""
import os, subprocess
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import bdcenv
import epcfg  # noqa: F401  (cwd = BDC_EPDIR)

R = str(bdcenv.REPO) + '/'
W, H, FPS = 1920, 1080, 24
os.makedirs('gfx', exist_ok=True)
bg0 = Image.open(R + 'thumbnails/assets/backgrounds/background.png').convert('RGB').resize((int(W * 1.08), int(H * 1.08)), Image.LANCZOS)
lg = Image.open(R + 'img/bdc-logo-backgroundless.png').convert('RGBA')
a = lg.split()[3]
bbox = a.getbbox(); a = a.crop(bbox)
M = 70
ap = Image.new('L', (a.width + 2 * M, a.height + 2 * M), 0); ap.paste(a, (M, M)); a = ap
white = Image.new('RGBA', a.size, (255, 255, 255, 255)); white.putalpha(a)
glow = Image.new('RGBA', a.size, (46, 190, 247, 255)); glow.putalpha(a.filter(ImageFilter.GaussianBlur(18)))
font = ImageFont.truetype(R + 'thumbnails/assets/fonts/LibreFranklin.ttf', 44)
try: font.set_variation_by_axes([700])
except Exception: pass


def bgframe(z, dx=0):
    w, h = int(W * z), int(H * z)
    b = bg0.resize((w, h), Image.BILINEAR) if abs(z - 1.08) > 1e-3 else bg0
    x = (w - W) // 2 + dx; y = (h - H) // 2
    return b.crop((x, y, x + W, y + H)).copy()


def logo(img, cx, cy, width, op, glow_op=0.6):
    s = width / white.width; sz = (int(white.width * s), int(white.height * s))
    for src, o in [(glow, glow_op * op), (white, op)]:
        l = src.resize(sz, Image.LANCZOS)
        if o < 1:
            al = l.split()[3].point(lambda v: int(v * o)); l.putalpha(al)
        img.paste(l, (int(cx - sz[0] / 2), int(cy - sz[1] / 2)), l)


def ease(t): return 1 - (1 - t) ** 3


def enc(frames, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
                          '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                          '-video_track_timescale', '24000', out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


def sting():
    N = 36
    for i in range(N):
        t = i / FPS
        img = bgframe(1.08 - 0.04 * min(1, t / 1.5))
        k = ease(min(1, t / 0.4)); op = k
        if t > 1.3: op *= max(0, 1 - (t - 1.3) / 0.2)
        logo(img, W / 2, H / 2, 560 * (0.86 + 0.14 * k) * (a.width / (a.width - 140)), op)
        d = ImageDraw.Draw(img); u = ease(min(1, max(0, (t - 0.25) / 0.45)))     # yellow underline sweep
        if u > 0 and op > 0:
            L = int(420 * u); y = H // 2 + 250
            col = (249, 250, 48)
            d.rounded_rectangle((W // 2 - L // 2, y, W // 2 + L // 2, y + 8), radius=4, fill=tuple(int(c * op + 12 * (1 - op)) for c in col))
        yield img


def outro():
    N = 20 * FPS
    for i in range(N):
        t = i / FPS
        img = bgframe(1.0 + 0.06 * (t / 20))
        logo(img, W / 2, 250, 380 * (a.width / (a.width - 140)), 1.0, 0.5)
        d = ImageDraw.Draw(img)
        txt = 'betterdevclub.pl'; tw = d.textlength(txt, font=font)
        d.text(((W - tw) / 2, 975), txt, font=font, fill=(255, 255, 255))
        f = 1.0
        if t < 0.5: f = t / 0.5
        if t > 19.5: f = max(0, (20 - t) / 0.5)
        if f < 1: img = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), img, f)
        yield img


if __name__ == '__main__':
    enc(sting(), 'gfx/sting.mp4'); enc(outro(), 'gfx/outro.mp4')
    list(sting())[12].save('gfx/sting_f12.jpg'); list(outro())[100].save('gfx/outro_f100.jpg')
    print('ok gfx/sting.mp4 gfx/outro.mp4')
