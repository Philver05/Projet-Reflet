# Direction « sous-bois bioluminescent » (21 oct), choisie sur la planche 04_Documentation/exploration-visuelle :
# des sujets plats, vus du dessus, qui émettent leur propre lumière. « botanical photography » est retiré,
# car il ramenait des bouquets vus de côté, avec leurs tiges.
STYLE_ANCHOR = ", top down view, seen from directly above, bioluminescent glow, luminous, intricate details, vibrant saturated colors, dark, black background"

PROMPTS = [
    # 30 oct. : l'ancien prompt (« lichen patterns, soft teal glow ») donnait des nuages verts flous. Des filaments
    # qui rampent vont dans le sens du front de pousse (front_setup.py)
    "thin branching bioluminescent lichen filaments creeping across dark forest floor, fine teal threads" + STYLE_ANCHOR,
    "glowing mycelium network spreading on dark ground, luminous cyan filaments and tiny glowing buds" + STYLE_ANCHOR,
    "luminous bioluminescent blossoms opening, glowing magenta and cyan petals with fine veins, delicate stamens, sparkling spores, macro detail" + STYLE_ANCHOR,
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
