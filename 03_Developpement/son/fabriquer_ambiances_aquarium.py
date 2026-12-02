"""Les deux ambiances de « La fenêtre », version aquarium (1er déc., soir) : douces, feutrées, sans bruit de vagues.

La première version (remous, fonds du jeu) sonnait « mer » et brutale. Un aquarium, c'est :
- le petit ronron régulier de la pompe, très bas ;
- le pétillement continu d'un diffuseur à air (des centaines de bulles fines) ;
- une nappe douce sur la gamme (ré et la), qui respire lentement ;
- le tout étouffé, comme entendu à travers le verre (filtre passe-bas).
L'aquarium de lave garde la même retenue : un grondement chaud et bas, de grosses bulles lentes, quelques braises.

Les sons courts (bulles, éclats, apparition, dissolution, gestes, bascules) viennent de la banque d'earshot,
rendus dans sons/fenetre_v2_brut/ puis copiés ici dans sons/fenetre/.

/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 fabriquer_ambiances_aquarium.py
"""

import glob
import os
import shutil

ICI = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(ICI, 'fabriquer_les_sons.py'), encoding='utf-8').read()
exec(source[:source.index('os.makedirs(DOSSIER')])
DOSSIER = os.path.join(ICI, 'sons', 'fenetre')
hasard = np.random.default_rng(23)


def etouffer(son, coupure):
    """Passe-bas dans le domaine des fréquences : circulaire, donc la boucle reste sans couture."""
    spectre = np.fft.rfft(son)
    frequences = np.fft.rfftfreq(len(son), 1 / CADENCE)
    spectre *= 1 / (1 + (frequences / coupure) ** 4)
    return np.fft.irfft(spectre, len(son))


def poser_en_boucle(piste, son, instant, force):
    """Place un son ; ce qui dépasse la fin revient au début, pour une boucle sans trou ni couture."""
    debut = int(instant * CADENCE) % len(piste)
    for i, valeur in enumerate(son * force):
        piste[(debut + i) % len(piste)] += valeur


def petite_bulle(frequence, longueur):
    t = temps(longueur)
    son = np.sin(2 * np.pi * (frequence * t + frequence * 1.5 * t ** 2 / longueur)) * np.sin(np.pi * t / longueur) ** 2
    return son


def fond_aquarium(duree=20.0):
    t = temps(duree)
    son = np.zeros_like(t)
    # La pompe : un ronron très bas et régulier, avec une légère pulsation
    son += 0.04 * np.sin(2 * np.pi * round(60 * duree) / duree * t) * (0.85 + 0.15 * np.sin(2 * np.pi * round(0.5 * duree) / duree * t))
    son += 0.015 * np.sin(2 * np.pi * round(120 * duree) / duree * t)
    # L'eau elle-même : un souffle grave et feutré
    son += 0.12 * bruit_colore(duree, 70, 400) * (0.7 + 0.3 * onde_lente(duree, 2))
    # Le diffuseur à air : un pétillement continu de bulles fines, plus dense par moments
    densite = onde_lente(duree, 3)
    for _ in range(int(duree * 28)):
        instant = hasard.uniform(0, duree)
        if hasard.random() > 0.45 + 0.55 * densite[int(instant * CADENCE) % len(densite)]:
            continue
        poser_en_boucle(son, petite_bulle(hasard.uniform(700, 2200), hasard.uniform(0.012, 0.035)), instant, hasard.uniform(0.02, 0.07))
    # La nappe : ré et la, très douce, qui respire
    for frequence, tours, force in ((GAMME[0] / 2, 2, 0.05), (GAMME[3] / 2, 3, 0.035), (GAMME[0], 5, 0.015)):
        son += force * np.sin(2 * np.pi * round(frequence * duree) / duree * t) * onde_lente(duree, tours) ** 2
    return etouffer(son, 3500)


def fond_lave_douce(duree=20.0):
    t = temps(duree)
    son = 0.35 * bruit_colore(duree, 35, 140) * (0.75 + 0.25 * onde_lente(duree, 2))
    son += 0.12 * bruit_colore(duree, 140, 600) * onde_lente(duree, 5) ** 2
    son += 0.05 * np.sin(2 * np.pi * round(GAMME[0] / 4 * duree) / duree * t) * onde_lente(duree, 3)
    # De grosses bulles de lave, lentes et rondes
    for _ in range(int(duree * 1.6)):
        poser_en_boucle(son, petite_bulle(hasard.uniform(90, 220), hasard.uniform(0.12, 0.3)), hasard.uniform(0, duree), hasard.uniform(0.15, 0.35))
    # Quelques braises qui crépitent, rares et discrètes
    for _ in range(int(duree * 4)):
        grain = hasard.standard_normal(int(hasard.uniform(0.002, 0.006) * CADENCE))
        poser_en_boucle(son, grain * np.hanning(len(grain)), hasard.uniform(0, duree), hasard.uniform(0.02, 0.08))
    return etouffer(son, 2500)


os.makedirs(DOSSIER, exist_ok=True)
# Les sons de la première version partent : ils restent dans l'historique git
for ancien in glob.glob(os.path.join(DOSSIER, '*.wav')):
    os.remove(ancien)
for fichier in glob.glob(os.path.join(ICI, 'sons', 'fenetre_v2_brut', '*.wav')):
    shutil.copy(fichier, DOSSIER)
enregistrer('fond_aquarium', fond_aquarium(), 0.5)
enregistrer('fond_lave', fond_lave_douce(), 0.5)
print(sorted(os.listdir(DOSSIER)))
