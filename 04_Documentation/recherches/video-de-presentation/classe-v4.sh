#!/bin/zsh
# Vidéo de classe, version 4 (environ 36 s) : la version 3, avec le carton à code QR de la version en ligne (carton-qr.swift), 6 s, qui reste à l'écran.
# usage : classe-v4.sh dossier-04_Documentation dossier-des-textes
R=$1; S=$2; C=$R/captures; T=$S/morceaux; mkdir -p $T; n=0; : > $T/liste.txt
ENC=(-c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2)
# Image en haut (1152 × 560), bande de texte en bas
HAUT="scale=1152:560:force_original_aspect_ratio=decrease,pad=1152:720:(ow-iw)/2:(560-ih)/2:black,fps=30,setsar=1"
out(){ n=$((n+1)); o="$T/$(printf %02d $n).mp4"; echo "file '$o'" >> $T/liste.txt; }
# source, début, durée, texte, options d'entrée, filtre avant mise en place
plan(){ out; ffmpeg -v error -y ${=5} -ss $2 -t $3 -i $1 -loop 1 -t $3 -i $S/$4 -f lavfi -t $3 -i anullsrc=r=48000:cl=stereo \
  -filter_complex "[0:v]${6:-null},${HAUT}[v];[v][1:v]overlay=0:0,fade=in:d=0.2,fade=out:st=$(( $3 - 0.2 )):d=0.2,format=yuv420p[o]" -map "[o]" -map 2:a -t $3 $ENC $o; }
# 1. Le début de la version portfolio : supernova, sculpture et titre, coulisses, lagon vers abysses
out; ffmpeg -v error -y -t 12.4 -i $C/montage-portfolio-v2-4-dec.mp4 -vf "fade=out:st=12.15:d=0.25" -af "afade=t=out:st=11.9:d=0.5" $ENC $o
# 2. Octobre : les plantes générées par IA, puis les lignes et les animaux dessinés par shader
plan $R/exploration-visuelle/variantes-bioluminescent.jpg 0 3 t3a.png "-loop 1"
plan $C/nage-16-nov.mp4 4 3 t3b.png "" "crop=iw/2:ih*0.47:iw/2:ih*0.53"
# 3. Novembre : la projection au sol en classe, puis la silhouette au mur
plan $C/sol-en-classe-18-nov.jpg 0 3 t4a.png "-loop 1" "hflip,vflip"
plan $C/mur-kinect-de-face-18-nov.jpg 0 3 t4b.png "-loop 1"
# 4. La fin : le cœur de lumière grandit jusqu'à l'éclair, puis le carton
out; ffmpeg -v error -y -ss 71.8 -t 5.4 -i $C/fenetre-version-finale-image-et-son-4-dec.mp4 -vf "fps=30,fade=in:d=0.2,format=yuv420p" -af "afade=t=in:d=0.2,afade=t=out:st=5.1:d=0.3" $ENC $o
out; ffmpeg -v error -y -loop 1 -t 6 -i $S/carton.png -f lavfi -t 6 -i anullsrc=r=48000:cl=stereo -vf "fps=30,fade=in:d=0.3:color=white,format=yuv420p" $ENC $o
ffmpeg -v error -y -f concat -safe 0 -i $T/liste.txt -c copy -movflags +faststart $C/montage-classe-v4-13-dec.mp4
