"""Le clap : un son bref et fort dans la salle (un clap, un cri) lance une onde de choc dans l'aquarium (préfixe cl_).

Le micro est celui de la Kinect (« Xbox NUI Sensor »), placé devant les joueurs. Sans lui, le micro par défaut du Mac.
À lancer après fenetre_essai.py :

exec(open(project.folder + '/clap_setup.py', encoding='utf-8').read())

Un clap est reconnu quand la crête du son dépasse SEUIL et vaut RAPPORT fois le bruit de fond des dernières secondes :
la musique de l'aquarium, qui sort du projecteur, monte le bruit de fond et ne déclenche donc rien toute seule.
Réglages en direct : op('/project1/cl_ecoute').module.SEUIL = 0.2
Niveaux entendus : print(op('/project1/cl_ecoute').module.ETAT)
Onde de choc à la main, sans clap : op('/project1/fe_bulles_meneur').module.choc()
Couper : op('/project1/cl_ecoute').par.active = False
Chaque onde lancée est notée dans pont/claps.csv (heure, crête, bruit de fond) pour juger la sensibilité après coup.

Essai réel du 4 déc. au hall : 59 ondes en moins de cinq minutes avec un seuil de 0,04, trop pour que l'onde reste un
événement. Les sons de Philippe montaient de 0,15 à 0,5. Seuil passé à 0,12, repos de deux secondes entre deux ondes.
"""

SEUIL = globals().get('SEUIL', 0.12)
RAPPORT = globals().get('RAPPORT', 8.0)

reseau = op('/project1')
if reseau.op('fe_bulles_meneur') is None:
    raise RuntimeError('Lancer fenetre_essai.py avant')
for nom in ('cl_micro', 'cl_ecoute'):
    if reseau.op(nom) is not None:
        reseau.op(nom).destroy()

micro = reseau.create(audiodeviceinCHOP, 'cl_micro')
choisi = 'micro par défaut'
for identifiant, libelle in zip(micro.par.device.menuNames, micro.par.device.menuLabels):
    if 'xbox' in libelle.lower() or 'kinect' in libelle.lower():
        micro.par.device = identifiant
        choisi = libelle
        break
micro.par.active = True

ecoute = reseau.create(executeDAT, 'cl_ecoute')
ecoute.text = f'''import time
import numpy as np

SEUIL = {SEUIL}
RAPPORT = {RAPPORT}
# Après une onde, on n'en relance pas avant deux secondes : l'écho et le son du choc lui-même ne comptent pas
IMAGES_DE_REPOS = 120
ETAT = {{'fond': 0.01, 'crete': 0.0, 'crete_max': 0.0, 'repos': 0, 'claps': 0}}


def onFrameStart(frame):
    son = op('cl_micro').numpyArray()
    if son.size == 0:
        return
    crete = float(np.abs(son).max())
    niveau = float(np.sqrt((son ** 2).mean()))
    ETAT['crete'] = crete
    ETAT['crete_max'] = max(ETAT['crete_max'] * 0.999, crete)
    ETAT['repos'] = max(0, ETAT['repos'] - 1)
    if crete > SEUIL and crete > RAPPORT * ETAT['fond'] and ETAT['repos'] == 0:
        ETAT['repos'] = IMAGES_DE_REPOS
        ETAT['claps'] += 1
        with open(project.folder + '/pont/claps.csv', 'a') as f:
            f.write(time.strftime('%H:%M:%S') + ';' + str(round(crete, 3)) + ';' + str(round(ETAT['fond'], 4)) + chr(10))
        # Plus le clap est fort, plus l'onde est forte
        op('fe_bulles_meneur').module.choc(force=min(1.0, 0.6 + crete))
    # Le bruit de fond suit lentement le niveau moyen (deux secondes environ), sans compter les claps eux-mêmes
    if ETAT['repos'] == 0:
        ETAT['fond'] += (niveau - ETAT['fond']) * 0.01
    return
'''
ecoute.par.framestart = True
ecoute.par.active = True
micro.nodeX, micro.nodeY = -1000, -3000
ecoute.nodeX, ecoute.nodeY = -800, -3000
print('Clap à l écoute sur :', choisi, '| seuil', SEUIL, '| rapport', RAPPORT)
