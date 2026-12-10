"""Shared settings for the reels of episode #NN — copy to $BDC_EPDIR/clipNN.py (rename to clip<EP>.py)."""
STYLE = 'ide'                 # 'split' (bdc-split) | 'wb' (bytebytego-whiteboard) | 'ide' (fireship-ide) | 'diary' | 'retro'
EP = 'NN'
SIDES = {'K': 'R', 'P': 'L'}  # which half of the window is whose — CHECK ON A CONTACT SHEET (#45: K left, #48-#50: K right)
MID_T = 5.2                   # CTA "Obserwuj" start (5-8 s)
MID_Y = 236                   # 236 = in place of the header; on whiteboard boards compute with midscan.py
EYEBROW = f'BETTER DEV CLUB #{EP} · NAPISZ W KOMENTARZU'


def S(win, t0, t1, spk, text, a=None, b=None, split=True, trk=None, bleep=None):
    """one spoken piece: window, ASR start/end, speaker, CORRECTED caption text;
    a/b = manual cut points, split=False = do not split on inner pauses, trk='K'|'P' = solo track audio, bleep=[(t0, t1)]"""
    return dict(win=win, t0=t0, t1=t1, spk=spk, text=text, a=a, b=b, nosplit=not split, trk=trk, bleep=bleep)


def cta(T, text, lead=2.7):
    """question for the comments near the end (agree the wording before the full render)"""
    return dict(t=max(9.0, T.dur - lead), eyebrow=EYEBROW, text=text, y=236)
