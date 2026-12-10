#!/bin/bash
# Runs ON THE MAC (device_bash). Cuts one reel window from the separate Riverside tracks as a synthetic 50/50 split
# (left = Piotrek, right = Kajetan) + mixed mono audio + solo audio per speaker (for trk='K'|'P' in SEGS).
# usage: cutwin.sh NAME START LEN      (START on the export axis = Piotrek's track)
# env (set per episode, values below = #50):
#   BDC_WORKDIR  output dir             default: $HOME/mnt/Movies/_bdcNN_work/win (needs BDC_EP)
#   BDC_KRAW / BDC_PRAW                 raw track files (riverside_<person>_raw-video-cfr_...mp4)
#   BDC_KOFF=0.083333                   Kajetan raw = T - KOFF (#50: exactly 2 frames late in the export)
#   BDC_KGAIN_DB=4.9                    speech level match K vs P
#   BDC_KCROP=558 BDC_PCROP=376         x of the 960x1080 crop (faces centred; check on a contact sheet)
# Keep each call well under the 180 s device_bash limit: ~110 s of window per call (2.2x realtime at crf 15 veryfast).
set -e
M="$HOME/mnt/Movies"
O="${BDC_WORKDIR:-$M/_bdc${BDC_EP:?set BDC_EP or BDC_WORKDIR}_work/win}"
K="${BDC_KRAW:?set BDC_KRAW (Kajetan raw track)}"
P="${BDC_PRAW:?set BDC_PRAW (Piotrek raw track)}"
KOFF="${BDC_KOFF:-0.083333}"; KG="${BDC_KGAIN_DB:-4.9}"; KX="${BDC_KCROP:-558}"; PX="${BDC_PCROP:-376}"
N=$1; S=$2; L=$3
mkdir -p "$O"
KS=$(python3 -c "print(f'{$S-$KOFF:.6f}')")
# -t on every input AND output: otherwise the second output (flac) runs to the end of the 50-minute file
ffmpeg -nostdin -v error -y -ss $KS -t $L -i "$K" -ss $S -t $L -i "$P" -filter_complex \
  "[1:v]crop=960:1080:$PX:0[p];[0:v]crop=960:1080:$KX:0[k];[p][k]hstack=2,format=yuv420p[v];[0:a]aresample=48000,volume=${KG}dB[ka];[1:a]aresample=48000[pa];[ka][pa]amix=inputs=2:normalize=0:duration=shortest,aformat=channel_layouts=mono[a]" \
  -map "[v]" -c:v libx264 -preset veryfast -threads 4 -crf 15 -an -t $L "$O/$N.mp4" -map "[a]" -c:a flac -ar 48000 -ac 1 -t $L "$O/$N.flac"
ffmpeg -nostdin -v error -y -ss $KS -t $L -i "$K" -vn -af "aresample=48000,volume=${KG}dB" -ac 1 -c:a flac "$O/${N}_K.flac"
ffmpeg -nostdin -v error -y -ss $S -t $L -i "$P" -vn -af "aresample=48000" -ac 1 -c:a flac "$O/${N}_P.flac"
echo "$N $S $L ok"
