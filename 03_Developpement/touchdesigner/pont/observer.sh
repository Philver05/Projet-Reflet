#!/bin/zsh
# Usage : pont/observer.sh [nombre] [secondes entre deux]
# Observe l'installation : à chaque passage, l'état du jeu, la cadence réelle, une image du mur et l'image calculée.
# Assemble le tout dans pont/vues/observation.jpg (le mur à gauche, l'image calculée à droite, un passage par ligne).
PONT=${0:A:h}
NOMBRE=${1:-4}
PAUSE=${2:-6}
V=$PONT/vues
for i in $(seq 1 $NOMBRE); do
$PONT/oeil.sh obs-$i-mur > /dev/null
$PONT/td.sh <<PY
import math, time
m = op('/project1/sc_meneur').module; c = op('/project1/pont/compteur').module.IMAGES[0]
avant = getattr(m, 'releve', (c, time.time())); m.releve = (c, time.time())
op('/project1/lg_finale').save('$V/obs-$i-sortie.jpg')
grands = [(m.ESPECES[h['espece']], round(h['souffle'], 2)) for h in m.habitants if h['etage'] > 0 and m.est_visible(h)]
print($i, '|', round((c - avant[0]) / max(time.time() - avant[1], 0.01)), 'ips | visiteurs', [(round(p['x']), round(p['y']), p['repos']) for p in m.visiteurs],
      '| filets', [round(math.hypot(a['x'] - b['x'], a['y'] - b['y'])) for a, b, f in m.filets], '| étage', m.etat['etage'], 'prises', m.etat['prises'],
      '| grands', grands, '| fleurs', len(m.fleurs), '| chaleur', round(m.etat['chaleur'], 2), '| prises en tout', len(m.journal), '| bestiaire', sorted(m.bestiaire),
      '| erreurs', op('/project1/sc_meneur').errors() or 'aucune')
PY
ffmpeg -loglevel error -y -i $V/obs-$i-mur.jpg -i $V/obs-$i-sortie.jpg -filter_complex "[0]crop=800:450:240:40,scale=640:360[a];[1]scale=640:360[b];[a][b]hstack" $V/obs-$i.jpg
sleep $PAUSE
done
ffmpeg -loglevel error -y $(for i in $(seq 1 $NOMBRE); do echo -n "-i $V/obs-$i.jpg "; done) -filter_complex "vstack=inputs=$NOMBRE" $V/observation.jpg
