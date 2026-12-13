#!/bin/zsh
# Version portfolio 3 : la version 2, avec un carton de fin de 6 s qui porte le code QR de la version en ligne (carton-qr.swift) et reste à l'écran. Temps en secondes de la prise de 16 h 28.
# usage : monter-v3.sh image-et-son.mp4 cinq-vues.mp4 dossier-des-textes sortie.mp4
A=$1; B=$2; S=$3; OUT=$4
v(){ echo "[0:v]trim=$1:$2,setpts=PTS-STARTPTS,fps=30,format=yuv420p[$3]"; }
a(){ d=$(( $2 - $1 )); echo "[0:a]atrim=$1:$2,asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st=$(( d - 0.12 )):d=0.12[$3]"; }
F="$(v 76.20 78.40 v1);$(a 76.20 78.40 a1);"                       # 1 la supernova explose
F+="$(v 85.40 88.00 v2b);$(a 85.40 88.00 a2);"                     # 2 le corps en sculpture, titre
F+="[2:v]format=rgba,fade=in:st=0.2:d=0.4:alpha=1,fade=out:st=2.1:d=0.4:alpha=1[tt];[v2b][tt]overlay=0:0:shortest=1,format=yuv420p[v2];"
F+="[1:v]trim=88.00:90.60,setpts=PTS-STARTPTS,fps=30,scale=1152:614,pad=1152:720:0:53,format=yuv420p[v3];$(a 88.00 90.60 a3);"  # 3 la même action, vue des coulisses
F+="$(v 109.60 114.60 v5);$(a 109.60 114.60 a5);"                  # 4 perles du lagon, série, bulle dorée percée : les abysses
F+="$(v 6.60 10.60 v6);$(a 6.60 10.60 a6);"                        # 6 à deux : l'aurore s'ouvre sur la nuit
F+="$(v 41.80 45.40 v7);$(a 41.80 45.40 a7);"                      # 7 bras ouverts, série
F+="$(v 71.80 77.20 v8);[0:a]atrim=71.80:77.20,asetpts=PTS-STARTPTS,afade=t=in:d=0.06[a8];"   # 8 le cœur grandit, coupe sur l'éclair
F+="[3:v]fps=30,format=yuv420p[c];[v8][c]xfade=transition=fade:duration=0.3:offset=5.1[v89];[4:a]atrim=0:6[s];[a8][s]acrossfade=d=0.3[a89];"
F+="[v1][a1][v2][a2][v3][a3][v5][a5][v6][a6][v7][a7][v89][a89]concat=n=7:v=1:a=1[vv][a];[vv]null[v]"
ffmpeg -v error -y -i $A -i $B -loop 1 -t 3 -i $S/titre.png -loop 1 -t 6 -i $S/carton.png -f lavfi -t 6 -i anullsrc=r=48000:cl=stereo \
  -filter_complex "$F" -map "[v]" -map "[a]" -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart $OUT
