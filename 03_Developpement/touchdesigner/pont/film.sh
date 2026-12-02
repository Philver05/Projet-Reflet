#!/bin/zsh
# Usage : pont/film.sh <nom> [secondes]            tourne puis assemble
#         pont/film.sh <nom> 0 assembler         refait seulement l'assemblage de la dernière prise
#         OEIL=osmo pont/film.sh <nom> [secondes]  le mur est filmé par un autre œil (yeux_setup.py) :
#                                                  osmo, iphone, macbook… (pont/voir.sh sans argument les liste)
# Filme en même temps ce que perçoit la Kinect (couleur, profondeur, masque), l'image calculée et le mur vu par la caméra,
# puis assemble le tout dans 04_Documentation/captures/<nom>.mp4.
# La fenêtre de contrôle (kinect_vue.py) doit être en marche, et la GoPro en « GoPro Connect » ou l'Osmo en webcam.
PONT=${0:A:h}
NOM=${1:?nom du film manquant}
DUREE=${2:-20}
PRISES=$PONT/vues/film
OEIL=${OEIL:-gopro}
# L'image calculée filmée : lg_finale (jeu des animaux) ou fe_finale (la fenêtre). Par défaut, ce que montre le projecteur
SCENE=${SCENE:-$(echo "print(op('/project1/window1').par.winop.eval().split('/')[-1])" | $PONT/td.sh | tail -1)}
SORTIE=${PONT:h:h:h}/04_Documentation/captures/$NOM.mp4
mkdir -p $PRISES ${SORTIE:h}

if [ "$3" != "assembler" ]; then
rm -f $PRISES/*(N)
if [ $OEIL != gopro ]; then
# L'œil est lu par TouchDesigner (qui a l'accès aux caméras) et enregistré comme les deux autres vues
$PONT/voir.sh $OEIL film-reglage | grep -q '\.jpg' || { echo "Œil $OEIL sans image : relancer yeux_setup.py, vérifier la caméra (pont/voir.sh)"; exit 1; }
SOURCES="('film_kinect', 'kn_vue_planche'), ('film_lignes', '$SCENE'), ('film_mur', 'oeil_$OEIL')"
else
$PONT/oeil.sh film-reglage > /dev/null || exit 1
SOURCES="('film_kinect', 'kn_vue_planche'), ('film_lignes', '$SCENE')"
fi
$PONT/td.sh <<PY
reseau = op('/project1')
for nom, source in ($SOURCES,):
    prise = reseau.op(nom) or reseau.create(moviefileoutTOP, nom)
    prise.inputConnectors[0].connect(reseau.op(source))
    # Motion JPEG : le H.264 accéléré demande une licence commerciale. 30 images par seconde suffisent au film
    prise.par.videocodec = 'mjpa'
    prise.par.fps = 30
    prise.par.file = '$PRISES/' + nom + '.mov'
    prise.par.record = True
print('Tournage lancé pour $DUREE secondes')
PY
if [ $OEIL != gopro ]; then
sleep $DUREE
else
# La durée est comptée par l'horloge : les dates du flux de la GoPro ne partent pas de zéro et -t arrête tout de suite
timeout -s INT $DUREE ffmpeg -loglevel fatal -y -fflags nobuffer -i "udp://@:8554?overrun_nonfatal=1&fifo_size=5000000" -map 0:v:0 -an -c:v libx264 -preset ultrafast -crf 20 $PRISES/mur.mkv
fi
$PONT/td.sh <<'PY'
for nom in ('film_kinect', 'film_lignes', 'film_mur'):
    if op('/project1/' + nom) is not None:
        op('/project1/' + nom).par.record = False
print('Tournage arrêté')
PY
sleep 2
fi
# En haut la Kinect (couleur, profondeur, masque), en bas le mur filmé et l'image calculée.
# Les titres viennent de etiquettes.png (film_etiquettes.py)
# TouchDesigner écrit une image par image calculée, pas par instant : ses films n'ont pas la durée réelle.
# On les ramène à la durée du film de la GoPro, qui, lui, suit l'horloge
# Avec un œil de TouchDesigner, aucun film ne suit l'horloge : la durée de référence est celle demandée
duree_de() { ffprobe -v error -show_entries format=duration -of csv=p=0 $1 }
if [ -f $PRISES/film_mur.mov ]; then
  MUR=$PRISES/film_mur.mov; REFERENCE=$DUREE
  [ "$3" = "assembler" ] && REFERENCE=$(cat $PRISES/duree 2>/dev/null || echo $DUREE)
  echo $REFERENCE > $PRISES/duree
  RYTHME_MUR=$(( $REFERENCE.0 / $(duree_de $MUR) ))
else
  MUR=$PRISES/mur.mkv; REFERENCE=$(duree_de $MUR); RYTHME_MUR=1
fi
RYTHME_KINECT=$(( $REFERENCE / $(duree_de $PRISES/film_kinect.mov) ))
RYTHME_LIGNES=$(( $REFERENCE / $(duree_de $PRISES/film_lignes.mov) ))
# Le mur est ramené à 640×360 sans déformation : une caméra tenue en vertical garde ses proportions, bordée de noir
ffmpeg -loglevel error -y -i $PRISES/film_kinect.mov -i $MUR -i $PRISES/film_lignes.mov -i $PONT/etiquettes.png -filter_complex \
  "[0]setpts=PTS*$RYTHME_KINECT,fps=30,scale=1280:322[haut];[1]setpts=PTS*$RYTHME_MUR,fps=30,scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2[mur];[2]setpts=PTS*$RYTHME_LIGNES,fps=30,scale=640:360[lignes];[mur][lignes]hstack[bas];[haut][bas]vstack=shortest=1[film];[film][3]overlay,format=yuv420p" \
  -c:v libx264 -crf 22 -movflags +faststart $SORTIE && echo $SORTIE
