# L'IA livre 3 ou 4 images par seconde, TouchDesigner en affiche environ 25 : sans fondu, chaque génération remplace
# la précédente d'un coup. À chaque image de TouchDesigner, l'affichage glisse de GLISSEMENT vers la dernière image
# de l'IA (moyenne mobile exponentielle). À 25 images/s, 0,25 donne une constante de temps d'environ 0,15 s : la
# transition est presque finie avant l'image suivante. Si l'IA devient plus rapide, monter vers 0,4.
GLISSEMENT = globals().get('GLISSEMENT', 0.25)

reseau = op('/project1')
comp = op('/project1/comp2')
manquants = []


def obtenir(nom, type_op):
    noeud = op('/project1/' + nom)
    if noeud is not None and not isinstance(noeud, type_op):
        noeud.destroy()
        noeud = None
    return noeud or reseau.create(type_op, nom)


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


# Un fil ne traverse pas un COMP : un Select TOP va chercher la sortie de l'IA
source = obtenir('fondu_source', selectTOP)
regler(source, 'top', '/project1/StreamDiffusionTD/out1')

retour = obtenir('fondu_retour', feedbackTOP)
retour.inputConnectors[0].connect(source)

code = obtenir('fondu_code', textDAT)
code.text = f'#define GLISSEMENT {float(GLISSEMENT)}\n' + '''out vec4 fragColor;
void main()
{
    vec3 nouvelle = texture(sTD2DInputs[0], vUV.st).rgb;
    vec3 affichee = texture(sTD2DInputs[1], vUV.st).rgb;
    fragColor = TDOutputSwizzle(vec4(mix(affichee, nouvelle, GLISSEMENT), 1.0));
}
'''
ancien = op('/project1/fondu')
if ancien is not None:
    ancien.destroy()
fondu = reseau.create(glslTOP, 'fondu')
regler(fondu, 'pixeldat', code.path)
# Un GLSL TOP créé par script sort en 256×256 par défaut : il garde ici la taille de la génération
regler(fondu, 'outputresolution', 'useinput')
fondu.inputConnectors[0].connect(source)
fondu.inputConnectors[1].connect(retour)
regler(retour, 'top', fondu.name)
# En 8 bits, une moyenne mobile laisse un résidu figé de l'ancienne image (même piège que pour revele)
for noeud in (fondu, retour):
    regler(noeud, 'format', 'rgba16float')

comp.inputConnectors[0].connect(fondu)
# Un Composite TOP prend la taille de sa dernière entrée : comp2 garde explicitement la taille de la génération
regler(comp, 'outputresolution', 'custom')
regler(comp, 'resolutionw', expr="op('/project1/StreamDiffusionTD/out1').width")
regler(comp, 'resolutionh', expr="op('/project1/StreamDiffusionTD/out1').height")

for i, noeud in enumerate((source, retour, fondu, code)):
    noeud.nodeX = comp.nodeX - 600 + 150 * i
    noeud.nodeY = comp.nodeY - 150

fondu.cook(force=True)
print('Shader fondu :', fondu.errors() or fondu.warnings() or 'compilé sans erreur')
print('Entrées fondu :', [e.name for e in fondu.inputs], '/ entrées comp2 :', [e.name for e in comp.inputs])
print(f'Taille : {fondu.width}×{fondu.height}, glissement {GLISSEMENT} par image de TouchDesigner')
print('Paramètres introuvables :', manquants or 'aucun')
