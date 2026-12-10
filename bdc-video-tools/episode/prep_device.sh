#!/bin/bash
# Runs ON THE MAC (device_bash). Audio of the raw Riverside tracks + export for the episode pipeline.
# usage: BDC_EP=51 BDC_KRAW="riverside_kajetan_raw-...mp4" BDC_PRAW="riverside_piotrek_stapp_raw-...mp4" \
#        BDC_EXPORT="riverside_better_dev club #51 - final_...mp4" prep_device.sh
# -> Movies/_bdcNN_work/{k16,p16,audio16k}.flac (ASR, sync) and {k48,p48}.flac (final mix). Stage them, then to_f32.sh in the cloud.
set -e
M="$HOME/mnt/Movies"; O="$M/_bdc${BDC_EP:?}_work"; mkdir -p "$O"
ffmpeg -nostdin -v error -y -i "$M/${BDC_KRAW:?}" -vn -ac 1 -ar 16000 -c:a flac "$O/k16.flac"
ffmpeg -nostdin -v error -y -i "$M/${BDC_PRAW:?}" -vn -ac 1 -ar 16000 -c:a flac "$O/p16.flac"
ffmpeg -nostdin -v error -y -i "$M/${BDC_KRAW}" -vn -ac 1 -ar 48000 -c:a flac "$O/k48.flac"
ffmpeg -nostdin -v error -y -i "$M/${BDC_PRAW}" -vn -ac 1 -ar 48000 -c:a flac "$O/p48.flac"
[ -n "$BDC_EXPORT" ] && ffmpeg -nostdin -v error -y -i "$M/$BDC_EXPORT" -vn -ac 1 -ar 16000 -c:a flac "$O/audio16k.flac"
ls -la "$O"/*.flac
