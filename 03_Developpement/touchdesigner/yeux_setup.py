"""Fait de chaque caméra branchée un nœud « œil » dans TouchDesigner (préfixe oeil_).

Toute caméra que le Mac voit comme une webcam devient un Video Device In TOP :
DJI Osmo Pocket 3 en mode webcam (oeil_osmo), iPhone par Continuité (oeil_iphone), caméra du MacBook (oeil_macbook).
La GoPro HERO13 en « GoPro Connect » envoie son image par le câble en UDP : elle devient un Video Stream In TOP
(oeil_gopro) une fois son mode webcam démarré par pont/oeil.sh.

exec(open(project.folder + '/yeux_setup.py', encoding='utf-8').read())

Relancer après avoir branché ou débranché une caméra. Les nœuds ne calculent que si quelqu'un les lit :
pont/voir.sh, pont/film.sh et la fenêtre de contrôle les font calculer quand il faut.
Pour lister les yeux : print([o.name for o in op('/project1').ops('oeil_*')])
"""

import re

# Nom court donné à une caméra d'après le nom que lui donne le Mac
NOMS_CONNUS = (
    ('osmo', 'osmo'),
    ('macbook', None),             # inutile : l'Osmo filme mieux (décision de Philippe, 1er déc.)
    ('vue du bureau', None),       # la « Vue du bureau » du MacBook n'est pas une vraie caméra
    ('obs virtual', None),
    ('gopro', 'gopro_webcam'),
    ('iphone', None),
    ('p!v', None),                 # l'iPhone de Philippe porte son nom à lui ; inutile à côté de l'Osmo
)
# Port du flux de la GoPro (API filaire, voir pont/oeil.sh)
FLUX_GOPRO = 'udp://@:8554'
PLACE_X, PLACE_Y = -1400, -800

reseau = op('/project1')


def nom_court(libelle):
    bas = libelle.lower()
    for cle, nom in NOMS_CONNUS:
        if cle in bas:
            return nom
    # Une caméra inconnue n'est pas ajoutée : chaque Video Device In actif capture en continu et coûte de la cadence
    return None


# Les caméras vues par le Mac, lues dans la liste d'un Video Device In temporaire
sonde = reseau.create(videodeviceinTOP, 'oeil_sonde')
cameras = list(zip(sonde.par.device.menuNames, sonde.par.device.menuLabels))
sonde.destroy()

yeux = []
for rang, (identifiant, libelle) in enumerate(cameras):
    nom = nom_court(libelle)
    if nom is None:
        continue
    oeil = reseau.op('oeil_' + nom) or reseau.create(videodeviceinTOP, 'oeil_' + nom)
    oeil.par.device = identifiant
    oeil.nodeX, oeil.nodeY = PLACE_X, PLACE_Y - 150 * rang
    oeil.comment = libelle
    yeux.append((oeil.name, libelle))

# La GoPro : toujours présente, elle ne reçoit une image que si pont/oeil.sh a démarré son mode webcam
gopro = reseau.op('oeil_gopro') or reseau.create(videostreaminTOP, 'oeil_gopro')
gopro.par.url = FLUX_GOPRO
# En veille tant qu'on ne la demande pas : sans flux, le nœud cherchait à se connecter et bloquait 225 ms par image
# (cadence tombée de 60 à 20 au hall, 1er déc.). pont/voir.sh gopro l'allume
gopro.par.active = False
gopro.nodeX, gopro.nodeY = PLACE_X + 200, PLACE_Y
gopro.comment = 'GoPro HERO13 (GoPro Connect, flux UDP 8554)'
yeux.append((gopro.name, gopro.comment))

# Les yeux qui ne correspondent plus à aucune caméra branchée sont retirés
gardes = {nom for nom, _ in yeux}
for ancien in reseau.ops('oeil_*'):
    if ancien.name not in gardes:
        ancien.destroy()

for nom, libelle in yeux:
    print(f'{nom:18} {libelle}')
