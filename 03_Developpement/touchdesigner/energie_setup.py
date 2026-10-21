STYLE_ANCHOR = ", top down view, intricate details, dewdrops, soft glowing light, vibrant saturated colors, award winning botanical photography, black background"

PROMPTS = [
    "lush green leaves and delicate ferns, fresh foliage" + STYLE_ANCHOR,
    "closed flower buds on green stems, unopened blue and white blossoms, young sprouts" + STYLE_ANCHOR,
    "explosion of blooming wildflowers, blue cornflowers, white daisies with yellow centers, purple bellflowers, pink cosmos" + STYLE_ANCHOR,
]

# Mesuré sur org_forme (blob flouté et seuillé) : scène vide ~0.003, mouvement ~0.11, pic ~0.31
ENERGIE_MIN = 0.02
ENERGIE_MAX = 0.25
# Montée rapide pour que les fleurs suivent le geste, descente lente pour garder la mort douce
MONTEE = 1
DESCENTE = 4

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')
masque = op('/project1/MotionMask')


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


analyse = obtenir('energie_analyse', analyzeTOP)
# Le blob de org_forme élimine le bruit de la webcam en pièce sombre : la moyenne brute de MotionMask restait noyée dedans
analyse.inputConnectors[0].connect(op('/project1/org_forme') or masque)
# En 8 bits, la moyenne d'un masque presque noir est arrondie à 1/255 ou 2/255 et ne suit plus le mouvement
analyse.par.format = 'rgba32float'

brute = obtenir('energie_brute', toptoCHOP)
brute.par.top = 'energie_analyse'

lissee = obtenir('energie_lissee', lagCHOP)
lissee.inputConnectors[0].connect(brute)
lissee.par.lag1 = MONTEE
lissee.par.lag2 = DESCENTE

energie = obtenir('energie', mathCHOP)
energie.inputConnectors[0].connect(lissee)
energie.par.fromrange1 = ENERGIE_MIN
energie.par.fromrange2 = ENERGIE_MAX
energie.par.torange1 = 0
energie.par.torange2 = 1

for i, noeud in enumerate([analyse, brute, lissee, energie]):
    noeud.nodeX = masque.nodeX + 150 * i
    noeud.nodeY = masque.nodeY - 250

sd.seq.Promptdict.numBlocks = len(PROMPTS)

# Paliers de 0.05 : le poids ne change pas à chaque frame, StreamDiffusionTD n'est pas sollicité en continu
# Le clap (son_setup.py) pousse l'énergie au maximum : relancer ce script ne doit pas couper ce lien
SOURCE = "max(op('/project1/energie')[0].eval(), op('/project1/son_force')[0].eval() if op('/project1/son_force') else 0.0)"
E = f"(round(max(0.0, min(1.0, {SOURCE})) * 20) / 20)"
POIDS = [
    f"max(0.0, 1 - 2 * {E})",
    f"1 - abs(2 * {E} - 1)",
    f"max(0.0, 2 * {E} - 1)",
]

for i, (prompt, poids) in enumerate(zip(PROMPTS, POIDS)):
    concept = getattr(sd.par, 'Promptdict%dconcept' % i)
    concept.mode = ParMode.CONSTANT
    concept.val = prompt
    weight = getattr(sd.par, 'Promptdict%dweight' % i)
    weight.expr = poids
    weight.mode = ParMode.EXPRESSION

print('Format analyse :', analyse.par.format.eval())
print('Prompt Blocks :', sd.seq.Promptdict.numBlocks)
print('Poids actuels : feuilles / bourgeons / fleurs =', [round(getattr(sd.par, 'Promptdict%dweight' % i).eval(), 2) for i in range(len(PROMPTS))])
