"""Le son de « La fenêtre » (préfixe sfe_) : chaque son répond au visiteur ou à l'aquarium.

Sons fabriqués par 03_Developpement/son/fabriquer_sons_fenetre.py. À lancer après son_setup.py et fenetre_essai.py :

exec(open(project.folder + '/son_fenetre_setup.py', encoding='utf-8').read())

- Les fonds de son_setup.py (eau, lave) suivent la chaleur de l'aquarium au lieu de celle du jeu des animaux.
- remous_eau / remous_lave : boucles dont le volume suit la vitesse du mouvement (canal `mouvement` de fe_reglages).
- Les événements sont déclenchés par fe_sons (Execute DAT) : apparition quand quelqu'un entre, dissolution quand il
  part, bulles qui crèvent tant qu'une sculpture est là (plus nombreuses quand on bouge), bascule vers la lave ou
  retour à l'eau quand la chaleur passe le milieu.
Volume : op('/project1/son_volume').par.value0 ; couper : op('/project1/son_sortie').par.active = False
"""

import glob
import os

reseau = op('/project1')
DOSSIER = os.path.normpath(project.folder + '/../son/sons/fenetre')
VOLUMES = {'remous': 0.7, 'bulle': 0.35, 'apparition': 0.55, 'dissolution': 0.5, 'bascule': 0.6}
fichiers = sorted(glob.glob(DOSSIER + '/*.wav'))
if not fichiers:
    raise RuntimeError('Aucun son dans ' + DOSSIER + ' : lancer fabriquer_sons_fenetre.py avant')
if reseau.op('son_melange') is None or reseau.op('fe_reglages') is None:
    raise RuntimeError('Lancer son_setup.py et fenetre_essai.py avant')

for ancien in [n.name for n in reseau.children if n.name.startswith('sfe_') or n.name == 'fe_sons']:
    if reseau.op(ancien) is not None:
        reseau.op(ancien).destroy()

# Le canal du mouvement (écrit par fe_sons) est créé par fenetre_essai.py
if 'mouvement' not in [c.name for c in reseau.op('fe_reglages').chans()]:
    raise RuntimeError('Relancer fenetre_essai.py : le canal mouvement manque dans fe_reglages')

lecteurs = []
for rang, fichier in enumerate(fichiers):
    nom = os.path.basename(fichier)[:-4]
    lecteur = reseau.create(audiofileinCHOP, 'sfe_' + nom)
    lecteur.par.file = fichier
    lecteur.par.volume = VOLUMES[nom.split('_')[0]]
    lecteur.par.repeat = 'on' if nom.startswith('remous') else 'off'
    lecteur.par.play = True
    lecteur.nodeX, lecteur.nodeY = -1600 + 150 * (rang % 8), -1300 - 110 * (rang // 8)
    lecteurs.append(lecteur)
    if not nom.startswith('remous'):
        # Un son d'événement reste muet tant qu'on ne le relance pas depuis son début
        lecteur.par.cuepoint = 1.0
        lecteur.par.cue = True
        lecteur.par.cue = False

chaleur = "op('/project1/fe_reglages')['chaleur']"
mouvement = "op('/project1/fe_reglages')['mouvement']"
reseau.op('sfe_remous_eau').par.volume.expr = f"{VOLUMES['remous']} * (1 - {chaleur}) * {mouvement}"
reseau.op('sfe_remous_lave').par.volume.expr = f"{VOLUMES['remous']} * {chaleur} * {mouvement}"
# Les fonds suivent désormais la chaleur de l'aquarium
for nom, forme in (('son_fond_eau', f"0.55 * (1 - {chaleur}) ** 0.5"), ('son_fond_lave', f"0.55 * ({chaleur}) ** 0.5")):
    if reseau.op(nom) is not None:
        reseau.op(nom).par.volume.expr = forme
        reseau.op(nom).par.play = True

melange = reseau.create(mathCHOP, 'sfe_melange')
for rang, lecteur in enumerate(lecteurs):
    melange.inputConnectors[rang].connect(lecteur)
melange.par.chopop = 'add'
general = reseau.op('son_melange')
general.inputConnectors[len(general.inputs)].connect(melange)
reseau.op('son_sortie').par.active = True

sons = reseau.create(executeDAT, 'fe_sons')
sons.text = '''import math
import random

ETAT = {'present': False, 'absent': 999, 'vu': 0, 'chaud': False, 'avant': None, 'aire': 0.0, 'mouvement': 0.0}


def jouer(nom):
    lecteur = op('sfe_' + nom)
    if lecteur is not None:
        lecteur.par.cuepulse.pulse()


def onFrameStart(frame):
    r = op('fe_reglages')
    vu = r['vu'].eval() > 0.5
    chaleur = r['chaleur'].eval()
    monde = 'lave' if chaleur > 0.5 else 'eau'
    # La vitesse du mouvement : le déplacement de la tête et le changement de forme du corps (un bras qui bouge)
    oeil = (r['oeil_x'].eval(), r['oeil_y'].eval(), r['oeil_z'].eval())
    vitesse = 0.0 if ETAT['avant'] is None else math.dist(oeil, ETAT['avant']) * 60
    ETAT['avant'] = oeil
    petit = op('fe_debout')
    aire = 0.0
    if petit is not None:
        image = op('fe_suivi').module.DEBOUT
        aire = float(image[..., 0].mean())
    forme = abs(aire - ETAT['aire']) * 400
    ETAT['aire'] += (aire - ETAT['aire']) * 0.3
    voulu = min(1.0, vitesse * 0.8 + forme) if vu else 0.0
    ETAT['mouvement'] += (voulu - ETAT['mouvement']) * (0.15 if voulu > ETAT['mouvement'] else 0.04)
    op('fe_suivi').module.ecrire('mouvement', ETAT['mouvement'])
    # Entrée et sortie : il faut être vu (ou perdu) un moment, sinon une perte d'une image ferait un son
    ETAT['vu'] = ETAT['vu'] + 1 if vu else 0
    ETAT['absent'] = 0 if vu else ETAT['absent'] + 1
    if not ETAT['present'] and ETAT['vu'] > 20:
        ETAT['present'] = True
        jouer('apparition_' + monde)
    if ETAT['present'] and ETAT['absent'] > 90:
        ETAT['present'] = False
        jouer('dissolution')
    # Les bulles de la sculpture : quelques-unes au repos, beaucoup quand on bouge
    if ETAT['present'] and random.random() < 0.015 + 0.09 * ETAT['mouvement']:
        jouer('bulle_' + str(random.randrange(6)))
    # La bascule : vers la lave quand la chaleur passe le milieu en montant, vers l'eau en descendant
    if not ETAT['chaud'] and chaleur > 0.55:
        ETAT['chaud'] = True
        jouer('bascule_lave')
    elif ETAT['chaud'] and chaleur < 0.45:
        ETAT['chaud'] = False
        jouer('bascule_eau')
    return
'''
sons.par.framestart = True
sons.par.active = True
print(len(lecteurs), 'sons de la fenêtre branchés, sortie :', reseau.op('son_sortie').par.active.eval())
