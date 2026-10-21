FLOU = 12
SEUIL_BAS = 0.08
SEUIL_HAUT = 0.2
GRAIN_BRUIT = 0.1
VITESSE_BRUIT = 0.1

reseau = op('/project1')
masque = op('/project1/MotionMask')
sd = op('/project1/StreamDiffusionTD')


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


flou1 = obtenir('org_flou1', blurTOP)
flou1.inputConnectors[0].connect(masque)
flou1.par.size = FLOU

flou2 = obtenir('org_flou2', blurTOP)
flou2.inputConnectors[0].connect(flou1)
flou2.par.size = FLOU

# Le flou arrondit la silhouette, le Level remonte le contraste : blob lisse à bord net, comme level10 → blur3 → blur3 → level12 dans la référence
forme = obtenir('org_forme', levelTOP)
forme.inputConnectors[0].connect(flou2)
forme.par.inlow = SEUIL_BAS
forme.par.inhigh = SEUIL_HAUT

bruit = obtenir('org_bruit', noiseTOP)
bruit.par.mono = False
bruit.par.period = GRAIN_BRUIT
bruit.par.tz.expr = f"absTime.seconds * {VITESSE_BRUIT}"
bruit.par.tz.mode = ParMode.EXPRESSION

entree = op('/project1/org_entree')
if entree is not None and not isinstance(entree, compositeTOP):
    # Depuis le 21 oct, org_entree est le GLSL en palette douce de entree_setup.py : on ne le remplace pas
    print('org_entree vient de entree_setup.py : laissé tel quel')
else:
    entree = obtenir('org_entree', compositeTOP)
    entree.inputConnectors[0].connect(forme)
    entree.inputConnectors[1].connect(bruit)
    entree.par.operand = 'multiply'

    for connecteur in sd.inputConnectors:
        if any(lien.owner == masque for lien in connecteur.connections):
            connecteur.connect(entree)

revele_flou = op('/project1/revele_flou')
if revele_flou:
    revele_flou.inputConnectors[0].connect(forme)

energie_analyse = op('/project1/energie_analyse')
if energie_analyse:
    energie_analyse.inputConnectors[0].connect(forme)

for i, noeud in enumerate((flou1, flou2, forme, bruit, entree)):
    noeud.nodeX = masque.nodeX + 150 * i
    noeud.nodeY = masque.nodeY - 500

print('Entrées StreamDiffusionTD :', [e.name for e in sd.inputs])
print('Révélation branchée sur la forme organique :', bool(revele_flou))
