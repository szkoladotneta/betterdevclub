# scan free vertical space on the board during the mid-CTA window (board content vs. caption box)
import os, sys, runpy, numpy as np
clipname = sys.argv[1]
sys.argv = ['render.py', clipname]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render.py'), run_name='scan')
V, MID_T, WB_H = g['V'], g['MID_T'], g['WB_H']
import styles as ST
bg = np.asarray(ST.wb_background(1080, WB_H).convert('RGB')).astype(int)
lo_board = 0; cap_top = 2000; caps = set()
for t in np.arange(MID_T - 0.3, MID_T + 3.2, 0.1):
    b = np.asarray(V['board'](t, 1080, WB_H))[..., :3].astype(int)
    m = (np.abs(b - bg).sum(-1) > 60)
    rows = np.where(m[300:].sum(1) > 4)[0]
    if len(rows): lo_board = max(lo_board, 300 + rows.max())
    ci, act = g['active_chunk'](t)
    if ci is not None and ci >= 0:
        pp = g['caption_patch'](ci, act) if 'caption_patch' in g else None
        if pp is not None:
            top = WB_H - pp.shape[0] / 2; cap_top = min(cap_top, top)
print(clipname, 'board bottom', lo_board, 'caption top', cap_top)
