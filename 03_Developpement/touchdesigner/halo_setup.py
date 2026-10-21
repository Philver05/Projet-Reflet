PROCHE = 0.5
LARGE = 0.8
RAYON_PROCHE = 0.012
RAYON_LARGE = 0.055

reseau = op('/project1')
comp = op('/project1/comp2')
sortie = op('/project1/sortie')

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
        par.val = valeur


# Deux flous à des rayons proportionnels à la largeur de l'image : le halo garde la même allure
# quelle que soit la résolution choisie dans resolution_setup.py
flous = []
for nom, rayon in (('halo_proche', RAYON_PROCHE), ('halo_large', RAYON_LARGE)):
    flou = obtenir(nom, blurTOP)
    flou.inputConnectors[0].connect(comp)
    regler(flou, 'size', expr=f"op('{comp.path}').width * {rayon}")
    flous.append(flou)

code = obtenir('halo_code', textDAT)
code.text = f'#define PROCHE {float(PROCHE)}\n#define LARGE {float(LARGE)}\n' + '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec3 image = texture(sTD2DInputs[0], uv).rgb;
    vec3 proche = texture(sTD2DInputs[1], uv).rgb;
    vec3 large = texture(sTD2DInputs[2], uv).rgb;
    vec3 lumiere = 1.0 - (1.0 - image) * (1.0 - PROCHE * proche) * (1.0 - LARGE * large);
    fragColor = TDOutputSwizzle(vec4(clamp(lumiere, 0.0, 1.0), 1.0));
}
'''

# Mode « screen » plutôt qu'une addition : la lumière se cumule sans jamais saturer d'un coup en blanc.
# Le shader est recréé à chaque lancement pour garder l'ordre de ses trois entrées.
ancien = op('/project1/halo')
if ancien is not None:
    ancien.destroy()
halo = reseau.create(glslTOP, 'halo')
regler(halo, 'pixeldat', code.path)
# Un GLSL TOP créé par script sort en 256×256 par défaut : on lui impose la taille de son entrée 0
regler(halo, 'outputresolution', 'useinput')
for i, entree in enumerate((comp, *flous)):
    halo.inputConnectors[i].connect(entree)

# Le pollen se pose ensuite par-dessus la végétation lumineuse
sortie.inputConnectors[0].connect(halo)

for i, noeud in enumerate((*flous, halo, code)):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY + 200

halo.cook(force=True)
print('Shader halo :', halo.errors() or halo.warnings() or 'compilé sans erreur')
print('Entrées halo :', [e.name for e in halo.inputs])
print('Entrées sortie :', [e.name for e in sortie.inputs])
for nom in ('StreamDiffusionTD/out1', 'comp2', 'halo', 'sortie', 'aligne', 'pol_pollen'):
    noeud = op('/project1/' + nom)
    if noeud is not None:
        print(f'  {nom} : {noeud.width}×{noeud.height}')
print('Paramètres introuvables :', manquants or 'aucun')
