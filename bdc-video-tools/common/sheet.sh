#!/bin/sh
# contact sheet of a rendered mp4: every $2 s, 6 columns
ffmpeg -v error -y -i "$1" -vf "fps=1/$2,scale=270:480,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.5,tile=6x5" -frames:v 1 "$3"
