"""Reconstruit toute l'installation dans reflet_mac.toe, dans l'ordre : présence, lignes, vivant, son, projecteur.

Personne ne doit être sous la Kinect pendant les 10 secondes qui suivent : le sol vide est mémorisé.

exec(open(project.folder + '/tout_setup.py', encoding='utf-8').read())

Deux versions de l'installation, choisies par MODE avant de lancer le script :
MODE = 'sol' : la Kinect au plafond regarde le sol, on marche dans l'image (version par défaut).
MODE = 'mur' : la Kinect est sous la projection, face au public. Le mur est un miroir : on y voit sa silhouette
de lumière, les lignes la contournent et on attrape les animaux avec la main.
"""

MODE = globals().get('MODE') or op('/project1').fetch('mode', 'sol')
op('/project1').store('mode', MODE)
print('Mode :', MODE)

ETAPES = ('mac_setup.py', 'kinect_setup.py', 'lignes_setup.py', 'vivant_setup.py', 'son_setup.py', 'yeux_setup.py', 'projecteur_setup.py')

for etape in ETAPES:
    print('>>>', etape)
    # Chaque script reçoit ses propres variables : les réglages de l'un ne débordent pas sur le suivant
    exec(open(project.folder + '/' + etape, encoding='utf-8').read(), dict(globals()))
print('Installation reconstruite.')
