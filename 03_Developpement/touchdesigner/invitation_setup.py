SEUIL_PRESENCE = 0.02
DELAI_APPARITION = 4
DELAI_DISPARITION = 0.5
RAYON = 0.07
DOUCEUR = 0.5
AMPLITUDE_X = 0.35
AMPLITUDE_Y = 0.28

reseau = op('/project1')
forme = op('/project1/org_forme')
entree = op('/project1/org_entree')
revele_flou = op('/project1/revele_flou')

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


# La présence se lit sur org_forme, avant l'ajout de la graine : sinon la graine se détecterait elle-même
absence = obtenir('inv_absence', constantCHOP)
regler(absence, 'name0', 'absence')
regler(absence, 'value0', expr=f"1 if op('/project1/energie_brute')[0].eval() < {SEUIL_PRESENCE} else 0")

force = obtenir('inv_force', lagCHOP)
force.inputConnectors[0].connect(absence)
regler(force, 'lag1', DELAI_APPARITION)
regler(force, 'lag2', DELAI_DISPARITION)

graine = obtenir('inv_graine', circleTOP)
regler(graine, 'outputresolution', 'custom')
regler(graine, 'resolutionw', expr="op('/project1/org_forme').width")
regler(graine, 'resolutionh', expr="op('/project1/org_forme').height")
regler(graine, 'radiusx', RAYON)
regler(graine, 'radiusy', RAYON)
regler(graine, 'softness', DOUCEUR)
regler(graine, 'centerx', expr=f"{AMPLITUDE_X} * math.sin(absTime.seconds * 0.13)")
regler(graine, 'centery', expr=f"{AMPLITUDE_Y} * math.sin(absTime.seconds * 0.09 + 1.3)")

intensite = obtenir('inv_intensite', constantTOP)
for canal in ('colorr', 'colorg', 'colorb', 'alpha'):
    regler(intensite, canal, expr="op('/project1/inv_force')[0].eval()")

ponderee = obtenir('inv_graine_ponderee', compositeTOP)
ponderee.inputConnectors[0].connect(graine)
ponderee.inputConnectors[1].connect(intensite)
regler(ponderee, 'operand', 'multiply')

inv_forme = obtenir('inv_forme', compositeTOP)
inv_forme.inputConnectors[0].connect(forme)
inv_forme.inputConnectors[1].connect(ponderee)
regler(inv_forme, 'operand', 'add')

# Un Composite TOP prend la taille de sa dernière entrée (ici un Constant TOP en 256×256) : on impose celle de la forme
for noeud in (ponderee, inv_forme):
    regler(noeud, 'outputresolution', 'custom')
    regler(noeud, 'resolutionw', expr="op('/project1/org_forme').width")
    regler(noeud, 'resolutionh', expr="op('/project1/org_forme').height")

entree.inputConnectors[0].connect(inv_forme)
revele_flou.inputConnectors[0].connect(inv_forme)

for i, noeud in enumerate((absence, force, graine, intensite, ponderee, inv_forme)):
    noeud.nodeX = forme.nodeX + 150 * i
    noeud.nodeY = forme.nodeY - 250

print('Entrée org_entree :', [e.name for e in entree.inputs])
print('Entrée revele_flou :', [e.name for e in revele_flou.inputs])
print('Absence :', absence[0].eval(), '/ force de la graine :', round(force[0].eval(), 2))
print('Paramètres introuvables :', manquants or 'aucun')
