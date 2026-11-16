"""Reconstruit toute l'installation dans reflet_mac.toe, dans l'ordre : présence, lignes, vivant, contrôle, projecteur.

Personne ne doit être sous la Kinect pendant les 10 secondes qui suivent : le sol vide est mémorisé.

exec(open(project.folder + '/tout_setup.py', encoding='utf-8').read())
"""

ETAPES = ('mac_setup.py', 'kinect_setup.py', 'lignes_setup.py', 'vivant_setup.py', 'kinect_vue.py', 'projecteur_setup.py')

for etape in ETAPES:
    print('>>>', etape)
    # Chaque script reçoit ses propres variables : les réglages de l'un ne débordent pas sur le suivant
    exec(open(project.folder + '/' + etape, encoding='utf-8').read(), dict(globals()))
print('Installation reconstruite.')
