"""Une ambiance sonore par décor de « La fenêtre » (4 déc.) : avant, le même fond d'aquarium jouait partout.

Cinq boucles de 24 secondes sans couture, écrites dans sons/fenetre/ (et gardées dans sons/fenetre_v2_brut/) :
- fond_lagon : un clapotis clair et lent, un accord chaud de ré majeur, un scintillement de soleil ;
- fond_abysses : un bourdon très grave qui bat lentement, la pression de l'eau, deux appels lointains qui descendent ;
- fond_banquise : le vent sur la glace, par rafales, et de fines notes de verre très hautes ;
- fond_aurore : un accord suspendu (ré, la, mi) dont les voix battent entre elles, un souffle d'air ;
- fond_nuit : le vide, une basse profonde et sa quinte, deux étoiles très hautes qui respirent.
Aucune de ces ambiances ne contient de bulles : c'est ce qui les distingue de l'aquarium.

/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 fabriquer_ambiances_decors.py
"""

import os
import shutil

ICI = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(ICI, 'fabriquer_ambiances_aquarium.py'), encoding='utf-8').read()
exec(source[source.index('import glob'):source.index('os.makedirs(DOSSIER, exist_ok')])
DUREE = 24.0
t = temps(DUREE)


def voix(frequence, decalage=0.0):
    """Une sinusoïde qui fait un nombre entier de tours dans la boucle (decalage : en tours, pour un battement)."""
    return np.sin(2 * np.pi * (round(frequence * DUREE) + decalage) / DUREE * t)


def fond_lagon():
    # Le clapotis : des vagues graves et rondes, séparées par du calme (un bruit trop large sonnait comme un aspirateur)
    son = 0.07 * bruit_colore(DUREE, 150, 600) * onde_lente(DUREE, 5) ** 3
    son += 0.025 * bruit_colore(DUREE, 600, 1500) * onde_lente(DUREE, 5) ** 6
    for frequence, tours, force in ((293.66, 2, 0.06), (369.99, 3, 0.05), (440.0, 5, 0.045), (587.33, 4, 0.02)):
        son += force * voix(frequence) * (0.4 + 0.6 * onde_lente(DUREE, tours))
    return etouffer(son, 4000)


def fond_abysses():
    son = 0.11 * (voix(55.0) + voix(55.0, 3)) * 0.5 + 0.08 * (voix(73.42) + voix(73.42, 2)) * 0.5
    son += 0.07 * bruit_colore(DUREE, 30, 160) * (0.6 + 0.4 * onde_lente(DUREE, 2))
    # Deux appels lointains : une note qui glisse vers le bas en trois secondes
    for instant, depart in ((5.0, 190.0), (16.5, 150.0)):
        n = int(3.2 * CADENCE)
        tt = np.arange(n) / CADENCE
        phase = 2 * np.pi * np.cumsum(depart * (1 - 0.3 * tt / 3.2)) / CADENCE
        poser_en_boucle(son, np.sin(phase) * np.sin(np.pi * tt / 3.2) ** 2, instant, 0.05)
    return etouffer(son, 900)


def fond_banquise():
    # Le vent : une bande étroite, par rafales séparées de silence, et un sifflement plus haut au cœur des rafales
    rafale = onde_lente(DUREE, 3)
    son = 0.075 * bruit_colore(DUREE, 300, 800) * rafale ** 3
    son += 0.02 * bruit_colore(DUREE, 900, 1600) * rafale ** 7
    for frequence, tours, force in ((1760.0, 7, 0.03), (2349.32, 11, 0.022), (1479.98, 4, 0.026), (880.0, 2, 0.02)):
        son += force * voix(frequence) * onde_lente(DUREE, tours) ** 3
    return etouffer(son, 5000)


def fond_aurore():
    son = np.zeros_like(t)
    for frequence, battement, tours, force in ((146.83, 2, 2, 0.05), (220.0, 3, 3, 0.045), (329.63, 4, 5, 0.035), (440.0, 5, 4, 0.02)):
        son += force * (voix(frequence) + voix(frequence, battement)) * 0.5 * (0.5 + 0.5 * onde_lente(DUREE, tours))
    son += 0.022 * bruit_colore(DUREE, 2000, 6000) * (0.3 + 0.7 * onde_lente(DUREE, 2))
    return etouffer(son, 5000)


def fond_nuit():
    son = 0.09 * (voix(73.42) + voix(73.42, 1)) * 0.5 + 0.04 * voix(110.0) * (0.5 + 0.5 * onde_lente(DUREE, 2))
    son += 0.03 * bruit_colore(DUREE, 60, 300)
    for frequence, tours, force in ((1174.66, 5, 0.008), (1760.0, 3, 0.006)):
        son += force * voix(frequence) * onde_lente(DUREE, tours) ** 4
    return etouffer(son, 4000)


BRUT = os.path.join(ICI, 'sons', 'fenetre_v2_brut')
for nom, fabrique in (('fond_lagon', fond_lagon), ('fond_abysses', fond_abysses), ('fond_banquise', fond_banquise),
                      ('fond_aurore', fond_aurore), ('fond_nuit', fond_nuit)):
    enregistrer(nom, fabrique(), 0.5)
    shutil.copy(os.path.join(DOSSIER, nom + '.wav'), BRUT)
    print(nom)
