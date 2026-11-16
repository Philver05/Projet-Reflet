#!/bin/zsh
# Usage : pont/film.sh <nom> [secondes]
# Filme en même temps ce que perçoit la Kinect (couleur, profondeur, masque), l'image calculée et le mur vu par la GoPro,
# puis assemble le tout dans 04_Documentation/captures/<nom>.mp4.
# La fenêtre de contrôle (kinect_vue.py) et la GoPro en « GoPro Connect » doivent être en marche.
PONT=${0:A:h}
NOM=${1:?nom du film manquant}
DUREE=${2:-20}
PRISES=$PONT/vues/film
SORTIE=${PONT:h:h:h}/04_Documentation/captures/$NOM.mp4
mkdir -p $PRISES ${SORTIE:h}
rm -f $PRISES/*(N)

$PONT/oeil.sh film-reglage > /dev/null || exit 1
$PONT/td.sh <<PY
reseau = op('/project1')
for nom, source in (('film_kinect', 'kn_vue_planche'), ('film_lignes', 'lg_finale')):
    prise = reseau.op(nom) or reseau.create(moviefileoutTOP, nom)
    prise.inputConnectors[0].connect(reseau.op(source))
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
# En haut la Kinect (couleur, profondeur, masque), en bas le mur filmé et l'image calculée.
# Les titres viennent de etiquettes.png (film_etiquettes.py)
ffmpeg -loglevel error -y -i $PRISES/film_kinect.mov -i $PRISES/mur.mkv -i $PRISES/film_lignes.mov -i $PONT/etiquettes.png -filter_complex \
  "[0]fps=30,scale=1280:322[haut];[1]fps=30,scale=640:360[mur];[2]fps=30,scale=640:360[lignes];[mur][lignes]hstack[bas];[haut][bas]vstack=shortest=1[film];[film][3]overlay,format=yuv420p" \
  -c:v libx264 -crf 22 -movflags +faststart $SORTIE && echo $SORTIE
