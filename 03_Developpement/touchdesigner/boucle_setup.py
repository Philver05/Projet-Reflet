# Boucle caméra/projection (confirmée le 21 oct : objectif couvert, la végétation se calme). La caméra voit la
# projection : chaque changement projeté (nouvelle image de l'IA, fleurs qui fanent) était compté comme du mouvement
# et nourrissait la génération. On sait ce qu'on projette : là où la projection vient de changer, on ignore le
# « mouvement ». Suppose un alignement caméra/projection à jour (aligne_calibrage).
DECLIN = 0.7            # mémoire des changements projetés : couvre le délai projecteur -> caméra (~5 images)
FLOU = 0.02             # flou du relevé, en part de la largeur : une petite spore pèse peu, une zone de végétation beaucoup
DEBUT = globals().get('DEBUT', 0.03)
PLEIN = globals().get('PLEIN', 0.12)

reseau = op('/project1')
sortie = op('/project1/sortie')
difference = op('/project1/sub1')
amplification = op('/project1/level1')
selection_camera = op('/project1/cacheselect1')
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


def shader(nom, entrees, definitions, corps):
    code = obtenir(nom + '_code', textDAT)
    code.text = '\n'.join(f'#define {cle} {valeur}' for cle, valeur in definitions.items()) + '\n' + corps
    ancien = op('/project1/' + nom)
    if ancien is not None:
        ancien.destroy()
    noeud = reseau.create(glslTOP, nom)
    regler(noeud, 'pixeldat', code.path)
    regler(noeud, 'outputresolution', 'useinput')
    for i, entree in enumerate(entrees):
        noeud.inputConnectors[i].connect(entree)
    return noeud, code


# Image projetée à l'image précédente : un Feedback TOP la lit sans créer de cycle (la sortie dépend du mouvement)
noir = obtenir('proj_noir', constantTOP)
regler(noir, 'outputresolution', 'custom')
# Taille figée au lancement : une expression qui lirait sortie.width recréerait la dépendance circulaire
regler(noir, 'resolutionw', int(sortie.width))
regler(noir, 'resolutionh', int(sortie.height))
precedente = obtenir('proj_precedente', feedbackTOP)
precedente.inputConnectors[0].connect(noir)
regler(precedente, 'top', 'sortie')

# Même écart dans le temps que la caméra (cacheselect1), pour comparer des changements comparables
cache = obtenir('proj_cache', cacheTOP)
cache.inputConnectors[0].connect(precedente)
regler(cache, 'cachesize', 8)
ancienne = obtenir('proj_ancienne', cacheselectTOP)
regler(ancienne, 'cachetop', cache.name)
regler(ancienne, 'index', int(selection_camera.par.index.eval()) if selection_camera is not None else -6)

retour = obtenir('proj_retour', feedbackTOP)
retour.inputConnectors[0].connect(precedente)
changement, code_changement = shader('proj_changement', (precedente, ancienne, retour), {'DECLIN': float(DECLIN)}, '''out vec4 fragColor;
float luminance(vec3 c)
{
    return dot(c, vec3(0.299, 0.587, 0.114));
}
void main()
{
    vec2 uv = vUV.st;
    float maintenant = luminance(texture(sTD2DInputs[0], uv).rgb);
    float avant = luminance(texture(sTD2DInputs[1], uv).rgb);
    float memoire = texture(sTD2DInputs[2], uv).r * DECLIN;
    fragColor = TDOutputSwizzle(vec4(vec3(max(abs(maintenant - avant), memoire)), 1.0));
}
''')
regler(retour, 'top', changement.name)
for noeud in (retour, changement):
    regler(noeud, 'format', 'rgba16float')

releve = obtenir('proj_releve', blurTOP)
releve.inputConnectors[0].connect(changement)
regler(releve, 'size', expr=f"op('{changement.path}').width * {FLOU}")

net, code_net = shader('mouvement_net', (difference, releve), {'DEBUT': float(DEBUT), 'PLEIN': float(PLEIN)}, '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec3 mouvement = texture(sTD2DInputs[0], uv).rgb;
    float projection = texture(sTD2DInputs[1], uv).r;
    float ignore = smoothstep(DEBUT, PLEIN, projection);
    fragColor = TDOutputSwizzle(vec4(mouvement * (1.0 - ignore), 1.0));
}
''')
amplification.inputConnectors[0].connect(net)

for i, noeud in enumerate((noir, precedente, cache, ancienne, retour, changement, releve, net)):
    noeud.nodeX = difference.nodeX + 150 * i
    noeud.nodeY = difference.nodeY - 300
for i, noeud in enumerate((code_changement, code_net)):
    noeud.nodeX = difference.nodeX + 750 + 150 * i
    noeud.nodeY = difference.nodeY - 450

for noeud in (changement, net):
    noeud.cook(force=True)
    print('Shader', noeud.name, ':', noeud.errors() or noeud.warnings() or 'compilé sans erreur')
print('Entrée de level1 :', [e.name for e in amplification.inputs], '/ entrées mouvement_net :', [e.name for e in net.inputs])
releve.cook(force=True)
image = releve.numpyArray()[..., 0]
print(f"Relevé des changements projetés : moyenne {image.mean():.3f}, {(image > DEBUT).mean():.0%} de l'image au-dessus du seuil {DEBUT}")
print('Paramètres introuvables :', manquants or 'aucun')
print('Pour désactiver le masque : relier level1 directement à sub1.')
