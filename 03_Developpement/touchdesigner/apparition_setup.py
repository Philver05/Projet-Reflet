# Le masque de révélation (Cross TOP à 0,04 vers la nouvelle forme) montait aussi lentement qu'il redescendait :
# mesuré à l'école, la végétation mettait 4,9 s à atteindre 80 % de son éclat. Ce shader garde la mort lente
# (DESCENTE = 0,04 par image, comme avant) mais fait apparaître 5 fois plus vite (MONTEE = 0,2 : 80 % en ~7 images).
# 1.0 (apparition instantanée) : valeur choisie par Philippe et validée au mur le 21 oct
MONTEE = globals().get('MONTEE', 1.0)
DESCENTE = 0.04

reseau = op('/project1')
flou = op('/project1/revele_flou')
retour = op('/project1/revele_retour')
manquants = []


def regler(noeud, nom, valeur):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    par.mode = ParMode.CONSTANT
    try:
        par.val = valeur
    except Exception:
        manquants.append(f'{noeud.name}.{nom}={valeur}')


code = op('/project1/revele_code') or reseau.create(textDAT, 'revele_code')
code.text = f'#define MONTEE {float(MONTEE)}\n#define DESCENTE {float(DESCENTE)}\n' + '''out vec4 fragColor;
void main()
{
    float cible = texture(sTD2DInputs[0], vUV.st).r;
    float actuel = texture(sTD2DInputs[1], vUV.st).r;
    float vitesse = cible > actuel ? MONTEE : DESCENTE;
    fragColor = TDOutputSwizzle(vec4(vec3(mix(actuel, cible, vitesse)), 1.0));
}
'''

# revele change de type (Cross -> GLSL) : on note d'abord les entrées qu'il alimentait (revele_affiche, pol_relais)
ancien = op('/project1/revele')
liens = []
position = (flou.nodeX + 300, flou.nodeY)
if ancien is not None:
    liens = [(lien.owner, lien.index) for lien in ancien.outputConnectors[0].connections]
    position = (ancien.nodeX, ancien.nodeY)
    ancien.destroy()
revele = reseau.create(glslTOP, 'revele')
regler(revele, 'pixeldat', code.path)
regler(revele, 'outputresolution', 'useinput')
regler(revele, 'format', 'rgba16float')
revele.inputConnectors[0].connect(flou)
revele.inputConnectors[1].connect(retour)
regler(retour, 'top', 'revele')
for proprietaire, index in liens:
    proprietaire.inputConnectors[index].connect(revele)
revele.nodeX, revele.nodeY = position
code.nodeX, code.nodeY = position[0], position[1] - 150

revele.cook(force=True)
print('Shader revele :', revele.errors() or revele.warnings() or 'compilé sans erreur')
print('Entrées revele :', [e.name for e in revele.inputs])
print('Alimente :', sorted({lien.owner.name for lien in revele.outputConnectors[0].connections}))
print(f'Taille : {revele.width}×{revele.height}, montée {MONTEE}, descente {DESCENTE} par image')
print('Paramètres introuvables :', manquants or 'aucun')
