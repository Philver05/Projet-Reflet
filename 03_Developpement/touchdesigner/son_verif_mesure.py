import numpy as np

DUREE = 14.0
SILENCE = 4.0
MODULE = '/project1/son_verif_mesure'

etat = {}


def _op(nom):
    return op('/project1/' + nom)


def demarrer():
    etat.clear()
    etat.update(t=[], niveau=[], force=[], fleurs=[], debut=absTime.seconds)
    print(f'Vérification du son : SILENCE pendant {SILENCE:.0f} secondes, puis 3 claps forts espacés de 2 à 3 secondes.')
    echantillonner()


def echantillonner():
    t = absTime.seconds - etat['debut']
    etat['t'].append(t)
    # On calibre sur l'écart au fond sonore quand il existe : c'est lui qui alimente la force du son
    source = _op('son_ecart') or _op('son_niveau')
    etat['niveau'].append(abs(float(source[0].eval())))
    etat['force'].append(float(_op('son_force')[0].eval()))
    etat['fleurs'].append(float(_op('StreamDiffusionTD').par.Promptdict2weight.eval()))
    if t < DUREE:
        run(f"op('{MODULE}').module.echantillonner()", delayFrames=1)
    else:
        rapport()


def rapport():
    t = np.array(etat['t'])
    niveau = np.array(etat['niveau'])
    force = np.array(etat['force'])
    fleurs = np.array(etat['fleurs'])
    silence = t < SILENCE
    suite = ~silence

    bruit = float(np.percentile(niveau[silence], 95))
    pic = float(niveau[suite].max())
    print(f'Bruit de la salle : {bruit:.3f} (95e centile du silence), pic des claps : {pic:.3f}')

    # Un clap = un passage au-dessus de la mi-hauteur entre le bruit et le pic, séparé du précédent par 0,3 s au moins
    mi_hauteur = bruit + 0.5 * (pic - bruit)
    claps, dernier = 0, -1.0
    for i in np.nonzero(suite)[0][1:]:
        if niveau[i] > mi_hauteur >= niveau[i - 1] and t[i] - dernier > 0.3:
            claps += 1
            dernier = t[i]
    print(f'Claps détectés : {claps}. Force du son : {force[suite].max():.2f} au plus fort, {force[silence].max():.2f} pendant le silence')
    print(f'Poids des fleurs : {fleurs[silence].mean():.2f} au calme, {fleurs[suite].max():.2f} au plus haut après les claps')
    if force[silence].max() > 0.1:
        print('Avant recalage, le bruit de la salle déclenchait déjà la force du son : faux déclenchements.')

    # Critère relatif : l'écart au fond sonore est petit en valeur absolue (0,01 à 0,05), seul le rapport au bruit compte
    if pic < 3 * bruit or pic < 0.003:
        print(f'Claps trop faibles face au bruit (pic {pic / max(bruit, 1e-6):.1f} fois le bruit) : applaudir plus fort ou plus près du micro. Seuils inchangés.')
        return
    print(f'Les claps dépassent le bruit de {pic / max(bruit, 1e-6):.0f} fois.')
    # Seuil bas au-dessus du bruit (et à 10 % du pic au moins), seuil haut à 60 % du chemin vers le pic : un clap normal atteint 1
    bas = max(2 * bruit, 0.1 * pic)
    haut = bas + 0.6 * (pic - bas)
    force_op = _op('son_force')
    force_op.par.fromrange1 = bas
    force_op.par.fromrange2 = haut
    print(f'Seuils recalés sur la mesure : force à 0 sous {bas:.3f}, à 1 dès {haut:.3f}. Fais Ctrl+S pour les garder.')
