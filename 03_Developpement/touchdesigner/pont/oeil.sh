#!/bin/zsh
# Usage : pont/oeil.sh [nom]
# L'œil de Claude : saisit une image de la GoPro (HERO13 en USB, réglée sur « GoPro Connect ») dans pont/vues/<nom>.jpg.
# La GoPro ouvre un réseau par le câble. Son adresse finit par .51 sur le même réseau que le Mac.
PONT=${0:A:h}
NOM=${1:-oeil}
ADRESSE_MAC=$(ifconfig | awk '/inet 172\.2[0-9]\.1[0-9][0-9]\./ {print $2; exit}')
[ -z "$ADRESSE_MAC" ] && { echo "GoPro introuvable : câble USB débranché, ou connexion USB restée sur MTP"; exit 1; }
GOPRO=${ADRESSE_MAC%.*}.51
# État 2 = le flux webcam est déjà lancé. Sinon on le démarre en 720p, champ linéaire
curl -s -m 4 "http://$GOPRO:8080/gopro/webcam/status" | grep -q '"status": 2' \
  || { curl -s -m 5 "http://$GOPRO:8080/gopro/webcam/start?res=7&fov=4" > /dev/null; sleep 3; }
mkdir -p $PONT/vues
# Les deux premières secondes du flux servent à attendre une image complète
timeout 20 ffmpeg -loglevel fatal -y -fflags nobuffer -i "udp://@:8554?overrun_nonfatal=1&fifo_size=5000000" -ss 2 -frames:v 1 $PONT/vues/$NOM.jpg \
  && echo "$PONT/vues/$NOM.jpg" || { echo "Aucune image reçue de la GoPro"; exit 1; }
