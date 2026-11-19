#!/bin/zsh
# Usage : pont/eveil.sh
# Empêche le Mac et son écran de se mettre en veille tant que TouchDesigner est ouvert.
# S'arrête tout seul à la fermeture de TouchDesigner. Fermer le capot met quand même le Mac en veille.
PID=$(pgrep -f "TouchDesigner.app/Contents/MacOS/TouchDesigner" | head -1)
[ -z "$PID" ] && echo "TouchDesigner n'est pas ouvert." && exit 1
pkill -f "caffeinate -dimsu -w" 2>/dev/null
nohup caffeinate -dimsu -w $PID >/dev/null 2>&1 &
echo "Veille bloquée tant que TouchDesigner (processus $PID) est ouvert."
