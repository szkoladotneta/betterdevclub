"""Cover image for a reel: python3 cover.py clip1 <out_time> "LINE1|LINE2|LINE3" "w,y,r" out.jpg
Title is centred in the middle band (TikTok grid crops to ~3:4 around the centre)."""
import sys
import numpy as np, cv2
CLIPNAME, T_OUT, LINES, STYLES, OUTP = sys.argv[1], float(sys.argv[2]), sys.argv[3].split('|'), sys.argv[4].split(','), sys.argv[5]
sys.argv = ['render.py', CLIPNAME, '/tmp/unused.mp4']
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render.py')).read().split("if __name__ == '__main__':")[0]
exec(src)
from gfx import render_title_block, to_np, alpha_paste, render_pill, INK, WHITE, YELLOW

TITLES.clear(); CHIPS.clear(); EMOJIS.clear(); FX.clear()
globals()['CTA'] = None; globals()['COVER'] = None; globals()['MID_T'] = None
globals()['CHUNKS'] = []
FIRST.clear()
to = T_OUT
pi = piece_at(to); p = PIECES[pi]; ts = p['a'] + (to - p['o'])
fr = grab(ts, p['win'])
out = compose(fr, p['win'], ts, to).copy()
band = out[640:1300].astype(np.float32); out[640:1300] = (band * 0.82).astype(np.uint8)
tb = to_np(render_title_block(LINES, 104, STYLES, maxw=1000))
alpha_paste(out, tb, 540, 980)
kick = to_np(render_pill(f"BETTER DEV CLUB #{EP}", 34, INK, WHITE, YELLOW))
alpha_paste(out, kick, 540, 980 - tb.shape[0] / 2 - 30)
cv2.imwrite(OUTP, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('cover', OUTP)
