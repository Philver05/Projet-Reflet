GRAIN = 0.012
VITESSE = 3.0
SEUIL_BAS = 0.75
SEUIL_HAUT = 0.85
TEINTE = (1.0, 0.85, 0.45)
INTENSITE = 0.7
LUEUR = 3
DECLIN = 0.96
CONTENU_BAS = 0.05
CONTENU_HAUT = 0.3
FLOU_CONTENU = 6
ECLAT_FLEURS = 1.6

reseau = op('/project1')
source = op('/project1/inv_forme') or op('/project1/org_forme')
graine = op('/project1/inv_graine_ponderee')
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
        try:
            par.val = valeur
        except Exception:
            manquants.append(f'{noeud.name}.{nom}={valeur}')


def constante(nom, valeurs, taille_de=None):
    noeud = obtenir(nom, constantTOP)
    for canal, valeur in zip(('colorr', 'colorg', 'colorb', 'alpha'), valeurs):
        regler(noeud, canal, valeur)
    if taille_de is not None:
        regler(noeud, 'outputresolution', 'custom')
        regler(noeud, 'resolutionw', expr=f"op('{taille_de.path}').width")
        regler(noeud, 'resolutionh', expr=f"op('{taille_de.path}').height")
    return noeud


def composer(nom, a, b, operation):
    noeud = obtenir(nom, compositeTOP)
    noeud.inputConnectors[0].connect(a)
    if b is not None:
        noeud.inputConnectors[1].connect(b)
    regler(noeud, 'operand', operation)
    return noeud


def mesurer_soustraction():
    a = constante('pol_test_a', (1, 1, 1, 1))
    b = constante('pol_test_b', (0.25, 0.25, 0.25, 1))
    test = composer('pol_test', a, b, 'subtract')
    test.cook(force=True)
    valeur = float(test.numpyArray()[0][0][0])
    for noeud in (test, a, b):
        noeud.destroy()
    return valeur


# Le sens de la soustraction du Composite TOP est vérifié sur deux couleurs connues plutôt que supposé
VALEUR_TEST = mesurer_soustraction()
ENTREE0_MOINS_ENTREE1 = VALEUR_TEST > 0.5


def soustraire(nom, a, b):
    if ENTREE0_MOINS_ENTREE1:
        return composer(nom, a, b, 'subtract')
    return composer(nom, b, a, 'subtract')


ancien = op('/project1/pol_frais')
if ancien:
    ancien.destroy()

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

# Trace courte : le maximum la fait apparaître dès la première image, le déclin l'éteint en ~2 s (16 bits, sinon résidu figé)
retour = obtenir('pol_retour', feedbackTOP)
retour.inputConnectors[0].connect(source)
declin = composer('pol_declin', retour, constante('pol_declin_k', (DECLIN, DECLIN, DECLIN, 1.0)), 'multiply')
trace = composer('pol_trace', source, declin, 'maximum')
regler(retour, 'top', 'pol_trace')
for noeud in (retour, declin, trace):
    regler(noeud, 'format', 'rgba16float')

# Là où une fleur est réellement dessinée, le pollen s'efface à la même vitesse : un fondu enchaîné, pas un minuteur
lumiere = obtenir('pol_lumiere', monochromeTOP)
lumiere.inputConnectors[0].connect(comp)
contenu = obtenir('pol_contenu', levelTOP)
contenu.inputConnectors[0].connect(lumiere)
regler(contenu, 'inlow', CONTENU_BAS)
regler(contenu, 'inhigh', CONTENU_HAUT)
contenu_flou = obtenir('pol_contenu_flou', blurTOP)
contenu_flou.inputConnectors[0].connect(contenu)
regler(contenu_flou, 'size', FLOU_CONTENU)

attente = soustraire('pol_base', trace, contenu_flou)
avec_graine = composer('pol_avec_graine', attente, graine, 'add')
points = composer('pol_points', avec_graine, seuil, 'multiply')

# Couleur : or tant que rien n'a poussé, puis la couleur de la fleur qui apparaît dessous
inverse = soustraire('pol_inverse', constante('pol_blanc', (1, 1, 1, 1), taille_de=comp), contenu_flou)
couleur = constante('pol_couleur', tuple(v * INTENSITE for v in TEINTE) + (1.0,))
dore = composer('pol_dore', inverse, couleur, 'multiply')
fleurs = obtenir('pol_fleurs', blurTOP)
fleurs.inputConnectors[0].connect(comp)
regler(fleurs, 'size', 8)
k = ECLAT_FLEURS * INTENSITE
fleurs_vives = composer('pol_fleurs_vives', fleurs, constante('pol_fleurs_k', (k, k, k, 1.0)), 'multiply')
vers_fleur = composer('pol_vers_fleur', fleurs_vives, contenu_flou, 'multiply')
melange = composer('pol_melange', dore, vers_fleur, 'add')

teinte = composer('pol_teinte', points, melange, 'multiply')

lueur = obtenir('pol_lueur', blurTOP)
lueur.inputConnectors[0].connect(teinte)
regler(lueur, 'size', LUEUR)
eclat = composer('pol_eclat', teinte, lueur, 'add')

sortie = composer('sortie', comp, eclat, 'add')
regler(fenetre, 'winop', 'sortie')

rangee1 = (scintille, seuil, retour, declin, trace, attente, avec_graine, points, teinte, lueur, eclat)
rangee2 = (lumiere, contenu, contenu_flou, inverse, dore, fleurs, fleurs_vives, vers_fleur, melange)
for i, noeud in enumerate(rangee1):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY - 250
for i, noeud in enumerate(rangee2):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY - 400
sortie.nodeX = comp.nodeX + 150
sortie.nodeY = comp.nodeY

print('Test de soustraction 1 - 0,25 =', round(VALEUR_TEST, 2), '->', 'entrée 0 moins entrée 1' if ENTREE0_MOINS_ENTREE1 else 'entrée 1 moins entrée 0 (entrées inversées)')
print('Trace :', [e.name for e in trace.inputs], '/ attente :', [e.name for e in attente.inputs])
print('Couleur du pollen :', [e.name for e in melange.inputs])
print('Entrées sortie :', [e.name for e in sortie.inputs])
print('Paramètres introuvables :', manquants or 'aucun')
