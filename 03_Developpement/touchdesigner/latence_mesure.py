import numpy as np

DUREE = 20.0
CALME = 2.0
SEUIL_MOUVEMENT = 0.02
MODULE = '/project1/latence_mesure'

etat = {}


def _op(nom):
    return op('/project1/' + nom)


def demarrer():
    etat.clear()
    etat.update(t=[], mouvement=[], sd=[], vegetation=[], debut=absTime.seconds)
    print(f'Mesure de {DUREE:.0f} s lancée : reste immobile hors du champ {CALME + 1:.0f} secondes, puis entre et bouge franchement.')
    echantillonner()


def echantillonner():
    t = absTime.seconds - etat['debut']
    etat['t'].append(t)
    etat['mouvement'].append(float(_op('energie_brute')[0].eval()))
    etat['sd'].append(tuple(round(float(c.eval()), 7) for c in _op('mesure_sd').chans()[:3]))
    etat['vegetation'].append(float(_op('mesure_vegetation')[0].eval()))
    if t < DUREE:
        run(f"op('{MODULE}').module.echantillonner()", delayFrames=1)
    else:
        rapport()


def nettoyer():
    # Chaque TOP to CHOP relit une image de la carte graphique à chaque image : une fois la mesure finie, on les retire
    for nom in ('mesure_sd', 'mesure_sd_analyse', 'mesure_sd_selection', 'mesure_vegetation', 'mesure_vegetation_analyse'):
        noeud = _op(nom)
        if noeud is not None:
            noeud.destroy()


def rapport():
    nettoyer()
    t = np.array(etat['t'])
    mouvement = np.array(etat['mouvement'])
    vegetation = np.array(etat['vegetation'])
    # Une nouvelle image de l'IA change la moyenne de sa sortie : on compte les changements, pas les images de TouchDesigner
    nouvelles = sum(1 for a, b in zip(etat['sd'], etat['sd'][1:]) if a != b)
    print(f'TouchDesigner : {len(t) / t[-1]:.1f} images/s, IA : {nouvelles / t[-1]:.1f} nouvelles images/s')

    calme = t < CALME
    debuts = np.nonzero((~calme) & (mouvement > SEUIL_MOUVEMENT))[0]
    if len(debuts) == 0:
        print('Aucun mouvement détecté après le temps de calme : relance la mesure et entre franchement dans le champ.')
        return
    debut = debuts[0]
    base = float(np.median(vegetation[calme]))
    amplitude = float(vegetation[debut:].max()) - base
    if amplitude <= 1e-4:
        print(f'Mouvement à {t[debut]:.2f} s, mais aucune végétation n\'est apparue pendant la mesure.')
        return
    for part in (0.2, 0.8):
        atteint = np.nonzero(vegetation[debut:] > base + part * amplitude)[0]
        if len(atteint):
            print(f'Végétation à {part:.0%} : {t[debut + atteint[0]] - t[debut]:.2f} s après le premier mouvement')
