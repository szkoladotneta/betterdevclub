#!/bin/bash
# Finished reel = render + end card + cover + loudness line.
# usage: finalize.sh clipN COVER_T     (run after: render.py clipN, endcard.py EP)
# -> $BDC_OUT/BDC<EP>_rolki/<NAME>.mp4 and <NAME>_cover.jpg  (BDC_OUT default /mnt/user-data/outputs)
set -e
T="$(cd "$(dirname "$0")/.." && pwd)"
c=$1; t=$2
EP=$(python3 -c "import $c; print($c.EP)")
name=$(python3 -c "import $c; print($c.NAME)")
W="${BDC_EPDIR:-/home/claude/bdc_ep}/work"
outdir="${BDC_OUT:-/mnt/user-data/outputs}/BDC${EP}_rolki"; mkdir -p "$outdir"
raw="$W/$c/$name.mp4"; out="$outdir/$name.mp4"; end="${ENDCARD:-$W/endcard$EP.mp4}"
[ -f "$end" ] || { echo "missing end card $end (python3 $T/reels/endcard.py $EP --style ...)"; exit 1; }
ffmpeg -nostdin -hide_banner -loglevel error -y -i "$raw" -i "$end" \
 -filter_complex '[0:v]setsar=1[v0];[1:v]setsar=1[v1];[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]' -map '[v]' -map '[a]' \
 -c:v libx264 -preset veryfast -crf 17 -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
 -c:a aac -b:a 256k -ar 48000 -ac 1 -movflags +faststart "$out"
read L S <<< "$(python3 -c "import $c; print($c.COVER[0].replace(' ','~'), $c.COVER[1])")"
python3 "$T/reels/cover.py" $c $t "${L//\~/ }" "$S" "$outdir/${name}_cover.jpg" > /dev/null 2>&1
ffmpeg -nostats -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' '
echo " $name $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")s $(du -h "$out" | cut -f1)"
