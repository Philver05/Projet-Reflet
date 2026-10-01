STYLE_ANCHOR = ", top down view, intricate details, dewdrops, soft glowing light, vibrant saturated colors, award winning botanical photography, black background"

PROMPT_CALME = "lush green leaves and delicate ferns, fresh foliage" + STYLE_ANCHOR
PROMPT_ENERGIE = "explosion of blooming wildflowers, blue cornflowers, white daisies with yellow centers, purple bellflowers, pink cosmos" + STYLE_ANCHOR

ENERGIE_MAX_PROVISOIRE = 0.1

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')
masque = op('/project1/MotionMask')


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


analyse = obtenir('energie_analyse', analyzeTOP)
analyse.inputConnectors[0].connect(masque)

brute = obtenir('energie_brute', toptoCHOP)
brute.par.top = 'energie_analyse'

lissee = obtenir('energie_lissee', lagCHOP)
lissee.inputConnectors[0].connect(brute)
lissee.par.lag1 = 0.2
lissee.par.lag2 = 1.5

energie = obtenir('energie', mathCHOP)
energie.inputConnectors[0].connect(lissee)
energie.par.fromrange1 = 0
energie.par.fromrange2 = ENERGIE_MAX_PROVISOIRE
energie.par.torange1 = 0
energie.par.torange2 = 1

for i, noeud in enumerate([analyse, brute, lissee, energie]):
    noeud.nodeX = masque.nodeX + 150 * i
    noeud.nodeY = masque.nodeY - 250

sd.seq.Promptdict.numBlocks = 2

sd.par.Promptdict0concept.mode = ParMode.CONSTANT
sd.par.Promptdict0concept.val = PROMPT_CALME
sd.par.Promptdict1concept.mode = ParMode.CONSTANT
sd.par.Promptdict1concept.val = PROMPT_ENERGIE

# Arrondi au dixième : le poids ne change que par paliers, StreamDiffusionTD n'est pas sollicité à chaque frame
NIVEAU = "round(max(0.0, min(1.0, op('/project1/energie')[0].eval())), 1)"
sd.par.Promptdict0weight.expr = "1 - " + NIVEAU
sd.par.Promptdict0weight.mode = ParMode.EXPRESSION
sd.par.Promptdict1weight.expr = NIVEAU
sd.par.Promptdict1weight.mode = ParMode.EXPRESSION

print('Menus Analyze TOP :', [(p.name, p.eval()) for p in analyse.pars() if p.isMenu and p.page.index == 0])
print('Prompt Blocks :', sd.seq.Promptdict.numBlocks)
print('Poids actuels : feuilles =', sd.par.Promptdict0weight.eval(), '/ fleurs =', sd.par.Promptdict1weight.eval())
