#!/bin/bash
# Cloud: staged 16 kHz flacs -> raw float32 in $BDC_EPDIR (act.py, sync.py, asr.py, probe.py read *.f32).
# usage: to_f32.sh /mnt/user-data/uploads/Movies/_bdcNN_work
set -e
S="${1:?staged folder}"; D="${BDC_EPDIR:-/home/claude/bdc_ep}"; mkdir -p "$D"
for n in k16 p16 audio16k; do
  [ -f "$S/$n.flac" ] && ffmpeg -v error -y -i "$S/$n.flac" -ac 1 -ar 16000 -f f32le "$D/$n.f32" && echo "$n.f32"
done
