#!/bin/zsh
# Premier jet portfolio. Plans : début fin (secondes de la prise de 16 h 28)
A=$1; B=$2; S=$3; OUT=$4
v(){ echo "[0:v]trim=$1:$2,setpts=PTS-STARTPTS,fps=30,format=yuv420p[$3]"; }
a(){ d=$(( $2 - $1 )); echo "[0:a]atrim=$1:$2,asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=$(( d - 0.15 )):d=0.15[$3]"; }
F="$(v 75.50 78.30 v1);$(a 75.50 78.30 a1);"
F+="$(v 84.40 95.30 v2b);$(a 84.40 95.30 a2);"
F+="[2:v]format=rgba,fade=in:st=0.7:d=0.6:alpha=1,fade=out:st=3.6:d=0.6:alpha=1[tt];[v2b][tt]overlay=0:0:shortest=1,format=yuv420p[v2];"
F+="$(v 108.00 118.50 v3);$(a 108.00 118.50 a3);"
F+="$(v 4.60 13.40 v4);$(a 4.60 13.40 a4);"
F+="$(v 65.60 79.60 v5);$(a 65.60 79.60 a5);"
F+="[v4][v5]xfade=transition=fade:duration=0.4:offset=8.4[v45];[a4][a5]acrossfade=d=0.4[a45];"
F+="[1:v]trim=93:99,setpts=PTS-STARTPTS,fps=30,scale=1152:614,pad=1152:720:0:53,format=yuv420p[v6];$(a 93.00 99.00 a6);"
F+="[3:v]fps=30,fade=in:d=0.5,fade=out:st=3.2:d=0.8,format=yuv420p[v7];[4:a]atrim=0:4[a7];"
F+="[v1][a1][v2][a2][v3][a3][v45][a45][v6][a6][v7][a7]concat=n=6:v=1:a=1[v][a]"
ffmpeg -v error -y -i $A -i $B -loop 1 -t 11 -i $S/titre.png -loop 1 -t 4 -i $S/carton.png -f lavfi -t 4 -i anullsrc=r=48000:cl=stereo \
  -filter_complex "$F" -map "[v]" -map "[a]" -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart $OUT
