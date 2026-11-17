#!/bin/zsh
# Usage : pont/cadence.sh [secondes]
# Mesure la vraie cadence de TouchDesigner : le nombre d'images réellement calculées par seconde d'horloge.
# absTime.frame ne convient pas : il suit l'horloge même quand des images sont sautées. On compte donc les
# passages d'un Execute DAT (pont/compteur), posé par ce script s'il manque.
PONT=${0:A:h}
DUREE=${1:-4}
lire() { $PONT/td.sh <<'PY'
import time
compteur = op('/project1/pont/compteur')
if compteur is None:
    compteur = op('/project1/pont').create(executeDAT, 'compteur')
    compteur.text = "IMAGES = [0]\n\ndef onFrameStart(frame):\n    IMAGES[0] += 1\n    return\n"
    compteur.par.framestart = True
    compteur.par.active = True
print(compteur.module.IMAGES[0], time.time())
PY
}
lire > /dev/null; sleep 1
A=($(lire)); sleep $DUREE; B=($(lire))
printf "%.1f images calculées par seconde\n" $(( (B[1] - A[1]) / (B[2] - A[2]) ))
