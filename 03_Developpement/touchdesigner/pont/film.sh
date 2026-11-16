#!/bin/zsh
# Usage : pont/film.sh <nom> [secondes]            tourne puis assemble
#         pont/film.sh <nom> 0 assembler         refait seulement l'assemblage de la dernière prise
# Filme en même temps ce que perçoit la Kinect (couleur, profondeur, masque), l'image calculée et le mur vu par la GoPro,
# puis assemble le tout dans 04_Documentation/captures/<nom>.mp4.
# La fenêtre de contrôle (kinect_vue.py) et la GoPro en « GoPro Connect » doivent être en marche.
PONT=${0:A:h}
NOM=${1:?nom du film manquant}
DUREE=${2:-20}
PRISES=$PONT/vues/film
SORTIE=${PONT:h:h:h}/04_Documentation/captures/$NOM.mp4
mkdir -p $PRISES ${SORTIE:h}

if [ "$3" != "assembler" ]; then
rm -f $PRISES/*(N)
$PONT/oeil.sh film-reglage > /dev/null || exit 1
$PONT/td.sh <<PY
reseau = op('/project1')
for nom, source in (('film_kinect', 'kn_vue_planche'), ('film_lignes', 'lg_finale')):
    prise = reseau.op(nom) or reseau.create(moviefileoutTOP, nom)
    prise.inputConnectors[0].connect(reseau.op(source))
    # Motion JPEG : le H.264 accéléré demande une licence commerciale. 30 images par seconde suffisent au film
    prise.par.videocodec = 'mjpa'
    prise.par.fps = 30
    prise.par.file = '$PRISES/' + nom + '.mov'
    prise.par.record = True
print('Tournage lancé pour $DUREE secondes')
PY
# La durée est comptée par l'horloge : les dates du flux de la GoPro ne partent pas de zéro et -t arrête tout de suite
timeout -s INT $DUREE ffmpeg -loglevel fatal -y -fflags nobuffer -i "udp://@:8554?overrun_nonfatal=1&fifo_size=5000000" -map 0:v:0 -an -c:v libx264 -preset ultrafast -crf 20 $PRISES/mur.mkv
$PONT/td.sh <<'PY'
for nom in ('film_kinect', 'film_lignes'):
    op('/project1/' + nom).par.record = False
print('Tournage arrêté')
PY
sleep 2
fi
# En haut la Kinect (couleur, profondeur, masque), en bas le mur filmé et l'image calculée.
# Les titres viennent de etiquettes.png (film_etiquettes.py)
# TouchDesigner écrit une image par image calculée, pas par instant : ses films n'ont pas la durée réelle.
# On les ramène à la durée du film de la GoPro, qui, lui, suit l'horloge
duree_de() { ffprobe -v error -show_entries format=duration -of csv=p=0 $1 }
RYTHME_KINECT=$(( $(duree_de $PRISES/mur.mkv) / $(duree_de $PRISES/film_kinect.mov) ))
RYTHME_LIGNES=$(( $(duree_de $PRISES/mur.mkv) / $(duree_de $PRISES/film_lignes.mov) ))
ffmpeg -loglevel error -y -i $PRISES/film_kinect.mov -i $PRISES/mur.mkv -i $PRISES/film_lignes.mov -i $PONT/etiquettes.png -filter_complex \
  "[0]setpts=PTS*$RYTHME_KINECT,fps=30,scale=1280:322[haut];[1]fps=30,scale=640:360[mur];[2]setpts=PTS*$RYTHME_LIGNES,fps=30,scale=640:360[lignes];[mur][lignes]hstack[bas];[haut][bas]vstack=shortest=1[film];[film][3]overlay,format=yuv420p" \
  -c:v libx264 -crf 22 -movflags +faststart $SORTIE && echo $SORTIE
