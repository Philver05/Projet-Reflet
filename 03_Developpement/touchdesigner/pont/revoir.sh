#!/bin/zsh
# Usage : pont/revoir.sh [secondes] [nom]
# Relit les dernières secondes du journal continu (journal_setup.py) : le résumé des relevés, puis une planche des images
# du mur (Osmo) et de la Kinect, écrite dans pont/vues/<nom>.jpg (par défaut revue.jpg).
PONT=${0:A:h}
DUREE=${1:-60}
NOM=${2:-revue}
JOURNAL=$PONT/journal.csv
[ -f $JOURNAL ] || { echo "Pas de journal : lancer journal_setup.py"; exit 1; }
LIGNES=$(( DUREE * 2 ))
echo "Les $DUREE dernières secondes (heure ; cadence ; personnes ; masque % ; œil x y z ; vu) :"
tail -n $LIGNES $JOURNAL | awk -F';' '
  { n++; c+=$2; if ($3>p) p=$3; if ($4>m) m=$4; if ($8==1) v++; if (n%10==1) print "  " $0 }
  END { if (n) printf "Résumé : cadence moyenne %.1f, au plus %d personne(s), masque au plus %.1f %%, tête vue %d fois sur %d relevés\n", c/n, p, m, v, n }'
# Les images des dernières secondes, en planche : une rangée Osmo, une rangée Kinect
IMAGES=$PONT/vues/journal
MUR=(${(f)"$(ls -t $IMAGES/*_mur.jpg 2>/dev/null | head -n $(( DUREE / 2 )) | tail -r | awk 'NR%2==1' | tail -n 8)"})
[ ${#MUR} -eq 0 ] && { echo "Aucune image dans le journal"; exit 0; }
LISTE=$(mktemp)
for f in $MUR; do echo "file '$f'" >> $LISTE; done
ffmpeg -loglevel error -y -f concat -safe 0 -i $LISTE -vf "scale=270:480,tile=8x1" -frames:v 1 $PONT/vues/$NOM.jpg && echo "Planche : $PONT/vues/$NOM.jpg (de gauche à droite, du plus ancien au plus récent)"
rm -f $LISTE
