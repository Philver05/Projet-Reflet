#!/bin/zsh
# Usage : pont/voir.sh [oeil] [nom]
# Saisit une image d'un œil de TouchDesigner (nœud oeil_<oeil>, créé par yeux_setup.py) dans pont/vues/<nom>.jpg.
# Sans argument : liste les yeux. Exemples : pont/voir.sh osmo   pont/voir.sh iphone mur-de-face
# Tout autre nœud TOP marche aussi : pont/voir.sh lg_finale   pont/voir.sh kn_kinect
PONT=${0:A:h}
OEIL=$1
NOM=${2:-oeil-$OEIL}
if [ -z "$OEIL" ]; then
$PONT/td.sh <<'PY'
for o in op('/project1').ops('oeil_*'):
    print(f'{o.name[5:]:14} {o.width}x{o.height}  {o.comment}')
PY
exit 0
fi
# La GoPro passe par son API : on démarre son mode webcam avant de lire le flux
[ $OEIL = gopro ] && { $PONT/oeil.sh gopro-reveil > /dev/null || exit 1; echo "op('/project1/oeil_gopro').par.active = True" | $PONT/td.sh > /dev/null; }
mkdir -p $PONT/vues
# Un œil que personne ne regarde ne calcule pas : on le force d'une image à l'autre, le temps que la caméra livre
# une vraie image (attendre dans TouchDesigner même bloquerait la caméra)
for essai in {1..8}; do
REPONSE=$($PONT/td.sh <<PY
noeud = op('/project1/oeil_$OEIL') or op('/project1/$OEIL')
if noeud is None:
    print('ŒIL INTROUVABLE : $OEIL (lancer yeux_setup.py, puis pont/voir.sh sans argument pour la liste)')
else:
    noeud.cook(force=True)
    if noeud.width > 300:
        noeud.save('$PONT/vues/$NOM.jpg')
        print('$PONT/vues/$NOM.jpg', f'({noeud.width}x{noeud.height})')
    else:
        print('ATTENTE', noeud.errors() or noeud.warnings())
PY
)
case "$REPONSE" in ATTENTE*) sleep 0.5;; *) echo "$REPONSE"; exit 0;; esac
done
echo "AUCUNE IMAGE de $OEIL : caméra en veille ou débranchée. ${REPONSE#ATTENTE }"
