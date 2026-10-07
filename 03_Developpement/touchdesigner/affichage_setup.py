import numpy as np

GAMMA = 0.5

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


# comp2 multiplie la génération par revele, qui passe l'essentiel de son temps entre 0,3 et 0,7 : les fleurs
# s'affichaient à cette fraction de leur éclat. Un gamma < 1 éclaircit ces valeurs intermédiaires mais laisse
# 0 à 0 et 1 à 1, donc l'apparition et la mort lente gardent leur durée. Le pollen continue de lire revele brut.
code = obtenir('revele_affiche_code', textDAT)
code.text = f'#define GAMMA {float(GAMMA)}\n' + '''out vec4 fragColor;
void main()
{
    float masque = clamp(texture(sTD2DInputs[0], vUV.st).r, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(vec3(pow(masque, GAMMA)), 1.0));
}
'''
affiche = obtenir('revele_affiche', glslTOP)
regler(affiche, 'pixeldat', code.path)
regler(affiche, 'format', 'rgba16float')
affiche.inputConnectors[0].connect(revele)
comp.inputConnectors[1].connect(affiche)

affiche.nodeX = revele.nodeX + 150
affiche.nodeY = revele.nodeY
code.nodeX = affiche.nodeX
code.nodeY = affiche.nodeY - 150

affiche.cook(force=True)
print('Shader revele_affiche :', affiche.errors() or affiche.warnings() or 'compilé sans erreur')
masque = revele.numpyArray()[..., 0]
actif = masque > 0.02
if actif.any():
    mediane = float(np.median(masque[actif]))
    print(f"Masque dans la zone active : médiane {mediane:.2f}, affichée à {mediane ** GAMMA:.2f}")
else:
    print('Masque vide pour l\'instant : bouger devant la caméra puis relancer pour voir la mesure')
print('Entrées comp2 :', [e.name for e in comp.inputs])
print('Paramètres introuvables :', manquants or 'aucun')
