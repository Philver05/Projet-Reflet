"""Le son de Reflet : deux fonds mélangés par la chaleur, et un son par événement du jeu.

Tous les sons sont fabriqués par 03_Developpement/son/fabriquer_les_sons.py, sur une même gamme de cinq notes.
Chaque fichier a son propre lecteur (Audio File In CHOP) : le meneur rejoue un son en le ramenant à son début.
À lancer après vivant_setup.py :

exec(open(project.folder + '/son_setup.py', encoding='utf-8').read())

Volume général, de 0 à 1 : op('/project1/son_volume').par.value0 = 0.5
Pour couper le son : op('/project1/son_sortie').par.active = False
"""

import glob
import os

DOSSIER_DES_SONS = os.path.normpath(project.folder + '/../son/sons')
VOLUME_GENERAL = globals().get('VOLUME_GENERAL', 0.5)
# Volume de chaque famille de sons, pour qu'aucune n'écrase les autres (les appels sont enregistrés plus fort)
VOLUMES = {'fond': 0.55, 'note': 0.5, 'eclosion': 0.5, 'eclat': 0.6, 'appel': 0.3, 'floraison': 0.6}

reseau = op('/project1')
fichiers = sorted(glob.glob(DOSSIER_DES_SONS + '/*.wav'))
if not fichiers:
    raise RuntimeError('Aucun son dans ' + DOSSIER_DES_SONS + ' : lancer fabriquer_les_sons.py avant')

for ancien in [noeud.name for noeud in reseau.children if noeud.name.startswith('son_')]:
    if reseau.op(ancien) is not None:
        reseau.op(ancien).destroy()

volume = reseau.create(constantCHOP, 'son_volume')
volume.par.name0, volume.par.value0 = 'general', VOLUME_GENERAL

lecteurs = []
for rang, fichier in enumerate(fichiers):
    nom = os.path.basename(fichier)[:-4]
    lecteur = reseau.create(audiofileinCHOP, 'son_' + nom)
    lecteur.par.file = fichier
    lecteur.par.volume = VOLUMES[nom.split('_')[0]]
    est_un_fond = nom.startswith('fond_')
    lecteur.par.repeat = 'on' if est_un_fond else 'off'
    lecteur.par.play = True
    lecteur.nodeX, lecteur.nodeY = -1600 + 150 * (rang % 8), -700 - 110 * (rang // 8)
    lecteurs.append(lecteur)

# Le fond de l'eau s'efface à mesure que la chaleur monte, celui de la lave prend sa place
chaleur = "op('/project1/sc_etat').par.value0.eval() if op('/project1/sc_etat') else 0"
reseau.op('son_fond_eau').par.volume.expr = f"{VOLUMES['fond']} * (1 - ({chaleur})) ** 0.5"
reseau.op('son_fond_lave').par.volume.expr = f"{VOLUMES['fond']} * ({chaleur}) ** 0.5"

melange = reseau.create(mathCHOP, 'son_melange')
for rang, lecteur in enumerate(lecteurs):
    melange.inputConnectors[rang].connect(lecteur)
melange.par.chopop = 'add'
melange.par.gain.expr = "op('son_volume')['general']"
melange.nodeX, melange.nodeY = -300, -800

# Les sons sont en mono : on double le canal pour qu'il sorte des deux haut-parleurs et non du seul gauche
canaux = []
for cote in ('gauche', 'droite'):
    canal = reseau.create(selectCHOP, 'son_' + cote)
    canal.par.chop = melange.name
    canal.par.renamefrom, canal.par.renameto = '*', cote
    canaux.append(canal)
stereo = reseau.create(mergeCHOP, 'son_stereo')
for rang, canal in enumerate(canaux):
    stereo.inputConnectors[rang].connect(canal)
    canal.nodeX, canal.nodeY = -200, -760 - 80 * rang
stereo.nodeX, stereo.nodeY = -50, -800

sortie = reseau.create(audiodeviceoutCHOP, 'son_sortie')
sortie.inputConnectors[0].connect(stereo)
sortie.nodeX, sortie.nodeY = 100, -800

print(len(lecteurs), 'sons chargés,', 'sortie :', sortie.par.device.eval(), '| erreurs :',
      [(noeud.name, noeud.errors()) for noeud in lecteurs + [melange, sortie] if noeud.errors()] or 'aucune')
