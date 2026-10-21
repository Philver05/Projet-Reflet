reseau = op('/project1')

if op('/project1/son_niveau') is None or op('/project1/son_force') is None:
    raise RuntimeError('chaîne du son introuvable : lancer son_setup.py avant son_verif_setup.py')

# Le calcul vit dans un vrai fichier du dépôt, copié dans un Text DAT pour garder son état entre les images
module = op('/project1/son_verif_mesure') or reseau.create(textDAT, 'son_verif_mesure')
module.text = open(project.folder + '/son_verif_mesure.py', encoding='utf-8').read()
force = op('/project1/son_force')
module.nodeX = force.nodeX + 150
module.nodeY = force.nodeY
module.module.demarrer()
