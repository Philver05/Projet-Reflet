import numpy as np

GAMMA = 0.5
QUANTILE_PLEIN = 0.9
PLEIN_DEFAUT = 0.4

reseau = op('/project1')
revele = op('/project1/revele')
comp = op('/project1/comp2')

manquants = []


def obtenir(nom, type_op):
    noeud = op('/project1/' + nom)
    if noeud is not None and not isinstance(noeud, type_op):
        noeud.destroy()
        noeud = None
    return noeud or reseau.create(type_op, nom)


def regler(noeud, nom, valeur):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    par.mode = ParMode.CONSTANT
    par.val = valeur


# comp2 multiplie la génération par revele, qui dépasse rarement 0,4 : le masque de mouvement marque surtout
# les contours du corps, et le flou de revele les étale. Les fleurs s'affichaient à cette fraction de leur éclat.
# Le gain est calé sur un centile de la vraie zone active (PLEIN atteint = pleine luminosité), puis un gamma < 1
# adoucit le reste. 0 reste 0 : la mort lente se termine au même moment. Le pollen continue de lire revele brut.
masque = revele.numpyArray()[..., 0]
actif = masque > 0.02
mesure = int(actif.sum()) > 1000
if mesure:
    mediane = float(np.median(masque[actif]))
    PLEIN = min(max(float(np.quantile(masque[actif], QUANTILE_PLEIN)), 0.15), 1.0)
else:
    PLEIN = PLEIN_DEFAUT

code = obtenir('revele_affiche_code', textDAT)
code.text = f'#define GAMMA {float(GAMMA)}\n#define PLEIN {PLEIN:.4f}\n' + '''out vec4 fragColor;
void main()
{
    float masque = clamp(texture(sTD2DInputs[0], vUV.st).r / PLEIN, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(vec3(pow(masque, GAMMA)), 1.0));
}
'''
affiche = obtenir('revele_affiche', glslTOP)
regler(affiche, 'pixeldat', code.path)
# Un GLSL TOP créé par script sort en 256×256 par défaut : on lui impose la taille de son entrée 0
regler(affiche, 'outputresolution', 'useinput')
regler(affiche, 'format', 'rgba16float')
affiche.inputConnectors[0].connect(revele)
comp.inputConnectors[1].connect(affiche)
# Un Composite TOP prend la taille de sa dernière entrée : sans ceci, comp2 prenait la taille de revele_affiche
regler(comp, 'outputresolution', 'custom')
for nom, dimension in (('resolutionw', 'width'), ('resolutionh', 'height')):
    getattr(comp.par, nom).expr = f"op('/project1/StreamDiffusionTD/out1').{dimension}"
    getattr(comp.par, nom).mode = ParMode.EXPRESSION

affiche.nodeX = revele.nodeX + 150
affiche.nodeY = revele.nodeY
code.nodeX = affiche.nodeX
code.nodeY = affiche.nodeY - 150

affiche.cook(force=True)
print('Shader revele_affiche :', affiche.errors() or affiche.warnings() or 'compilé sans erreur')
if mesure:
    affichee = min(mediane / PLEIN, 1.0) ** GAMMA
    print(f"Masque dans la zone active : médiane {mediane:.2f}, pleine luminosité dès {PLEIN:.2f}, médiane affichée à {affichee:.2f}")
else:
    print(f"Pas assez de mouvement pour mesurer : pleine luminosité dès {PLEIN:.2f} (valeur par défaut). Bouger puis relancer.")
print('Entrées comp2 :', [e.name for e in comp.inputs])
print('Paramètres introuvables :', manquants or 'aucun')
