"""Fabrique par synthèse tous les sons de Reflet, dans 03_Developpement/son/sons/.

Aucun son ne vient d'ailleurs : pas de licence à gérer, et tous les sons vont ensemble parce qu'ils partagent
la même gamme de cinq notes (ré, mi, fa dièse, la, si). L'eau sonne comme des cloches de verre, la lave comme du bois.
À lancer avec le Python de TouchDesigner, qui a NumPy :

/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 fabriquer_les_sons.py
"""

import os
import wave

import numpy as np

CADENCE = 44100
DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sons')
# Ré majeur pentatonique, à partir du ré au-dessus du do central
GAMME = [293.66, 329.63, 369.99, 440.00, 493.88]
hasard = np.random.default_rng(7)


def temps(duree):
    return np.arange(int(duree * CADENCE)) / CADENCE


def adoucir_les_bords(son, attaque=0.005, fin=0.05):
    """Évite le clic au début et à la fin d'un son."""
    n_attaque, n_fin = int(attaque * CADENCE), int(fin * CADENCE)
    son = son.copy()
    son[:n_attaque] *= np.linspace(0, 1, n_attaque)
    son[-n_fin:] *= np.linspace(1, 0, n_fin)
    return son


def cloche(frequence, duree=2.2):
    """Une cloche de verre : une note pure et quelques partiels aigus qui s'éteignent vite."""
    t = temps(duree)
    son = np.zeros_like(t)
    for rapport, force, extinction in ((1.0, 1.0, 1.6), (2.0, 0.35, 2.6), (2.76, 0.22, 4.5), (5.4, 0.1, 8.0)):
        son += force * np.sin(2 * np.pi * frequence * rapport * t) * np.exp(-extinction * t)
    return adoucir_les_bords(son, 0.004)


def bois(frequence, duree=1.4):
    """Une lame de bois : attaque franche, son court, un partiel à la double octave."""
    t = temps(duree)
    son = np.sin(2 * np.pi * frequence * t) * np.exp(-4.5 * t) + 0.3 * np.sin(2 * np.pi * frequence * 4.0 * t) * np.exp(-14 * t)
    son += 0.15 * hasard.standard_normal(len(t)) * np.exp(-60 * t)
    return adoucir_les_bords(np.tanh(son * 1.4), 0.002)


def bruit_colore(duree, grave, aigu):
    """Un bruit qui ne garde que les fréquences entre `grave` et `aigu`. Fabriqué dans le domaine des fréquences,
    il se raccorde sans couture quand on le joue en boucle."""
    n = int(duree * CADENCE)
    frequences = np.fft.rfftfreq(n, 1 / CADENCE)
    spectre = hasard.standard_normal(len(frequences)) + 1j * hasard.standard_normal(len(frequences))
    gabarit = np.exp(-0.5 * (np.log(np.maximum(frequences, 1) / np.sqrt(grave * aigu)) / np.log(aigu / grave) * 2.2) ** 2)
    son = np.fft.irfft(spectre * gabarit, n)
    return son / np.abs(son).max()


def onde_lente(duree, tours):
    """Une ondulation qui fait un nombre entier de tours sur la durée : elle aussi se raccorde en boucle."""
    return 0.5 + 0.5 * np.sin(2 * np.pi * tours * temps(duree) / duree + hasard.uniform(0, 6.28))


def placer(piste, son, instant, force=1.0):
    debut = int(instant * CADENCE)
    fin = min(len(piste), debut + len(son))
    piste[debut:fin] += son[:fin - debut] * force


def eclosion(note, duree=3.0):
    """La fleur s'ouvre : trois notes de la gamme qui montent, chacune prise dans l'instrument du monde."""
    piste = np.zeros(int(duree * CADENCE))
    for rang, (degre, octave) in enumerate(((0, 1), (2, 1), (4, 1), (1, 2))):
        placer(piste, note(GAMME[degre] * octave), 0.16 * rang, 0.8 - 0.1 * rang)
    return piste


def eclat(duree=0.9):
    """La prise : une poussière de lumière, faite d'un souffle très aigu et de quelques tintements."""
    t = temps(duree)
    son = bruit_colore(duree, 5000, 14000) * np.exp(-9 * t) * 0.6
    for _ in range(9):
        placer(son, cloche(hasard.choice(GAMME) * hasard.choice((4, 8)), 0.4), hasard.uniform(0, 0.25), 0.25)
    return adoucir_les_bords(son, 0.002)


def appel(notes, duree, vibrato=5.0, souffle=0.0):
    """L'appel d'un grand animal : une voix grave qui glisse d'une note à l'autre."""
    t = temps(duree)
    frequence = np.interp(t, np.linspace(0, duree, len(notes)), notes) * (1 + 0.012 * np.sin(2 * np.pi * vibrato * t))
    phase = 2 * np.pi * np.cumsum(frequence) / CADENCE
    son = np.sin(phase) + 0.4 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase)
    son += souffle * bruit_colore(duree, 200, 1800)
    enveloppe = np.sin(np.pi * t / duree) ** 0.7
    return adoucir_les_bords(son * enveloppe, 0.05, 0.3)


def floraison(note_eau=True, duree=7.0):
    """La récompense : toute la gamme en cascade sur trois octaves, posée sur un accord tenu."""
    note = cloche if note_eau else bois
    piste = np.zeros(int(duree * CADENCE))
    for rang in range(15):
        placer(piste, note(GAMME[rang % 5] * (1, 2, 4)[rang // 5], 2.5), 0.11 * rang, 0.55)
    t = temps(duree)
    for frequence in (GAMME[0] / 2, GAMME[3] / 2, GAMME[2]):
        piste += 0.22 * np.sin(2 * np.pi * frequence * t) * np.sin(np.pi * t / duree) ** 0.5
    return adoucir_les_bords(piste, 0.01, 0.6)


def semer_des_bulles(son, duree, nombre, grave, aigu, force):
    """Ajoute de courtes notes qui montent, comme des bulles qui crèvent. Elles s'arrêtent avant la fin de la boucle."""
    for _ in range(nombre):
        longueur = hasard.uniform(0.04, 0.14)
        t = temps(longueur)
        depart = hasard.uniform(grave, aigu)
        bulle = np.sin(2 * np.pi * (depart * t + depart * 1.2 * t ** 2 / longueur)) * np.sin(np.pi * t / longueur) ** 2
        placer(son, bulle, hasard.uniform(0, duree - 0.3), hasard.uniform(0.3, 1.0) * force)


def fond_de_l_eau(duree=24.0):
    """Sous l'eau : un souffle étouffé qui respire, quelques bulles, et deux notes graves de la gamme à peine présentes.
    L'essentiel est dans le médium : de petits haut-parleurs ne rendent pas les sons très graves."""
    t = temps(duree)
    son = 0.5 * bruit_colore(duree, 60, 300) * (0.55 + 0.45 * onde_lente(duree, 3))
    son += 0.9 * bruit_colore(duree, 300, 1600) * (0.25 + 0.75 * onde_lente(duree, 5) ** 2)
    son += 0.2 * bruit_colore(duree, 1500, 5000) * onde_lente(duree, 8) ** 3
    # Un nombre entier de périodes sur la durée, pour que la note se raccorde en boucle
    for frequence, tours in ((GAMME[0] / 2, 2), (GAMME[3] / 2, 3)):
        son += 0.14 * np.sin(2 * np.pi * round(frequence * duree) / duree * t) * onde_lente(duree, tours)
    semer_des_bulles(son, duree, 45, 500, 1300, 0.22)
    return son


def fond_de_la_lave(duree=24.0):
    """La lave : un grondement grave, un souffle rauque dans le médium, de grosses bulles et des crépitements."""
    son = bruit_colore(duree, 40, 160) * (0.7 + 0.3 * onde_lente(duree, 4))
    son += 0.8 * bruit_colore(duree, 150, 900) * (0.3 + 0.7 * onde_lente(duree, 7) ** 2)
    semer_des_bulles(son, duree, 80, 110, 380, 0.5)
    for _ in range(260):
        # Un crépitement : un grain de bruit aigu de quelques millièmes de seconde
        grain = hasard.standard_normal(int(hasard.uniform(0.002, 0.008) * CADENCE))
        placer(son, grain * np.hanning(len(grain)), hasard.uniform(0, duree - 0.1), hasard.uniform(0.05, 0.3))
    return son


def enregistrer(nom, son, niveau=0.7):
    """Écrit le son en WAV 16 bits, ramené à un niveau de crête commun."""
    son = son / np.abs(son).max() * niveau
    with wave.open(os.path.join(DOSSIER, nom + '.wav'), 'wb') as fichier:
        fichier.setnchannels(1)
        fichier.setsampwidth(2)
        fichier.setframerate(CADENCE)
        fichier.writeframes((son * 32767).astype(np.int16).tobytes())


os.makedirs(DOSSIER, exist_ok=True)
for degre, frequence in enumerate(GAMME):
    enregistrer(f'note_eau_{degre}', cloche(frequence * 2))
    enregistrer(f'note_lave_{degre}', bois(frequence))
enregistrer('eclosion_eau', eclosion(cloche))
enregistrer('eclosion_lave', eclosion(bois))
enregistrer('eclat', eclat(), 0.5)
enregistrer('appel_rare_eau', appel((GAMME[3] / 2, GAMME[4] / 2, GAMME[2] / 2), 2.6))
enregistrer('appel_rare_lave', appel((GAMME[0] / 2, GAMME[1] / 2, GAMME[0] / 2), 2.2, vibrato=11.0, souffle=0.25))
enregistrer('appel_legende_eau', appel((GAMME[0] / 2, GAMME[3] / 2, GAMME[2] / 2, GAMME[0] / 4), 5.5, vibrato=3.0))
enregistrer('appel_legende_lave', appel((GAMME[0] / 4, GAMME[3] / 4, GAMME[0] / 4), 4.5, vibrato=17.0, souffle=0.5))
enregistrer('floraison_eau', floraison(True))
enregistrer('floraison_lave', floraison(False))
enregistrer('fond_eau', fond_de_l_eau(), 0.6)
enregistrer('fond_lave', fond_de_la_lave(), 0.6)
print(len(os.listdir(DOSSIER)), 'sons écrits dans', DOSSIER)
