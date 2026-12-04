"""Reconstruit toute l'installation dans reflet_mac.toe, dans l'ordre : présence, lignes, vivant, son, projecteur.

Personne ne doit être sous la Kinect pendant les 10 secondes qui suivent : le sol vide est mémorisé.

exec(open(project.folder + '/tout_setup.py', encoding='utf-8').read())

Deux versions de l'installation, choisies par MODE avant de lancer le script :
MODE = 'sol' : la Kinect au plafond regarde le sol, on marche dans l'image (version par défaut).
MODE = 'mur' : la Kinect est sous la projection, face au public. Le mur est un miroir : on y voit sa silhouette
de lumière, les lignes la contournent et on attrape les animaux avec la main.

Au mur, FENETRE = True (par défaut) lance « La fenêtre » par-dessus : l'aquarium en perspective qui suit la tête,
avec la sculpture du visiteur et la lave à plusieurs (fenetre_essai.py), et le journal continu (journal_setup.py).
Le jeu des animaux et son son sont alors coupés. FENETRE = False garde le jeu des animaux du 18 nov.
"""

MODE = globals().get('MODE') or op('/project1').fetch('mode', 'sol')
FENETRE = globals().get('FENETRE', MODE == 'mur')
if FENETRE:
    # Réglages de la Kinect validés au hall le 1er déc. pour la fenêtre (face au public, portée de 6 m)
    for nom, valeur in (('MIROIR', True), ('DISTANCE_MAX_MM', 6000), ('DISTANCE_DE_JEU_MIN_MM', 1000)):
        globals().setdefault(nom, valeur)
op('/project1').store('mode', MODE)
print('Mode :', MODE)

ETAPES = ('mac_setup.py', 'kinect_setup.py', 'lignes_setup.py', 'vivant_setup.py', 'son_setup.py', 'yeux_setup.py', 'projecteur_setup.py')

for etape in ETAPES:
    print('>>>', etape)
    # Chaque script reçoit ses propres variables : les réglages de l'un ne débordent pas sur le suivant
    exec(open(project.folder + '/' + etape, encoding='utf-8').read(), dict(globals()))
if FENETRE:
    for etape in ('fenetre_essai.py', 'journal_setup.py'):
        print('>>>', etape)
        exec(open(project.folder + '/' + etape, encoding='utf-8').read(), dict(globals()))
    op('/project1/sc_meneur').par.active = False
    # Le son du jeu des animaux se tait : son_fenetre_setup.py branche les sons de l'aquarium sur la même sortie
    exec(open(project.folder + '/son_fenetre_setup.py', encoding='utf-8').read(), dict(globals()))
    # Le clap : le micro de la Kinect écoute la salle, un son bref et fort lance une onde de choc
    exec(open(project.folder + '/clap_setup.py', encoding='utf-8').read(), dict(globals()))
    if op('/project1/kn_vue') is not None:
        op('/project1/kn_vue').par.winclose.pulse()
    op('/project1/window1').par.winop = '/project1/fe_finale'
    print('Fenêtre envoyée au projecteur (fe_finale).')
print('Installation reconstruite.')
