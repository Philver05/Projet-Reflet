"""Bruitages de la vidéo de classe montée sur la prod (version 8).

Usage (Python d'earshot) : bruitages-prod.py <dossier de travail> <effets.wav>

Un bruit par geste vu à l'image, deux couches au plus, tous accordés sur la prod
(la bémol mineur) et passés dans la même petite salle. Les sons viennent de la banque d'earshot.
"""
import subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

TRAVAIL, SORTIE = Path(sys.argv[1]), sys.argv[2]
TRAVAIL.mkdir(parents=True, exist_ok=True)
SR, DUREE = 48000, 27.4
N = int(SR * DUREE)
EARSHOT = str(Path.home() / '.local/bin/earshot')
piste = np.zeros((N, 2))


def banque(son, **r):
    chemin = TRAVAIL / (son.replace('/', '_') + ''.join(f'_{k}{v}' for k, v in sorted(r.items())) + '.wav')
    if not chemin.exists():
        c = [EARSHOT, 'sfx', 'render', son, '-o', str(chemin), '--sr', str(SR)]
        for k, v in r.items():
            c += [f'--{k}', str(v)]
        subprocess.run(c, check=True, capture_output=True)
    x, _ = sf.read(str(chemin), always_2d=True)
    return np.repeat(x, 2, axis=1)[:, :2] if x.shape[1] == 1 else x[:, :2]


def poser(x, t, gain, sommet=0.0, pan=0.0):
    i = int(round((t - sommet) * SR))
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, N - i)]
    piste[i:i + len(x)] += x * gain * np.array([min(1, 1 - pan), min(1, 1 + pan)])


def bulle(t, note, gain=0.5, pan=0.0, sorte='drip/bubble'):
    """Une bulle qui éclate : le « ploc » mouillé, plus une goutte claire accordée."""
    poser(banque(sorte), t, gain, 0.015, pan)
    poser(banque('drip/plink', pitch=note), t, gain * 0.55, 0.030, pan)


# 1 l'attente : deux bulles percées, seules dans le calme
bulle(0.77, 'Ab5', 0.60, -0.2)
bulle(1.04, 'Eb5', 0.55, 0.2, 'drip/bloop')
# 2 la basse entre sur la bulle percée et son onde
bulle(2.475, 'Ab4', 0.70)
poser(banque('swish/soft'), 2.66, 0.22, 0.11)
# 3 la série réussie (sur la coupe), puis la bulle dorée (sur le temps)
poser(banque('swipe/velvet'), 4.945, 0.22, 0.265, 0.3)
poser(banque('mallet/up4', pitch='Ab5'), 5.02, 0.42, 0.336)
bulle(5.02, 'Eb5', 0.55, 0.1)
poser(banque('shimmer/m1'), 6.815, 0.50, 0.05)
bulle(6.815, 'Ab5', 0.55, 0.1, 'drip/bloop')
# 4 les méduses de près : une bulle percée dans la main
bulle(8.66, 'B4', 0.60, -0.25)
# 5 la bulle dorée des abysses, sur le coup de basse
poser(banque('shimmer/m2'), 9.895, 0.50, 0.029)
bulle(9.895, 'Eb5', 0.60, -0.2, 'drip/bloop')
# 6 à deux : un souffle sur la coupe, la bulle dorée de l'aurore sur le coup de basse
poser(banque('whoosh_fast/sleeve'), 12.375, 0.20, 0.157, -0.3)
poser(banque('shimmer/m1'), 13.315, 0.52, 0.05)
bulle(13.315, 'Ab5', 0.60, -0.1)
# 7 la nuit étoilée : la série et son onde
poser(banque('mallet/up4', pitch='Ab5'), 15.39, 0.42, 0.336)
bulle(15.39, 'Db5', 0.55, 0.15)
# 8 le cœur de lumière : un souffle sur la coupe, la montée, le battement
poser(banque('swipe/velvet'), 17.335, 0.20, 0.265, 0.2)
poser(banque('riser/air', dur=2.4), 19.74, 0.34, 2.39)
poser(banque('reverse_swell/dark'), 18.265, 0.34, 0.57)
# 9 la supernova : un souffle à l'envers, puis le coup, sur le dernier coup de basse
poser(banque('reverse_swell/cymbal'), 19.77, 0.40, 0.518)
x = banque('impact/deep')
x = x[: int(3.2 * SR)] * np.minimum(1, (3.2 - np.arange(int(3.2 * SR)) / SR) / 1.5)[:, None]
poser(x, 19.785, 0.85, 0.084)
poser(banque('shimmer/m0'), 19.83, 0.45, 0.05)
# 10 le carton : une goutte accordée quand le code est lisible
bulle(22.6, 'Ab5', 0.45)

# la même petite salle pour tous, et rien sous 120 Hz (la place de la basse)
rng = np.random.default_rng(3)
k = int(1.4 * SR)
salle = rng.standard_normal((k, 2)) * np.exp(-np.arange(k) / (0.30 * SR))[:, None]
salle = sosfilt(butter(2, [300, 7000], 'band', fs=SR, output='sos'), salle, axis=0)
salle /= np.sqrt((salle ** 2).sum(axis=0))
echo = np.stack([fftconvolve(piste[:, c], salle[:, c])[:N] for c in (0, 1)], axis=1)
piste = piste + 0.16 * echo
grave = sosfilt(butter(2, 120, 'high', fs=SR, output='sos'), piste, axis=0)
i0 = int(19.6 * SR)            # sauf le coup de la supernova, qui garde son grave
piste[:i0] = grave[:i0]
piste *= 0.9
sf.write(SORTIE, piste, SR, subtype='PCM_24')
print('crête des effets', round(20 * np.log10(np.abs(piste).max()), 1), 'dBFS')
