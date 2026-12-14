"""Bande son publicitaire de la vidéo de classe (version 5, 23,9 s).

Usage (Python d'earshot, qui a numpy, scipy et soundfile) :
  ~/.local/share/uv/tools/earshot/bin/python bande-son-classe.py <video.mp4> <dossier de travail> <sortie.wav>

La musique est composée sur les coupes de l'image : une mesure dure 2,6 s
(92,3 battements par minute) et les mesures commencent à 2,2 s, donc les coupes
à 2,2, 4,8, 7,4 et le carton à 17,8 tombent sur un premier temps.
Les sons courts viennent de la banque d'earshot, les nappes sont calculées ici.
Le son d'origine de la prise reste dessous, bas, pour garder les bulles en place.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

VIDEO, TRAVAIL, SORTIE = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
TRAVAIL.mkdir(parents=True, exist_ok=True)
SR = 48000
DUREE = 23.92
N = int(DUREE * SR)
EARSHOT = str(Path.home() / '.local/bin/earshot')

# Les temps de l'image
ECLAIR_DU_DEBUT = 0.98
BULLE_DOREE = 9.80
ECLAIR_DE_FIN = 17.78
CARTON = 17.80
MESURE = 2.6
TEMPS = MESURE / 4
DEPART = 2.2

NOTES = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def hz(note):
    nom, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NOTES[nom] + 12 * (octave + 1) - 69) / 12)


def banque(son, **reglages):
    """Rend un son de la banque (gardé en cache) et le renvoie en stéréo."""
    cle = son.replace('/', '_') + ''.join(f'_{k}{v}' for k, v in sorted(reglages.items()))
    chemin = TRAVAIL / f'{cle}.wav'
    if not chemin.exists():
        commande = [EARSHOT, 'sfx', 'render', son, '-o', str(chemin), '--sr', str(SR)]
        for k, v in reglages.items():
            commande += [f'--{k}', str(v)]
        subprocess.run(commande, check=True, capture_output=True)
    x, sr = sf.read(str(chemin), always_2d=True)
    assert sr == SR
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    return x[:, :2]


pistes = {nom: np.zeros((N, 2)) for nom in ('nappe', 'notes', 'pouls', 'effets', 'prise')}


def poser(piste, x, t, gain=1.0, pan=0.0, sommet=None):
    """Pose un son à t secondes (ou son sommet à t si `sommet` est donné)."""
    if sommet is not None:
        t -= sommet
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, N - i)]
    g = gain * np.array([min(1.0, 1.0 - pan), min(1.0, 1.0 + pan)])
    pistes[piste][i:i + len(x)] += x * g


def fondus(x, entree=0.01, sortie=0.05):
    x = x.copy()
    a, b = int(entree * SR), int(sortie * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


# ---------------------------------------------------------------- la nappe
def accord(notes, duree, clarte=1.0):
    """Nappe douce : trois voix légèrement désaccordées par note, entrée et sortie lentes."""
    n = int(duree * SR)
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    for note in notes:
        f = hz(note)
        for cents, cote in ((-5, 0), (0, 0), (0, 1), (5, 1)):
            ff = f * 2 ** (cents / 1200)
            phase = np.random.default_rng(int(f * 10) + cents + cote).uniform(0, 6.28)
            for h in range(1, 7):
                if ff * h > 5000:
                    break
                x[:, cote] += np.sin(2 * np.pi * ff * h * t + phase * h) / h ** (2.4 - 0.7 * clarte)
    x /= max(1e-9, np.abs(x).max())
    env = np.minimum(1, t / 0.9) * np.minimum(1, (duree - t) / 1.3)
    return x * np.clip(env, 0, 1)[:, None]


ACCORDS = [
    (1.1, 2.4, ['D2', 'D3', 'A3'], 0.30, 0.3),                       # la traîne de l'éclair
    (DEPART, MESURE + 1.2, ['D3', 'A3', 'D4', 'F#4'], 0.42, 0.5),     # ré : la sculpture
    (DEPART + MESURE, MESURE + 1.2, ['B2', 'F#3', 'B3', 'D4', 'F#4'], 0.46, 0.5),   # si mineur : les cinq vues
    (DEPART + 2 * MESURE, MESURE + 1.2, ['G2', 'D3', 'G3', 'B3', 'D4'], 0.52, 0.6),   # sol : le lagon
    (DEPART + 3 * MESURE, MESURE + 1.0, ['B1', 'B2', 'F#3', 'D4'], 0.50, 0.3),        # si mineur grave : les abysses
    (DEPART + 4 * MESURE, MESURE + 1.2, ['G2', 'D3', 'B3', 'D4', 'G4'], 0.56, 0.7),   # sol : la nuit
    (DEPART + 5 * MESURE, MESURE + 0.25, ['A2', 'E3', 'A3', 'C#4', 'E4', 'A4'], 0.70, 1.0),  # la : la montée
    (CARTON - 0.05, 6.1, ['D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4', 'A4'], 0.52, 0.95),    # ré : le carton
]
for debut, duree, notes, gain, clarte in ACCORDS:
    poser('nappe', accord(notes, duree, clarte), debut - 0.45, gain)

# ---------------------------------------------------------------- les notes
def kalimba(note):
    return fondus(banque('pluck/kalimba_soft', pitch=note, dur=2.2), 0.0, 0.3)


def celesta(note):
    return fondus(banque('mallet/celesta', pitch=note), 0.0, 0.05)


croche = TEMPS / 2
# mesure, suite de (place en croches, note, force)
MOTIFS = {
    0: [(0, 'D4', .55), (2, 'A4', .40), (4, 'F#5', .50), (6, 'A4', .35)],
    1: [(0, 'B3', .55), (2, 'F#4', .40), (4, 'D5', .50), (6, 'F#4', .38), (7, 'B4', .30)],
    2: [(0, 'G3', .60), (1, 'D4', .35), (2, 'G4', .45), (3, 'B4', .40), (4, 'D5', .55), (5, 'B4', .35), (6, 'G4', .42), (7, 'D5', .38)],
    3: [(0, 'B3', .55), (2, 'F#4', .42), (3, 'D5', .36), (4, 'B4', .50), (6, 'F#4', .40)],
    4: [(0, 'G3', .60), (1, 'D4', .40), (2, 'G4', .48), (3, 'B4', .44), (4, 'D5', .58), (5, 'G5', .46), (6, 'D5', .48), (7, 'B4', .44)],
    5: [(0, 'A3', .65), (1, 'E4', .48), (2, 'A4', .54), (3, 'C#5', .52), (4, 'E5', .62), (5, 'A5', .58), (6, 'E5', .60), (7, 'A5', .66)],
}
for mesure, motif in MOTIFS.items():
    for i, (place, note, force) in enumerate(motif):
        t = DEPART + mesure * MESURE + place * croche
        poser('notes', kalimba(note), t, force, pan=(-0.25 if i % 2 else 0.25), sommet=0.013)

# la gamme qui grimpe dans la dernière moitié de la montée (doubles croches)
MONTEE = ['A4', 'C#5', 'E5', 'A5', 'C#6', 'E6', 'A6', 'C#7']
for i, note in enumerate(MONTEE):
    t = DEPART + 5 * MESURE + 2 * TEMPS + i * croche / 2
    poser('notes', celesta(note), t, 0.22 + 0.05 * i, pan=-0.4 + 0.1 * i, sommet=0.024)

# le carton : trois notes qui se posent, la dernière reste
for t, note, force in ((CARTON + TEMPS, 'D5', .58), (CARTON + 2 * TEMPS, 'F#5', .50), (CARTON + 3 * TEMPS, 'A5', .52), (CARTON + MESURE, 'D6', .60), (CARTON + MESURE + 2 * TEMPS, 'F#6', .34)):
    poser('notes', fondus(banque('pluck/kalimba_ring', pitch=note, dur=3.0), 0, 0.6), t, force, sommet=0.013)

# ---------------------------------------------------------------- le pouls
coup = fondus(banque('cut_hit/sub', pitch='D2'), 0, 0.03)
for mesure in range(1, 6):
    for temps in range(4):
        fort = temps in (0, 2)
        if mesure < 4 and not fort:
            continue
        force = (0.26 + 0.05 * mesure) * (1.0 if fort else 0.7)
        poser('pouls', coup, DEPART + mesure * MESURE + temps * TEMPS, force, sommet=0.021)
for k in (5, 7):     # deux contretemps avant l'éclair
    poser('pouls', coup, DEPART + 5 * MESURE + k * croche, 0.36, sommet=0.021)

# ---------------------------------------------------------------- les effets
# L'accroche : un souffle à l'envers, puis le coup sur l'éclair.
poser('effets', banque('reverse_swell/ring'), ECLAIR_DU_DEBUT, 0.50, sommet=0.615)
poser('effets', fondus(banque('impact/deep'), 0, 1.5), ECLAIR_DU_DEBUT, 0.80, sommet=0.084)
poser('effets', banque('shimmer/m2'), ECLAIR_DU_DEBUT, 0.30, sommet=0.029)
# Les coupes : un passage d'air discret.
poser('effets', banque('swish/soft'), DEPART, 0.16, pan=-0.3, sommet=0.11)
poser('effets', banque('swipe/velvet'), DEPART + 2 * MESURE, 0.18, pan=0.3, sommet=0.265)
# La bulle dorée : l'éclat, puis le fond qui s'ouvre sur les abysses.
poser('effets', banque('shimmer/m1'), BULLE_DOREE, 0.42, sommet=0.05)
poser('effets', banque('sub_drop/long'), BULLE_DOREE + 0.1, 0.34, sommet=0.274)
# Le passage au noir vers la nuit étoilée.
poser('effets', banque('whoosh_big/deep'), 12.45, 0.30, sommet=0.749)
# La montée vers la supernova.
poser('effets', banque('riser/shepard', dur=4.4), ECLAIR_DE_FIN - 0.06, 0.42, sommet=4.34)
poser('effets', banque('riser/air', dur=2.4), ECLAIR_DE_FIN - 0.05, 0.30, sommet=2.39)
poser('effets', banque('reverse_swell/cymbal'), ECLAIR_DE_FIN, 0.34, sommet=0.518)
# L'éclair : le coup, la chute grave, la lumière qui reste sur le carton.
poser('effets', fondus(banque('impact/deep'), 0, 2.5), ECLAIR_DE_FIN, 0.72, sommet=0.084)
poser('effets', fondus(banque('impact/swell'), 0, 2.5), ECLAIR_DE_FIN, 0.30, sommet=0.616)
poser('effets', banque('sub_drop/long'), ECLAIR_DE_FIN, 0.55, sommet=0.274)
poser('effets', banque('shimmer/m0'), ECLAIR_DE_FIN + 0.05, 0.40, sommet=0.05)

# ---------------------------------------------------------------- la prise d'origine
brut = TRAVAIL / 'prise.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VIDEO, '-vn', '-ac', '2', '-ar', str(SR), str(brut)], check=True)
prise, _ = sf.read(str(brut), always_2d=True)
prise = prise[:N]
t = np.arange(len(prise)) / SR
niveau = np.full(len(prise), 0.55)
niveau[t < 2.2] = 0.35                                   # l'accroche : notre coup remplace celui du jeu
niveau *= np.clip((ECLAIR_DE_FIN + 0.15 - t) / 0.4, 0, 1)   # la fin : place à la musique
niveau *= np.clip(1 - 0.75 * np.exp(-((t - 12.4) / 0.25) ** 2), 0, 1)   # la coupe sèche de 12,4 s
coupe_haut = butter(2, 150, 'high', fs=SR, output='sos')
pistes['prise'][:len(prise)] = sosfilt(coupe_haut, prise, axis=0) * niveau[:, None]

# ---------------------------------------------------------------- la salle, le mélange
rng = np.random.default_rng(7)
k = int(2.6 * SR)
salle = rng.standard_normal((k, 2)) * np.exp(-np.arange(k) / (0.55 * SR))[:, None]
salle[: int(0.012 * SR)] = 0
salle = sosfilt(butter(2, [250, 6500], 'band', fs=SR, output='sos'), salle, axis=0)
salle /= np.sqrt((salle ** 2).sum(axis=0))


def reverb(x, part):
    y = np.stack([fftconvolve(x[:, c], salle[:, c])[:N] for c in (0, 1)], axis=1)
    return x + part * y


# la nappe sans les graves boueux, et qui s'efface à la fin
pistes['nappe'] = sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), pistes['nappe'], axis=0)
GAINS = {'nappe': 0.72, 'notes': 1.25, 'pouls': 1.5, 'effets': 0.90, 'prise': 1.0}
melange = (GAINS['nappe'] * reverb(pistes['nappe'], 0.25)
           + GAINS['notes'] * reverb(pistes['notes'], 0.30)
           + GAINS['pouls'] * pistes['pouls']
           + GAINS['effets'] * reverb(pistes['effets'], 0.12)
           + GAINS['prise'] * pistes['prise'])

# La musique monte doucement jusqu'à l'éclair, puis se retire sur le carton.
t = np.arange(N) / SR
courbe = np.interp(t, [0, 2.2, 12.4, 17.6, 17.9, 20.5, 23.2, DUREE], [1.0, 0.80, 0.90, 1.12, 1.0, 0.80, 0.25, 0.0])
melange *= courbe[:, None]
melange *= 0.5 / max(1e-9, np.abs(melange).max()) * 1.6
melange = np.tanh(melange * 1.15) / 1.15       # écrêtage doux des pointes

for nom, x in pistes.items():
    sf.write(str(TRAVAIL / f'piste_{nom}.wav'), x, SR, subtype='PCM_24')
sf.write(SORTIE, melange, SR, subtype='PCM_24')
print('crête', round(20 * np.log10(np.abs(melange).max()), 2), 'dBFS')

# Niveau final et pose sur l'image (l'image n'est pas recompressée) :
#   ffmpeg -i bande.wav -af "volume=4.8dB,alimiter=limit=0.80:attack=3:release=80:level=false" -ar 48000 maitre.wav
#   ffmpeg -i montage-classe-v5-14-dec.mp4 -i maitre.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest montage-classe-v6-14-dec.mp4
