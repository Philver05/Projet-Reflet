#!/bin/zsh
# Usage : pont/td.sh < commande.py
# Dépose la commande pour le guetteur de TouchDesigner (pont_setup.py) et affiche sa réponse.
PONT=${0:A:h}
rm -f $PONT/sortie.txt
cat > $PONT/commande.tmp && mv $PONT/commande.tmp $PONT/commande.py
for essai in {1..40}; do [ -f $PONT/sortie.txt ] && break; sleep 0.5; done
[ -f $PONT/sortie.txt ] && cat $PONT/sortie.txt || echo "PAS DE RÉPONSE (TouchDesigner figé ou pont fermé)"
