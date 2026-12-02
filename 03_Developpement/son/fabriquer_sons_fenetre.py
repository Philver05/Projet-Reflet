"""Fabrique par synthèse les sons de « La fenêtre » (l'aquarium au mur), dans 03_Developpement/son/sons/fenetre/.

Mêmes outils et même gamme (ré mi fa dièse la si) que fabriquer_les_sons.py, dont on reprend les fonctions.
Chaque son répond à quelque chose que fait le visiteur ou que vit l'aquarium :
- remous_eau, remous_lave : le corps qui fend l'eau ou la lave ; leur volume suit la vitesse du mouvement (boucles) ;
- bulle_0 à bulle_5 : les bulles qui s'échappent de la sculpture, plus nombreuses quand on bouge ;
- apparition_eau, apparition_lave : quelqu'un entre, sa sculpture se forme ;
- dissolution : la personne s'en va, sa sculpture se défait dans l'eau ;
- bascule_lave, bascule_eau : l'aquarium vire à la lave quand on est plusieurs, ou refroidit quand on part.
Les fonds (fond_eau, fond_lave) restent ceux de fabriquer_les_sons.py.

/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 fabriquer_sons_fenetre.py
"""

import os

ICI = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(ICI, 'fabriquer_les_sons.py'), encoding='utf-8').read()
# Les fonctions seulement, sans la fabrication des sons du jeu
exec(source[:source.index('os.makedirs(DOSSIER')])
DOSSIER = os.path.join(ICI, 'sons', 'fenetre')
hasard = np.random.default_rng(11)


def remous(duree, grave, aigu, crepite):
    """Le froissement d'un corps qui fend le liquide : un bruit qui enfle et retombe par vagues, en boucle sans couture."""
    son = bruit_colore(duree, grave, aigu) * (0.35 + 0.65 * onde_lente(duree, 6) ** 2)
    son += 0.5 * bruit_colore(duree, grave * 2.5, aigu * 2.5) * onde_lente(duree, 11) ** 3
    for _ in range(crepite):
        grain = hasard.standard_normal(int(hasard.uniform(0.002, 0.007) * CADENCE))
        placer(son, grain * np.hanning(len(grain)), hasard.uniform(0, duree - 0.1), hasard.uniform(0.1, 0.4))
    return son


def bulle(frequence, longueur):
    """Une bulle qui crève : une note qui monte très vite et s'éteint, avec un petit claquement."""
    t = temps(longueur)
    son = np.sin(2 * np.pi * (frequence * t + frequence * 1.8 * t ** 2 / longueur)) * np.sin(np.pi * t / longueur) ** 1.5
    son += 0.15 * hasard.standard_normal(len(t)) * np.exp(-200 * t)
    return adoucir_les_bords(son, 0.001, 0.01)


def apparition(instrument, duree=3.2):
    """La sculpture se forme : un souffle qui monte, puis la gamme en arpège ascendant, de plus en plus clair."""
    t = temps(duree)
    son = 0.5 * bruit_colore(duree, 800, 6000) * (t / duree) ** 2 * np.exp(-3 * np.maximum(t - duree * 0.7, 0))
    for rang, frequence in enumerate(GAMME + [GAMME[0] * 2]):
        placer(son, instrument(frequence * (2 if instrument is cloche else 1)) * 0.6, 0.25 + rang * 0.16)
    return adoucir_les_bords(son, 0.02, 0.4)


def dissolution(duree=3.5):
    """La sculpture se défait : la gamme qui redescend en s'effaçant, et un pétillement de bulles qui s'éloignent."""
    t = temps(duree)
    son = 0.35 * bruit_colore(duree, 2000, 8000) * np.exp(-1.2 * t)
    for rang, frequence in enumerate(reversed(GAMME)):
        placer(son, cloche(frequence * 2, 1.6) * 0.45 * (1 - rang * 0.15), rang * 0.18)
    for _ in range(40):
        placer(son, bulle(hasard.uniform(900, 2200), hasard.uniform(0.02, 0.06)), hasard.uniform(0, duree * 0.8),
               hasard.uniform(0.1, 0.4))
    return adoucir_les_bords(son, 0.01, 0.6)


def bascule(vers_la_lave, duree=6.0):
    """L'aquarium change d'état : un grondement qui enfle jusqu'à un souffle de chaleur (lave), ou un long sifflement
    de vapeur qui retombe en eau calme (refroidissement)."""
    t = temps(duree)
    if vers_la_lave:
        enflement = np.sin(np.pi * np.minimum(t / (duree * 0.75), 1.0) / 2) ** 2 * np.exp(-2.5 * np.maximum(t - duree * 0.75, 0))
        son = bruit_colore(duree, 35, 140) * enflement + 0.6 * bruit_colore(duree, 150, 700) * enflement ** 2
        son += 0.25 * np.sin(2 * np.pi * GAMME[0] / 4 * t) * enflement
        for _ in range(120):
            grain = hasard.standard_normal(int(hasard.uniform(0.002, 0.01) * CADENCE))
            placer(son, grain * np.hanning(len(grain)), hasard.uniform(duree * 0.3, duree - 0.2), hasard.uniform(0.1, 0.5))
    else:
        son = 0.8 * bruit_colore(duree, 2500, 9000) * np.exp(-0.8 * t) * np.minimum(t / 0.3, 1.0)
        son += 0.3 * bruit_colore(duree, 200, 900) * np.exp(-0.5 * t)
        for rang, frequence in enumerate((GAMME[3], GAMME[2], GAMME[0])):
            placer(son, cloche(frequence * 2, 2.4) * 0.35, 1.5 + rang * 0.6)
    return adoucir_les_bords(son, 0.05, 0.8)


os.makedirs(DOSSIER, exist_ok=True)
enregistrer('remous_eau', remous(12.0, 250, 2200, 0), 0.6)
enregistrer('remous_lave', remous(12.0, 90, 900, 300), 0.6)
for rang in range(6):
    enregistrer(f'bulle_{rang}', bulle(GAMME[rang % 5] * hasard.uniform(1.5, 3.0), hasard.uniform(0.05, 0.12)), 0.5)
enregistrer('apparition_eau', apparition(cloche))
enregistrer('apparition_lave', apparition(bois))
enregistrer('dissolution', dissolution())
enregistrer('bascule_lave', bascule(True), 0.7)
enregistrer('bascule_eau', bascule(False), 0.6)
print(len(os.listdir(DOSSIER)), 'sons écrits dans', DOSSIER)
