"""Adds grading (per person), shot crops, the fade chunk and the device-side source info to edl_video.json.
Usage: python3 finalize_edl.py   (after plan.py; then commit edl_video.json to Movies/<GFX_DEVICE>/ on the Mac)"""
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from epcfg import C


def lut_expr(pts, contrast=1.0, n=16):
    """PCHIP curve -> 16-segment lutyuv expression (curves in RGB was 3-4x slower)"""
    x, y = zip(*pts); f = PchipInterpolator(x, y)
    xs = np.linspace(0, 1, n + 1); ys = f(xs); ys = (ys - 0.5) * contrast + 0.5; ys = np.clip(ys, 0, 1)
    X = 16 + 219 * xs; Y = 16 + 219 * ys
    expr = f"{Y[-1]:.2f}"
    for i in range(n - 1, -1, -1):
        sl = (Y[i + 1] - Y[i]) / (X[i + 1] - X[i])
        expr = f"if(lt(val,{X[i + 1]:.2f}),({Y[i]:.2f}+(val-{X[i]:.2f})*{sl:.5f}),{expr})"
    return f"if(lt(val,16),val,{expr})"


# accepted by Kajetan (2026-11-25): Kajetan slightly down, Piotrek lifted + saturation 1.06
GRADE_K = getattr(C, 'GRADE_K', [(0, 0), (0.25, 0.235), (0.5, 0.465), (0.8, 0.76), (1, 0.96)])
GRADE_P = getattr(C, 'GRADE_P', [(0, 0), (0.15, 0.17), (0.35, 0.41), (0.6, 0.66), (1, 1)])
ek = lut_expr(GRADE_K)
ep = lut_expr(GRADE_P, contrast=1.03)

# crops for 1920x1080 raw tracks; faces (Haar) in #50: K centre (1038, 544), P (856, 560) — check for a new episode
SHOTS_50 = {
    'KW': {'k': ''}, 'KZ': {'k': 'crop=1600:900:238:60,scale=1920:1080:flags=bicubic'},
    'PW': {'p': ''}, 'PZ': {'p': 'crop=1600:900:56:70,scale=1920:1080:flags=bicubic'},
    'S': {'p': 'crop=960:1080:376:0', 'k': 'crop=960:1080:558:0'},
    'SZ': {'p': 'crop=800:900:456:70,scale=960:1080:flags=bicubic', 'k': 'crop=800:900:638:60,scale=960:1080:flags=bicubic'},
    'GK': {'k': 'crop=1600:900:238:60,scale=448:252:flags=bicubic,pad=456:260:4:4:color=white', 'xy': '1404:760'},
    'GP': {'p': 'crop=1600:900:56:70,scale=448:252:flags=bicubic,pad=456:260:4:4:color=white', 'xy': '1404:760'},
    'PB': {'p': 'crop=1600:900:306:70,scale=1920:1080:flags=bicubic', 'reel': 'scale=474:842:flags=bicubic,pad=486:854:6:6:color=white',
           'xy': '1330:113'}}

e = json.load(open('edl_video.json'))
e['grade'] = {'K': f"lutyuv=y='clip({ek},0,255)'",
              'P': f"lutyuv=y='clip({ep},0,255)':u='clip(128+(val-128)*1.06,16,240)':v='clip(128+(val-128)*1.06,16,240)'"}
e['shots'] = C.SHOTS or SHOTS_50
e['koff'] = C.KOFF
e['src'] = dict(kraw=C.KRAW, praw=C.PRAW, gfx_dir=C.GFX_DEVICE)
last = None
for i, c in enumerate(e['chunks']):
    if 'gfx' not in c[0]: last = i
e['fade_chunk'] = last          # last MAIN chunk gets a 0.4 s fade to black
json.dump(e, open('edl_video.json', 'w'))
print('ok, fade chunk', last, 'chunks', len(e['chunks']))
