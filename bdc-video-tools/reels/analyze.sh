#!/bin/bash
# Per-window analysis in the cloud: face tracks (faces.py) + precise ASR with word timestamps (asr_words.py).
# usage: analyze.sh "initial prompt: names and terms from the episode" wA1 wA2 ...   (logs in $BDC_EPDIR/work)
# Run in the foreground or with nohup; ~1-2 min per window.
T="$(cd "$(dirname "$0")/.." && pwd)"
W="${BDC_EPDIR:-/home/claude/bdc_ep}/work"; mkdir -p "$W"
P="$1"; shift
for w in "$@"; do
  python3 "$T/reels/faces.py" $w > "$W/faces_$w.log" 2>&1
  python3 "$T/reels/asr_words.py" $w "$P" > "$W/asr_$w.log" 2>&1
  echo "$w faces=$? $(tail -1 "$W/asr_$w.log" | cut -c1-60)"
done
