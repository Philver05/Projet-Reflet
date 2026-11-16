"""Envoie l'image finale en plein écran sur le projecteur (le premier écran qui n'est pas celui du Mac).

exec(open(project.folder + '/projecteur_setup.py', encoding='utf-8').read())

Pour fermer : op('/project1/window1').par.winclose.pulse()
"""

IMAGE_A_PROJETER = globals().get('IMAGE_A_PROJETER', 'lg_finale')

fenetre = op('/project1/window1')
ecrans_secondaires = [ecran for ecran in monitors if not ecran.isPrimary]
if fenetre is None or op('/project1/' + IMAGE_A_PROJETER) is None:
    raise RuntimeError('window1 ou ' + IMAGE_A_PROJETER + ' introuvable : lancer mac_setup.py et lignes_setup.py avant')

if not ecrans_secondaires:
    print('Un seul écran vu : le projecteur est débranché ou en recopie vidéo. Fenêtre non ouverte.')
else:
    projecteur = ecrans_secondaires[0]
    fenetre.par.winop = IMAGE_A_PROJETER
    fenetre.par.borders = False
    fenetre.par.size = 'fill'
    fenetre.par.monitor = projecteur.index
    fenetre.par.winopen.pulse()
    print(f'{IMAGE_A_PROJETER} envoyée sur l\'écran {projecteur.index} ({projecteur.width}×{projecteur.height})')
