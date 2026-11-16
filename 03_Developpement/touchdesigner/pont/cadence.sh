#!/bin/zsh
# Usage : pont/cadence.sh [secondes]
# Mesure la vraie cadence de TouchDesigner : le nombre d'images calculées pendant une durée d'horloge.
PONT=${0:A:h}
DUREE=${1:-4}
lire() { $PONT/td.sh <<'PY'
import time
print(absTime.frame, time.time())
PY
}
A=($(lire)); sleep $DUREE; B=($(lire))
echo "$(( (B[1] - A[1]) / (B[2] - A[2]) )) images par seconde"
