"""Le journal continu : Claude voit en permanence au lieu de regarder par moments (préfixe jo_).

Chaque demi-seconde, une ligne dans pont/journal.csv : heure, cadence, personnes vues, part du masque, position de l'œil
suivi par la fenêtre. Toutes les deux secondes, deux petites images dans pont/vues/journal/ : le mur filmé par l'Osmo et
la vue couleur de la Kinect. Les images de plus de JOURNAL_MINUTES minutes sont effacées au fur et à mesure.
pont/revoir.sh [secondes] relit ensuite n'importe quel moment récent (relevés et planche d'images).

exec(open(project.folder + '/journal_setup.py', encoding='utf-8').read())
Arrêt : op('/project1/jo_journal').par.active = False
"""

reseau = op('/project1')
JOURNAL_MINUTES = globals().get('JOURNAL_MINUTES', 20)


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


# Les vignettes : petites, pour que leur enregistrement ne coûte presque rien à la cadence
for nom, source, taille in (('jo_mur', 'oeil_osmo', (270, 480)), ('jo_kinect', 'kn_kinect', (320, 180))):
    vignette = recreer(nom, resolutionTOP)
    if reseau.op(source) is not None:
        vignette.inputConnectors[0].connect(reseau.op(source))
    vignette.par.outputresolution = 'custom'
    vignette.par.resolutionw, vignette.par.resolutionh = taille

journal = recreer('jo_journal', executeDAT)
journal.text = f'''import os
import time
import numpy as np

DOSSIER = project.folder + '/pont/vues/journal'
FICHIER = project.folder + '/pont/journal.csv'
GARDE = {JOURNAL_MINUTES} * 60
os.makedirs(DOSSIER, exist_ok=True)
if not os.path.exists(FICHIER):
    with open(FICHIER, 'w') as f:
        f.write('heure;cadence;personnes;masque_pct;oeil_x;oeil_y;oeil_z;vu\\n')
DERNIER = [time.time(), 0]


def valeur(nom_op, canal, defaut=0.0):
    noeud = op(nom_op)
    try:
        return float(noeud[canal].eval()) if noeud is not None else defaut
    except Exception:
        return defaut


def onFrameStart(frame):
    DERNIER[1] += 1
    maintenant = time.time()
    if maintenant - DERNIER[0] < 0.5:
        return
    cadence = DERNIER[1] / (maintenant - DERNIER[0])
    DERNIER[0], DERNIER[1] = maintenant, 0
    petit = op('fe_petit') or op('sv_petit')
    masque = 0.0
    if petit is not None:
        image = petit.numpyArray(delayed=True)
        if image is not None:
            masque = float((image[..., 0] > 0.05).mean()) * 100
    etat = op('sc_etat')
    personnes = etat.par.value1.eval() if etat is not None else 0
    ligne = [time.strftime('%H:%M:%S'), round(cadence, 1), personnes, round(masque, 2),
             round(valeur('fe_reglages', 'oeil_x'), 2), round(valeur('fe_reglages', 'oeil_y'), 2),
             round(valeur('fe_reglages', 'oeil_z'), 2), int(valeur('fe_reglages', 'vu'))]
    with open(FICHIER, 'a') as f:
        f.write(';'.join(str(v) for v in ligne) + '\\n')
    # Une paire d'images toutes les deux secondes, puis le ménage des plus anciennes
    if int(maintenant) % 2 == 0 and int(maintenant * 2) % 2 == 0:
        horodatage = time.strftime('%H%M%S')
        for nom in ('jo_mur', 'jo_kinect'):
            if op(nom) is not None and op(nom).width > 100:
                op(nom).save(DOSSIER + '/' + horodatage + '_' + nom[3:] + '.jpg')
        for ancien in os.listdir(DOSSIER):
            chemin = DOSSIER + '/' + ancien
            if maintenant - os.path.getmtime(chemin) > GARDE:
                os.remove(chemin)
    return
'''
journal.par.framestart = True
journal.par.active = True
print('Journal en marche :', project.folder + '/pont/journal.csv', '| images :', project.folder + '/pont/vues/journal/')
