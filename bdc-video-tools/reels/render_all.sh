#!/bin/bash
# usage: render_all.sh clip1 clip2 ...   (sequential full renders, logs in $BDC_EPDIR/work/render_<clip>.log)
T="$(cd "$(dirname "$0")/.." && pwd)"
W="${BDC_EPDIR:-/home/claude/bdc_ep}/work"; mkdir -p "$W"
for c in "$@"; do timeout 1500 python3 "$T/reels/render.py" $c > "$W/render_$c.log" 2>&1; echo "$c $?" | tee -a "$W/render_done"; done
