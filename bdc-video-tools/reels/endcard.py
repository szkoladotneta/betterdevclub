"""YouTube end card for the reels (~3.8 s, 1080x1920, 24 fps, mono 48k AAC like the reels).
Usage: python3 endcard.py EP [--style wb|ide] [--title "..."]  -> $BDC_EPDIR/work/endcard<EP>.mp4 + endcard<EP>_f26.jpg
  wb  = whiteboard background with dots (#45, #49)       ide = dark code-editor look (#50)
The title defaults to the episode title from the repo's episodes.json (without the "| Better Dev Club #NN" suffix)."""
import argparse, json, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw
import bdcenv, promo, engine, ide as I
from gfx import to_np

FPS = engine.FPS


class IdeEndCard(promo.EndCard):
    """#50: same layout and timing as promo.EndCard, dark editor background and IDE palette"""
    def __init__(self, ep, title):
        super().__init__(ep, title)
        img = Image.new('RGB', (1080, 1920), I.BG)
        a = np.asarray(img).astype(np.float32)
        yy, xx = np.mgrid[0:1920, 0:1080]
        g = np.clip(1 - np.hypot((xx - 760) / 900, (yy - 300) / 1300), 0, 1) ** 2 * 0.6
        a += g[..., None] * (np.array([31, 60, 120], np.float32) - a) * 0.4
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        f = I.jb(22, 'Medium')
        for i, y in enumerate(range(120, 1800, 44)):
            d.text((40, y), f'{i + 1:>2}', font=f, fill=(40, 46, 54))
        d.rounded_rectangle([0, 0, 1079, 6], 0, fill=I.BLUE)
        self.BG = np.asarray(img).copy()
        self.LOGO = to_np(promo.logo(230, (255, 255, 255)))
        self.H1 = promo.pill_np("To był tylko fragment rozmowy", 36, (13, 30, 54), I.BLUE, outline=(31, 78, 140), weight='ExtraBold')
        self.H2 = to_np(self._big("CAŁY ODCINEK", 100, (255, 255, 255)))
        self.NK = promo.pill_np("Kajetan", 30, I.PANEL, (255, 255, 255), 24, 10, outline=I.BLUE)
        self.NP = promo.pill_np("Piotrek", 30, I.PANEL, (255, 255, 255), 24, 10, outline=I.ORANGE)
        self.EPI = promo.pill_np(f"#{ep} · {title}", 25, I.PANEL, (200, 210, 222), 26, 12, outline=I.BORDER, weight='Bold')


STYLES = {'wb': promo.EndCard, 'ide': IdeEndCard}


def episode_title(ep):
    for e in json.load(open(bdcenv.REPO / 'episodes.json')):
        if str(e.get('num')) == str(ep):
            return re.sub(r'\s*\|\s*Better Dev Club.*$|^Better Dev Club #\d+\s*-\s*', '', e['title']).strip()
    raise SystemExit(f'episode {ep} not in episodes.json, pass --title')


def render(ep, style='wb', title=None):
    E = STYLES[style](str(ep), title or episode_title(ep))
    work = bdcenv.clip_work(f'endcard{ep}')
    n = int(round(E.DUR * FPS)); dur = n / FPS
    engine.mix_audio(np.zeros(int(dur * engine.SR), np.float32), E.SFX, dur, work)
    out = f'{bdcenv.WORK}/endcard{ep}.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
           '-i', f'{work}/final_audio.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '1',
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709',
           '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-shortest', out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(np.ascontiguousarray(E.frame(i / FPS)).tobytes())
    enc.stdin.close(); enc.wait()
    Image.fromarray(E.frame(2.6)).resize((540, 960)).save(f'{bdcenv.WORK}/endcard{ep}_f26.jpg')
    print('ok', out, dur)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('ep'); ap.add_argument('--style', default='wb', choices=sorted(STYLES)); ap.add_argument('--title')
    a = ap.parse_args()
    render(a.ep, a.style, a.title)
