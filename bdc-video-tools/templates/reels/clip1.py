"""Reel 1 (#NN) — '<roboczy tytuł>' (P -> K). wA1 = export 1–83 s.   Copy to $BDC_EPDIR/clip1.py.
Beat map (gate 1): hook 0–2 s … | complication … | twist … | punchline … (see beatmap.md)"""
from clipNN import *            # -> from clip<EP> import *
import boardNN                  # -> your board module for this episode (see reels/examples/ep049_boards.py, ide.IDEBoard)
NAME = 'Reel1_temat_w_kilku_slowach'
TOP = 'P'                       # main speaker of the hook
COVER = ('LINIA 1|LINIA 2?', 'w,y')   # cover title lines + colours (w white, y yellow, r red) — also frame 0 of the reel
KEYWORDS = set()
SEGS = [
    S('wA1', 3.50, 6.18, 'P', 'Poprawione zdanie z napisów.'),
    S('wA1', 7.12, 7.76, 'K', 'Które?', trk='K'),
]


def visuals(T):
    w = T.w                     # T.w('słowo', after=...) -> output time of a word (first occurrence!)
    sfx = [('tick', w('które?'), -20)]
    return dict(layout=[(0, 'ide', {})], board=boardNN.board_A(T), sfx=sfx,
                cta=cta(T, 'Pytanie do komentarzy?'))
