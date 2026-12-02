"""Envoie l'image finale en plein écran sur le projecteur (le premier écran qui n'est pas celui du Mac).

exec(open(project.folder + '/projecteur_setup.py', encoding='utf-8').read())

Pour fermer : op('/project1/window1').par.winclose.pulse()
"""

# La scène complète (lignes, animaux, silhouette de lumière). lg_finale ne porte que les lignes : projetée seule,
# on ne voyait aucun animal au mur (hall, 1er déc.)
IMAGE_A_PROJETER = globals().get('IMAGE_A_PROJETER', 'sc_scene' if op('/project1/sc_scene') is not None else 'lg_finale')
# Salle allumée : l'image sombre de Reflet disparaît au sol. On l'éclaircit avant de la projeter
SALLE_ALLUMEE = globals().get('SALLE_ALLUMEE', False)

fenetre = op('/project1/window1')
ecrans_secondaires = [ecran for ecran in monitors if not ecran.isPrimary]
if fenetre is None or op('/project1/' + IMAGE_A_PROJETER) is None:
    raise RuntimeError('window1 ou ' + IMAGE_A_PROJETER + ' introuvable : lancer mac_setup.py et lignes_setup.py avant')

if not ecrans_secondaires:
    print('Un seul écran vu : le projecteur est débranché ou en recopie vidéo. Fenêtre non ouverte.')
else:
    projecteur = ecrans_secondaires[0]
    if SALLE_ALLUMEE:
        claire = op('/project1/essai_clair') or op('/project1').create(levelTOP, 'essai_clair')
        claire.inputConnectors[0].connect(op('/project1/' + IMAGE_A_PROJETER))
        claire.par.gamma1 = 2.2
        claire.par.brightness1 = 2.5
        IMAGE_A_PROJETER = 'essai_clair'
    fenetre.par.winop = IMAGE_A_PROJETER
    fenetre.par.borders = False
    fenetre.par.size = 'fill'
    fenetre.par.monitor = projecteur.index
    fenetre.par.winopen.pulse()
    print(f'{IMAGE_A_PROJETER} envoyée sur l\'écran {projecteur.index} ({projecteur.width}×{projecteur.height})')
