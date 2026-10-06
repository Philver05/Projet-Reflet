GRAIN = 0.012
VITESSE = 3.0
SEUIL_BAS = 0.7
SEUIL_HAUT = 0.8
TEINTE = (1.0, 0.85, 0.45)
INTENSITE = 0.8
LUEUR = 3

reseau = op('/project1')
source = op('/project1/inv_forme') or op('/project1/org_forme')
comp = op('/project1/comp2')
fenetre = op('/project1/window1')

manquants = []


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


def regler(noeud, nom, valeur=None, expr=None):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    if expr is not None:
        par.expr = expr
        par.mode = ParMode.EXPRESSION
    else:
        par.mode = ParMode.CONSTANT
        par.val = valeur


scintille = obtenir('pol_scintille', noiseTOP)
regler(scintille, 'outputresolution', 'custom')
regler(scintille, 'resolutionw', expr=f"op('{source.path}').width")
regler(scintille, 'resolutionh', expr=f"op('{source.path}').height")
regler(scintille, 'mono', True)
regler(scintille, 'period', GRAIN)
regler(scintille, 'tz', expr=f"absTime.seconds * {VITESSE}")

seuil = obtenir('pol_seuil', levelTOP)
seuil.inputConnectors[0].connect(scintille)
regler(seuil, 'inlow', SEUIL_BAS)
regler(seuil, 'inhigh', SEUIL_HAUT)

# Le pollen ne vit que là où il y a du mouvement : il apparaît à 60 images par seconde, bien avant la génération
points = obtenir('pol_points', compositeTOP)
points.inputConnectors[0].connect(source)
points.inputConnectors[1].connect(seuil)
regler(points, 'operand', 'multiply')

couleur = obtenir('pol_couleur', constantTOP)
for canal, valeur in zip(('colorr', 'colorg', 'colorb'), TEINTE):
    regler(couleur, canal, valeur * INTENSITE)
regler(couleur, 'alpha', 1.0)

teinte = obtenir('pol_teinte', compositeTOP)
teinte.inputConnectors[0].connect(points)
teinte.inputConnectors[1].connect(couleur)
regler(teinte, 'operand', 'multiply')

lueur = obtenir('pol_lueur', blurTOP)
lueur.inputConnectors[0].connect(teinte)
regler(lueur, 'size', LUEUR)

eclat = obtenir('pol_eclat', compositeTOP)
eclat.inputConnectors[0].connect(teinte)
eclat.inputConnectors[1].connect(lueur)
regler(eclat, 'operand', 'add')

sortie = obtenir('sortie', compositeTOP)
sortie.inputConnectors[0].connect(comp)
sortie.inputConnectors[1].connect(eclat)
regler(sortie, 'operand', 'add')

regler(fenetre, 'winop', 'sortie')

for i, noeud in enumerate((scintille, seuil, points, couleur, teinte, lueur, eclat)):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY - 250
sortie.nodeX = comp.nodeX + 150
sortie.nodeY = comp.nodeY

print('Source du pollen :', source.name)
print('Entrées sortie :', [e.name for e in sortie.inputs])
print('window1 affiche :', fenetre.par.winop.eval() if getattr(fenetre.par, 'winop', None) is not None else '?')
print('Paramètres introuvables :', manquants or 'aucun')
