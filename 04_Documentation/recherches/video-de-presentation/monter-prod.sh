#!/bin/zsh
# Vidéo de classe sur une prod (version 10) : les temps forts de l'image tombent sur les coups de basse.
# usage : monter-prod.sh image-et-son.mp4 cinq-vues.mp4 titre.png carton.png musique.wav effets.wav sortie.mp4 mur.mkv
# La musique (« Space Coupe », Prod. Kiwi) n'est pas libre de droits : la vidéo reste pour la classe,
# et le fichier de musique ne va pas dans le dépôt. effets.wav vient de bruitages-prod.py.
# Mesure 2,475 s (97 battements par minute). La basse entre à 9,96 s de la musique = 2,475 s du film.
A=$1; B=$2; TITRE=$3; CARTON=$4; M=$5; FX=$6; OUT=$7; MUR=$8
v(){ echo "[0:v]trim=$1:$2,setpts=PTS-STARTPTS,fps=30,format=yuv420p[$3]"; }
# avance lente : de 1 à 1+$4 sur la durée du plan, centrée sur ($5, $6) en parts de l'image
avance(){ d=$(( $2 - $1 )); echo "[0:v]trim=$1:$2,setpts=PTS-STARTPTS,fps=30,scale=w='2*trunc(576*(1+$4*t/$d))':h='2*trunc(360*(1+$4*t/$d))':eval=frame,crop=1152:720:'(iw-1152)*$5':'(ih-720)*$6',format=yuv420p[$3]"; }
# plan rapproché : fenêtre fixe de largeur $4 à partir de ($5, $6)
serre(){ h=$(( $4 * 720 / 1152 )); echo "[0:v]trim=$1:$2,setpts=PTS-STARTPTS,fps=30,crop=$4:$h:$5:$6,scale=1152:720:flags=lanczos,format=yuv420p[$3]"; }
a(){ d=$(( $2 - $1 )); echo "[0:a]atrim=$1:$2,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=$(( d - 0.06 )):d=0.06[$3]"; }
F="$(avance 86.060 88.535 p1 0.07 0.45 0.75);$(a 86.060 88.535 a1);"        # 1 l'attente : seul dans l'aquarium, deux bulles percées, le titre
F+="[2:v]format=rgba,fade=in:st=0.15:d=0.4:alpha=1,fade=out:st=1.95:d=0.4:alpha=1[tt];[p1][tt]overlay=0:0:shortest=1,format=yuv420p[v1];"
F+="[1:v]trim=88.535:89.475,setpts=PTS-STARTPTS,fps=30,scale=1152:614,pad=1152:720:0:53,format=yuv420p[v2];$(a 88.535 89.475 a2);"   # 2 la basse entre sur la bulle percée : les coulisses, même geste
F+="[7:v]trim=89.475:91.005,setpts=PTS-STARTPTS,fps=30,crop=1024:640:34:0,scale=1152:720:flags=lanczos,format=yuv420p[v2b];$(a 89.475 91.005 a2b);"   # 2 bis deuxième coup de basse : le mur filmé dans le hall, pris dans le rush de la caméra (plus net)
F+="$(avance 110.100 113.550 v3 0.10 0.55 0.70);$(a 110.100 113.550 a3);"    # 3 la série réussie sur la coupe, la bulle dorée sur le temps, les abysses
F+="$(serre 114.130 115.630 v4 824 0 205);$(a 114.130 115.630 a4);"          # 4 coup de basse : les méduses de près
F+="[0:v]trim=115.630:118.730,setpts=(PTS-STARTPTS)/1.25,fps=30,format=yuv420p[v5];[0:a]atrim=115.630:118.730,asetpts=PTS-STARTPTS,atempo=1.25,afade=t=in:d=0.04,afade=t=out:st=2.40:d=0.06[a5];"                        # 5 coup de basse sur la bulle dorée des abysses
F+="$(v 6.690 9.160 v6);$(a 6.690 9.160 a6);"                                # 6 les cymbales entrent : à deux, l'aurore percée sur le coup de basse
F+="$(serre 44.085 45.940 v7 854 290 186);$(a 44.085 45.940 a7);"            # 7 la nuit étoilée de près, la série sur le coup de basse
F+="$(v 74.050 77.135 v8);[0:a]atrim=74.050:77.135,asetpts=PTS-STARTPTS,afade=t=in:d=0.04[a8];"   # 8 le cœur de lumière bat sur le coup de basse
# 9 la supernova éclate sur le dernier coup de basse, au ralenti jusqu'à l'arrêt de la musique
F+="[0:v]trim=77.135:78.385,setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1268:792,crop=1152:720,format=yuv420p[v9];[0:a]atrim=77.135:78.385,asetpts=PTS-STARTPTS,apad=whole_dur=2.5,afade=t=out:st=1.0:d=0.25[a9];"
F+="[3:v]fps=30,format=yuv420p[c];[v9][c]xfade=transition=fade:duration=0.35:offset=2.15[v9c];[4:a]atrim=0:5.2[s];[a9][s]acrossfade=d=0.3[a9c];"
F+="[v1][a1][v2][a2][v2b][a2b][v3][a3][v4][a4][v5][a5][v6][a6][v7][a7][v8][a8][v9c][a9c]concat=n=10:v=1:a=1[vv][jeu];[vv]fade=in:d=0.35[v];"
# La musique : l'attente et quatre mesures (7,485 à 19,86), les quatre mesures avec cymbales (29,76 à 39,66), puis la pause sous le carton.
F+="[5:a]atrim=7.485:19.865,asetpts=PTS-STARTPTS[m1];[5:a]atrim=29.755:46.2,asetpts=PTS-STARTPTS[m2];[m1][m2]acrossfade=d=0.01:c1=tri:c2=tri,highpass=f=28,volume=-4.5dB,afade=t=in:d=0.3,afade=t=out:st=25.4:d=2.0[mus];"
F+="[jeu]highpass=f=180,volume=-8dB[bas];[mus][bas][6:a]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.84:attack=3:release=80:level=false[a]"
ffmpeg -v error -y -i $A -i $B -loop 1 -t 3 -i $TITRE -loop 1 -t 5.6 -i $CARTON -f lavfi -t 5.6 -i anullsrc=r=48000:cl=stereo -i $M -i $FX -i $MUR \
  -filter_complex "$F" -map "[v]" -map "[a]" -t 27.4 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart $OUT
