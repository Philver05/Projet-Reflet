import numpy as np

GRAIN = 0.012
VITESSE = 3.0
DENSITE = 0.04
TEINTE = (1.0, 0.85, 0.45)
INTENSITE = 0.45
LUEUR = 2
DECLIN = 0.96
DISPARITION = 0.5
ECLAT_FLEURS = 1.6
ROSE = (1.0, 0.45, 0.7)
ENVOL = 0.9

reseau = op('/project1')
source = op('/project1/inv_forme') or op('/project1/org_forme')
graine = op('/project1/inv_graine_ponderee')
revele = op('/project1/revele')
comp = op('/project1/comp2')
fenetre = op('/project1/window1')

if revele is None:
    raise RuntimeError('revele introuvable : lancer revele_setup.py avant pollen_setup.py')

manquants = []

ANCIENS = ('pol_frais', 'pol_declin', 'pol_declin_k', 'pol_base', 'pol_avec_graine', 'pol_points',
           'pol_inverse', 'pol_blanc', 'pol_couleur', 'pol_dore', 'pol_fleurs_vives', 'pol_fleurs_k',
           'pol_vers_fleur', 'pol_melange', 'pol_teinte', 'pol_lumiere', 'pol_contenu', 'pol_contenu_flou')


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


def moyenne(nom):
    noeud = op('/project1/' + nom)
    if noeud is None:
        return None
    image = noeud.numpyArray()
    return f'{nom} {image[..., 0].mean():.3f}'


def brancher(noeud, entrees):
    # Un GLSL TOP neuf n'expose que 3 connecteurs pendant le script, et brancher depuis la sortie remplace l'entrée 0 :
    # chaque shader garde donc 3 entrées au plus, et un connecteur absent arrête le script au lieu de mal brancher
    for i, entree in enumerate(entrees):
        if i >= len(noeud.inputConnectors):
            raise RuntimeError(f'{noeud.name} : connecteur {i} absent, 3 entrées maximum par GLSL TOP')
        noeud.inputConnectors[i].connect(entree)


def shader(nom, entrees, definitions, corps):
    code = obtenir(nom + '_code', textDAT)
    entete = '\n'.join(f'#define {cle} {valeur}' for cle, valeur in definitions.items())
    code.text = entete + '\n' + corps
    # Recréé à chaque lancement : débrancher une entrée d'un TOP multi-entrées décale les suivantes et mélange l'ordre de sTD2DInputs
    ancien = op('/project1/' + nom)
    if ancien is not None:
        ancien.destroy()
    noeud = reseau.create(glslTOP, nom)
    regler(noeud, 'pixeldat', code.path)
    brancher(noeud, entrees)
    return noeud, code


for nom in ANCIENS:
    ancien = op('/project1/' + nom)
    if ancien:
        ancien.destroy()

if graine is None:
    graine = obtenir('pol_sans_graine', constantTOP)
    for canal, valeur in zip(('colorr', 'colorg', 'colorb', 'alpha'), (0, 0, 0, 1)):
        regler(graine, canal, valeur)

scintille = obtenir('pol_scintille', noiseTOP)
regler(scintille, 'outputresolution', 'custom')
regler(scintille, 'resolutionw', expr=f"op('{source.path}').width")
regler(scintille, 'resolutionh', expr=f"op('{source.path}').height")
regler(scintille, 'mono', True)
regler(scintille, 'period', GRAIN)
regler(scintille, 'tz', expr=f"absTime.seconds * {VITESSE}")

# Le seuil est calé sur la distribution réelle du bruit : seuls les DENSITE % de pixels les plus clairs deviennent des grains
scintille.cook(force=True)
SEUIL_BAS = float(np.quantile(scintille.numpyArray()[..., 0], 1.0 - DENSITE))
SEUIL_HAUT = min(SEUIL_BAS + 0.05, 1.0)
seuil = obtenir('pol_seuil', levelTOP)
seuil.inputConnectors[0].connect(scintille)
regler(seuil, 'inlow', SEUIL_BAS)
regler(seuil, 'inhigh', SEUIL_HAUT)

fleurs = obtenir('pol_fleurs', blurTOP)
fleurs.inputConnectors[0].connect(comp)
regler(fleurs, 'size', 8)

# La force du son (son_setup.py) arrive dans une image unie : un GLSL TOP lit des textures, pas des CHOP
son = obtenir('pol_son', constantTOP)
for canal in ('colorr', 'colorg', 'colorb'):
    if op('/project1/son_force') is not None:
        regler(son, canal, expr="max(0.0, min(1.0, op('/project1/son_force')[0].eval()))")
    else:
        regler(son, canal, 0)
regler(son, 'alpha', 1)

retour = obtenir('pol_retour', feedbackTOP)
retour.inputConnectors[0].connect(source)
trace, code_trace = shader('pol_trace', (source, retour), {'DECLIN': float(DECLIN)}, '''out vec4 fragColor;
void main()
{
    float mouvement = texture(sTD2DInputs[0], vUV.st).r;
    float memoire = texture(sTD2DInputs[1], vUV.st).r * DECLIN;
    fragColor = TDOutputSwizzle(vec4(vec3(max(mouvement, memoire)), 1.0));
}
''')
regler(retour, 'top', trace.name)
for noeud in (retour, trace):
    regler(noeud, 'format', 'rgba16float')

# Le pollen passe le relais au masque revele : il brille là où le mouvement est neuf, puis s'éteint
# à mesure que la plante se dévoile, y compris dans les creux sombres entre les fleurs.
# Trois entrées au plus par shader : pol_entrees réunit la graine (rouge) et la force du son (vert) dans une seule image.
# pol_relais range ensuite l'état dans trois canaux : rouge = pollen en attente, vert = part déjà passée aux plantes,
# bleu = pétales soulevés par un clap, seulement là où la végétation est déjà visible
entrees, code_entrees = shader('pol_entrees', (graine, son), {}, '''out vec4 fragColor;
void main()
{
    float graine = texture(sTD2DInputs[0], vUV.st).r;
    float son = clamp(texture(sTD2DInputs[1], vUV.st).r, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(graine, son, 0.0, 1.0));
}
''')

relais, code_relais = shader('pol_relais', (trace, revele, entrees), {'DISPARITION': float(DISPARITION)}, '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    float trace = texture(sTD2DInputs[0], uv).r;
    float revele = clamp(texture(sTD2DInputs[1], uv).r, 0.0, 1.0);
    vec2 entrees = texture(sTD2DInputs[2], uv).rg;
    float passe = smoothstep(0.0, DISPARITION, revele);
    float attente = clamp(trace * (1.0 - passe) + entrees.x, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(attente, passe, entrees.y * passe, 1.0));
}
''')

def couleur_glsl(rgb):
    return 'vec3({}, {}, {})'.format(*(float(v) for v in rgb))


# Les pétales lisent le même grain une seconde fois, décalé : deux fois plus de points, sans nouveau bruit à calculer
pollen, code_pollen = shader('pol_pollen', (relais, seuil, fleurs),
                             {'OR': couleur_glsl(TEINTE), 'ROSE': couleur_glsl(ROSE), 'INTENSITE': float(INTENSITE),
                              'ECLAT_FLEURS': float(ECLAT_FLEURS), 'ENVOL': float(ENVOL)},
                             '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec3 etat = texture(sTD2DInputs[0], uv).rgb;
    float grain = clamp(texture(sTD2DInputs[1], uv).r, 0.0, 1.0);
    float grain_decale = clamp(texture(sTD2DInputs[1], fract(uv + vec2(0.37, 0.61))).r, 0.0, 1.0);
    vec3 fleur = texture(sTD2DInputs[2], uv).rgb;
    vec3 couleur = mix(OR, fleur * ECLAT_FLEURS, etat.y) * INTENSITE;
    vec3 petales = ROSE * etat.z * max(grain, grain_decale) * ENVOL;
    fragColor = TDOutputSwizzle(vec4(couleur * etat.x * grain + petales, 1.0));
}
''')

lueur = obtenir('pol_lueur', blurTOP)
lueur.inputConnectors[0].connect(pollen)
regler(lueur, 'size', LUEUR)

eclat = obtenir('pol_eclat', compositeTOP)
eclat.inputConnectors[0].connect(pollen)
eclat.inputConnectors[1].connect(lueur)
regler(eclat, 'operand', 'add')

sortie = obtenir('sortie', compositeTOP)
# Si halo_setup.py a tourné, la végétation lumineuse passe sous le pollen au lieu de comp2 brut
sortie.inputConnectors[0].connect(op('/project1/halo') or comp)
sortie.inputConnectors[1].connect(eclat)
regler(sortie, 'operand', 'add')
regler(fenetre, 'winop', 'sortie')

rangee1 = (scintille, seuil, retour, trace, son, entrees, relais, pollen, lueur, eclat)
rangee2 = (fleurs, code_trace, code_entrees, code_relais, code_pollen)
for i, noeud in enumerate(rangee1):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY - 250
for i, noeud in enumerate(rangee2):
    noeud.nodeX = comp.nodeX + 150 * i
    noeud.nodeY = comp.nodeY - 400
sortie.nodeX = comp.nodeX + 150
sortie.nodeY = comp.nodeY

for noeud in (trace, entrees, relais, pollen):
    noeud.cook(force=True)
    print('Shader', noeud.name, ':', noeud.errors() or noeud.warnings() or 'compilé sans erreur')
seuil.cook(force=True)
grains_allumes = float((seuil.numpyArray()[..., 0] > 0.5).mean())
print(f'Grain : seuil {SEUIL_BAS:.3f}-{SEUIL_HAUT:.3f}, {grains_allumes:.1%} des pixels allumés (cible {DENSITE:.0%})')
print('Moyennes :', moyenne('pol_trace'), ',', moyenne('revele'), ',', moyenne('pol_pollen'))
attendu = [(trace, (source, retour)), (entrees, (graine, son)), (relais, (trace, revele, entrees)),
           (pollen, (relais, seuil, fleurs))]
ordre_correct = all([e.name for e in noeud.inputs] == [n.name for n in entrees] for noeud, entrees in attendu)
print('Ordre des entrées des shaders :', 'correct' if ordre_correct else 'INCORRECT')
if not ordre_correct:
    for noeud, _ in attendu:
        print(' ', noeud.name, ':', [e.name for e in noeud.inputs])
print('Force du son :', 'reliée à son_force' if op('/project1/son_force') is not None else 'à 0 (lancer son_setup.py pour les pétales)')
print('Entrées sortie :', [e.name for e in sortie.inputs])
print('Paramètres introuvables :', manquants or 'aucun')
