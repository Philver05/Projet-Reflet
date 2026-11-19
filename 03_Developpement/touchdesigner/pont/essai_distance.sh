#!/bin/zsh
# Usage : pont/essai_distance.sh
# Compare, au mur, trois réglages pour quelqu'un qui joue tout près de la Kinect, trente secondes chacun :
# sans rien, avec la fuite qui grandit avec la silhouette, avec une distance minimale de jeu.
# L'essai commence quand une grande silhouette (plus de 120 unités) est vue. Une note annonce chaque manche.
PONT=${0:A:h}
regler() {  # compenser (0 ou 1), trop_pres (part de la portée)
cat <<PY | $PONT/td.sh
import re
p = op('/project1'); m = p.op('sc_meneur').module
p.op('sc_etat').par.value5 = $1
c = p.op('kn_brut_code'); c.text = re.sub(r'#define TROP_PRES [0-9.]+', '#define TROP_PRES $2', c.text)
m.journal.clear(); m.jouer('eclosion_eau')
print('manche réglée')
PY
}
relever() {
echo "m = op('/project1/sc_meneur').module; print(len(m.journal), max([round(v.get('taille', 0)) for v in m.visiteurs] or [0]), len(m.visiteurs))" | $PONT/td.sh
}
for i in {1..60}; do t=$(relever | awk '{print $2}'); [ "${t:-0}" -ge 120 ] && break; sleep 2; done
for manche in "sans rien:0:0.0" "fuite selon la taille:1:0.0" "distance minimale:0:0.44"; do
  nom=${manche%%:*}; reste=${manche#*:}
  regler ${reste%%:*} ${reste#*:} >/dev/null
  tailles=""
  for k in {1..6}; do sleep 5; r=$(relever); tailles="$tailles $(echo $r | awk '{print $2"/"$3}')"; done
  echo "$nom | prises en 30 s : $(echo $r | awk '{print $1}') | taille/personnes toutes les 5 s :$tailles"
done
regler 1 0.0 >/dev/null
echo "Fin : fuite selon la taille remise, pas de distance minimale."
