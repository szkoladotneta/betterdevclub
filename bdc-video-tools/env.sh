# source bdc-video-tools/env.sh [NN]     — sets PYTHONPATH and per-episode dirs (cloud defaults)
# NN = episode number. Override any variable before sourcing (e.g. on a Mac: BDC_MODELS, WDIR, BDC_OUT).
export BDC_TOOLS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -n "$1" ]; then export BDC_EP="$1"; fi
export BDC_EPDIR="${BDC_EPDIR:-/home/claude/bdc_ep${BDC_EP}}"                      # clipN.py, boardNN.py, episode.py, src/, work/
export WDIR="${WDIR:-/mnt/user-data/uploads/Movies/_bdc${BDC_EP}_work/win}"        # staged reel windows
export BDC_MODELS="${BDC_MODELS:-/home/claude/models}"
export BDC_OUT="${BDC_OUT:-/mnt/user-data/outputs}"
export PYTHONPATH="$BDC_EPDIR:$BDC_TOOLS/reels:$BDC_TOOLS/common${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p "$BDC_EPDIR/src" "$BDC_EPDIR/work"
echo "BDC_EP=$BDC_EP  BDC_EPDIR=$BDC_EPDIR  WDIR=$WDIR"
# full episode scripts: run them as python3 $BDC_TOOLS/episode/<script>.py (they chdir to BDC_EPDIR themselves)
