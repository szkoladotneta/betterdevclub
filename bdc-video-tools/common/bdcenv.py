"""Paths, models and fonts for bdc-video-tools.

Every path can be overridden with an environment variable (see env.sh). The defaults fit a Claude cloud session;
on a Mac set the variables (or `source env.sh mac`) instead of editing the scripts.

  BDC_EPDIR   per-episode work dir: clipN.py, boardNN.py, windows.json, src/ (words), work/ (renders)
  WDIR        cut windows of the episode: wX.mp4, wX.flac, wX_K.flac, wX_P.flac
  BDC_MODELS  whisper-small (CTranslate2) and haar cascades
  BDC_OUT     where finished reels go
  BDC_THREADS CPU threads for Whisper
"""
import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]          # .../betterdevclub/bdc-video-tools
REPO = TOOLS.parent                                   # .../betterdevclub
FONTS = TOOLS / 'fonts'
BRAND = REPO / 'img'                                  # bdc-logo-backgroundless.png, kajetan.jpg, piotrek.jpg

EPDIR = Path(os.environ.get('BDC_EPDIR', '/home/claude/bdc_ep'))
SRC = EPDIR / 'src'                                   # <win>_words.json
WORK = EPDIR / 'work'                                 # work/<clip>/..., <win>_track.npz, endcards
WDIR = os.environ.get('WDIR', '/mnt/user-data/uploads/Movies/_bdc_work/win')
MODELS = Path(os.environ.get('BDC_MODELS', '/home/claude/models'))
WHISPER = str(MODELS / 'whisper-small')
HAAR = MODELS / 'haar'
OUT = Path(os.environ.get('BDC_OUT', '/mnt/user-data/outputs'))
THREADS = int(os.environ.get('BDC_THREADS', '2'))


def first(*cands):
    """first existing file from the candidates (str/Path/None)"""
    for c in cands:
        if c and Path(c).is_file():
            return str(c)
    return None


# fonts: bundled (OFL, see fonts/OFL-*.txt) + system fallbacks for Linux (cloud) and macOS
MONT = str(FONTS / 'Montserrat.ttf')                  # variable, wght 100-900
INTER = str(FONTS / 'Inter.ttf')                      # variable, opsz 14-32 + wght 100-900
LORA = str(FONTS / 'Lora-Variable.ttf')
LORA_I = str(FONTS / 'Lora-Italic-Variable.ttf')
JB = str(FONTS) + '/'                                 # JetBrainsMono-{Regular,Medium,Bold,ExtraBold}.woff2
MONO = first('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', '/System/Library/Fonts/Menlo.ttc')
MONO_B = first('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', '/System/Library/Fonts/Menlo.ttc')
MONO_B_INDEX = 1 if MONO_B and MONO_B.endswith('.ttc') else 0          # Menlo.ttc: 0 regular, 1 bold
SANS_B = first('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf')
EMOJI = first(os.environ.get('BDC_EMOJI'), '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',
              REPO / 'thumbnails/assets/fonts/NotoColorEmoji.ttf')


def ensure_dirs():
    for d in (SRC, WORK):
        d.mkdir(parents=True, exist_ok=True)


def clip_work(name):
    d = WORK / name
    d.mkdir(parents=True, exist_ok=True)
    return str(d)
