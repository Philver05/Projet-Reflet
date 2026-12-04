#!/bin/zsh
# Premier jet de la version classe. Chaque morceau est ramené à 1152 × 720, 30 i/s, son stéréo 48 kHz, puis tout est collé.
R=$1; S=$2; C=$R/captures; T=$S/classe; mkdir -p $T; n=0
ENC=(-c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2)
VF="scale=1152:720:force_original_aspect_ratio=decrease,pad=1152:720:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"
out(){ n=$((n+1)); o="$T/$(printf %02d $n).mp4"; }
carton(){ out; ffmpeg -v error -y -loop 1 -t $2 -i $S/$1 -f lavfi -t $2 -i anullsrc=r=48000:cl=stereo -vf "fps=30,fade=in:d=0.4,fade=out:st=$(( $2 - 0.5 )):d=0.5,format=yuv420p" $ENC $o; echo "file '$o'" >> $T/liste.txt; }
muet(){ out; ffmpeg -v error -y -ss $2 -t $3 -i $1 -f lavfi -t $3 -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -vf "$VF" $ENC $o; echo "file '$o'" >> $T/liste.txt; }
: > $T/liste.txt
# 1. La version portfolio sans ses cinq vues ni son carton
out; ffmpeg -v error -y -t 46.6 -i $C/montage-portfolio-v1-4-dec.mp4 -af "afade=t=out:st=46.3:d=0.3" $ENC $o; echo "file '$o'" >> $T/liste.txt
# 2. Les cinq vues en continu, 30 s, avec le son de la prise
carton c_coulisses.png 3
out; ffmpeg -v error -y -ss 84.4 -t 30 -i $C/fenetre-version-finale-4-dec.mp4 -ss 84.4 -t 30 -i $C/fenetre-version-finale-image-et-son-4-dec.mp4 -map 0:v -map 1:a -vf "$VF" -af "afade=t=in:d=0.1,afade=t=out:st=29.6:d=0.4" $ENC $o; echo "file '$o'" >> $T/liste.txt
# 3. Le chemin
carton c_oct.png 3
muet $R/rendu/reflet-test-mur.gif 0 8
carton c_nov.png 3
muet $C/eau-vers-lave-16-nov.mp4 3.5 14
muet $C/jeu-des-animaux-16-nov.mp4 6 10
carton c_dec.png 3
carton carton.png 4
ffmpeg -v error -y -f concat -safe 0 -i $T/liste.txt -c copy -movflags +faststart $C/montage-classe-v1-4-dec.mp4
