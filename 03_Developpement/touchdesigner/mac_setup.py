"""Prépare reflet_mac.toe : les deux nœuds que lignes_setup.py attend du projet de l'école.

null1 porte le masque des personnes. Ici il est noir en attendant la Kinect (les marcheurs fictifs suffisent).
window1 est la fenêtre de sortie vers le projecteur, fermée par défaut.

exec(open(project.folder + '/mac_setup.py', encoding='utf-8').read())
"""

reseau = op('/project1')

presence_vide = reseau.op('presence_vide') or reseau.create(constantTOP, 'presence_vide')
for canal in ('colorr', 'colorg', 'colorb'):
    setattr(presence_vide.par, canal, 0)
presence_vide.par.outputresolution = 'custom'
presence_vide.par.resolutionw, presence_vide.par.resolutionh = 160, 90

masque = reseau.op('null1') or reseau.create(nullTOP, 'null1')
if not masque.inputs:
    masque.inputConnectors[0].connect(presence_vide)

fenetre = reseau.op('window1') or reseau.create(windowCOMP, 'window1')
presence_vide.nodeX, presence_vide.nodeY = -400, 0
masque.nodeX, masque.nodeY = -200, 0
fenetre.nodeX, fenetre.nodeY = 2400, 0
print('Prêt pour lignes_setup.py :', masque.path, fenetre.path)
