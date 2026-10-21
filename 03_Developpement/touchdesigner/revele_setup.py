FLOU = 15
VITESSE = 0.04

reseau = op('/project1')
existant = op('/project1/revele')
if existant is not None and existant.OPType == 'glslTOP':
    raise RuntimeError('revele a été remplacé le 21 oct par le shader de apparition_setup.py : relancer ce script-là')
masque = op('/project1/MotionMask')
comp = op('/project1/comp2')


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


flou = obtenir('revele_flou', blurTOP)
flou.inputConnectors[0].connect(masque)
flou.par.size = FLOU

retour = obtenir('revele_retour', feedbackTOP)
retour.inputConnectors[0].connect(flou)

revele = obtenir('revele', crossTOP)
revele.inputConnectors[0].connect(retour)
revele.inputConnectors[1].connect(flou)
revele.par.cross = VITESSE

retour.par.top = 'revele'

# En 8 bits, un fondu lent reste bloqué sur un résidu (0.96 x 10/255 s'arrondit encore à 10/255)
for noeud in (flou, retour, revele):
    noeud.par.format = 'rgba16float'

comp.inputConnectors[1].connect(revele)

for i, noeud in enumerate((flou, retour, revele)):
    noeud.nodeX = masque.nodeX + 150 * i
    noeud.nodeY = masque.nodeY + 250

print('Entrées comp2 :', [entree.name for entree in comp.inputs])
print('Flou :', flou.par.size.eval(), '/ vitesse :', revele.par.cross.eval())
