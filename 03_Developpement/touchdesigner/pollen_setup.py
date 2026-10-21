# Spores bioluminescentes (21 oct) : une spore au plus par cellule d'une grille, deux couches (fines et grosses)
CELLULES = 26
DENSITE = 0.35
DERIVE = 0.15
TEINTE = (0.35, 1.0, 0.85)
INTENSITE = 1.1
LUEUR = 3
DECLIN = 0.96
DISPARITION = 0.5
ECLAT_FLEURS = 1.6
ROSE = (1.0, 0.3, 0.8)
ENVOL = 0.9
# Champ de spores ambiant : toujours présent à bas niveau, plus visible quand la salle est vide, pour inviter sans
# laisser un sol noir. Gardé faible, car des spores trop vives seraient vues par la caméra comme du mouvement.
AMBIANCE_BASE = 0.12
AMBIANCE_VIDE = 0.35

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
           'pol_vers_fleur', 'pol_melange', 'pol_teinte', 'pol_lumiere', 'pol_contenu', 'pol_contenu_flou',
           'pol_scintille', 'pol_seuil')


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
    # Un GLSL TOP créé par script sort en 256×256 par défaut : on lui impose la taille de son entrée 0
    regler(noeud, 'outputresolution', 'useinput')
    brancher(noeud, entrees)
    return noeud, code


def taille_projection():
    """Taille native de l'écran où s'ouvre window1 (le projecteur), lue dans monitors."""
    fenetre_sortie = op('/project1/window1')
    ecran = int(fenetre_sortie.par.display.eval()) if getattr(fenetre_sortie.par, 'display', None) is not None else 0
    moniteur = monitors[ecran] if ecran < len(monitors) else monitors[0]
    # Licence Non-Commercial de TouchDesigner : 1280 pixels au plus par côté, proportions gardées
    echelle = min(1.0, 1280 / max(moniteur.width, moniteur.height))
    return int(moniteur.width * echelle), int(moniteur.height * echelle)


for nom in ANCIENS:
    ancien = op('/project1/' + nom)
    if ancien:
        ancien.destroy()

if graine is None:
    graine = obtenir('pol_sans_graine', constantTOP)
    for canal, valeur in zip(('colorr', 'colorg', 'colorb', 'alpha'), (0, 0, 0, 1)):
        regler(graine, canal, valeur)

# Le temps entre dans le shader comme une image unie en 32 bits : en 8 bits, il serait arrondi à 1/255
temps = obtenir('pol_temps', constantTOP)
regler(temps, 'outputresolution', 'custom')
regler(temps, 'resolutionw', 8)
regler(temps, 'resolutionh', 8)
regler(temps, 'format', 'rgba32float')
regler(temps, 'colorr', expr='absTime.seconds % 3600')
regler(temps, 'alpha', 1)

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

# La force du mode invitation (inv_intensite vaut inv_force : 1 quand la salle est vide) dose le champ ambiant
absence = op('/project1/inv_intensite')
if absence is None:
    absence = obtenir('pol_sans_absence', constantTOP)
    for canal, valeur in zip(('colorr', 'colorg', 'colorb', 'alpha'), (0, 0, 0, 1)):
        regler(absence, canal, valeur)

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
# bleu = pétales soulevés par un clap, seulement là où la végétation est déjà visible, alpha = salle vide (0 à 1)
entrees, code_entrees = shader('pol_entrees', (graine, son, absence), {}, '''out vec4 fragColor;
void main()
{
    float graine = texture(sTD2DInputs[0], vUV.st).r;
    float son = clamp(texture(sTD2DInputs[1], vUV.st).r, 0.0, 1.0);
    float absence = clamp(texture(sTD2DInputs[2], vUV.st).r, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(graine, son, absence, 1.0));
}
''')

relais, code_relais = shader('pol_relais', (trace, revele, entrees), {'DISPARITION': float(DISPARITION)}, '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    float trace = texture(sTD2DInputs[0], uv).r;
    float revele = clamp(texture(sTD2DInputs[1], uv).r, 0.0, 1.0);
    vec3 entrees = texture(sTD2DInputs[2], uv).rgb;
    float passe = smoothstep(0.0, DISPARITION, revele);
    float attente = clamp(trace * (1.0 - passe) + entrees.x, 0.0, 1.0);
    fragColor = TDOutputSwizzle(vec4(attente, passe, entrees.y * passe, entrees.z));
}
''')

def couleur_glsl(rgb):
    return 'vec3({}, {}, {})'.format(*(float(v) for v in rgb))


# Spores à la manière des lucioles : chaque cellule tire au hasard sa présence, sa taille, son orbite et son rythme
# de scintillement. Les spores ont une position fixe dans l'espace, donc le mouvement les révèle au lieu de les traîner.
# Les grosses spores, plus lentes, donnent de la profondeur. Les pétales du clap utilisent la couche des grosses spores.
pollen, code_pollen = shader('pol_pollen', (relais, temps, fleurs),
                             {'TEINTE': couleur_glsl(TEINTE), 'ROSE': couleur_glsl(ROSE), 'INTENSITE': float(INTENSITE),
                              'ECLAT_FLEURS': float(ECLAT_FLEURS), 'ENVOL': float(ENVOL), 'CELLULES': float(CELLULES),
                              'DENSITE': float(DENSITE), 'DERIVE': float(DERIVE),
                              'AMBIANCE_BASE': float(AMBIANCE_BASE), 'AMBIANCE_VIDE': float(AMBIANCE_VIDE)},
                             '''out vec4 fragColor;

vec2 hasard(vec2 p)
{
    return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

vec2 spores(vec2 uv, float ratio, float cellules, float t, float graine)
{
    vec2 p = vec2(uv.x * ratio, uv.y) * cellules + vec2(0.0, t * DERIVE) + graine;
    vec2 cellule = floor(p);
    vec2 local = fract(p);
    vec2 lumiere = vec2(0.0);
    for (int j = -1; j <= 1; j++)
    {
        for (int i = -1; i <= 1; i++)
        {
            vec2 voisine = cellule + vec2(i, j);
            vec2 h = hasard(voisine);
            vec2 h2 = hasard(voisine + 17.3);
            if (h2.x > DENSITE) continue;
            vec2 centre = vec2(i, j) + 0.5 + 0.3 * sin(t * (0.4 + 0.6 * h) + 6.2831 * h.yx);
            float rayon = mix(0.08, 0.22, h2.y);
            float d = length(local - centre);
            float rythme = 0.55 + 0.45 * sin(t * (1.5 + 2.5 * h.x) + 6.2831 * h.y);
            lumiere.x += rythme * exp(-d * d / (rayon * rayon));
            lumiere.y += rythme * (1.0 - smoothstep(0.0, rayon * 0.35, d));
        }
    }
    return lumiere;
}

void main()
{
    vec2 uv = vUV.st;
    vec4 etat = texture(sTD2DInputs[0], uv);
    float t = texture(sTD2DInputs[1], vec2(0.5)).r;
    vec3 fleur = texture(sTD2DInputs[2], uv).rgb;
    ivec2 taille = textureSize(sTD2DInputs[0], 0);
    float ratio = float(taille.x) / float(taille.y);
    vec2 fines = spores(uv, ratio, CELLULES, t, 0.0);
    vec2 grosses = spores(uv, ratio, CELLULES * 0.45, t * 0.7, 41.0);
    float lumiere = 0.7 * fines.x + 1.0 * fines.y + 0.9 * grosses.x + 0.8 * grosses.y;
    vec3 couleur = mix(TEINTE, fleur * ECLAT_FLEURS, etat.y) * INTENSITE;
    vec3 petales = ROSE * etat.z * (grosses.x + grosses.y) * ENVOL;
    float ambiance = (AMBIANCE_BASE + AMBIANCE_VIDE * etat.a) * (1.0 - etat.y);
    vec3 champ = TEINTE * INTENSITE * ambiance * (grosses.x + 0.5 * grosses.y);
    fragColor = TDOutputSwizzle(vec4(couleur * etat.x * lumiere + petales + champ, 1.0));
}
''')

# Les spores sont dessinées à la taille du projecteur : elles restent nettes, quelle que soit la taille de la caméra
largeur, hauteur = taille_projection()
regler(pollen, 'outputresolution', 'custom')
regler(pollen, 'resolutionw', largeur)
regler(pollen, 'resolutionh', hauteur)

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
# Un Composite TOP prend la taille de sa dernière entrée : on fixe celle de pol_eclat et de sortie
for noeud in (eclat, sortie):
    regler(noeud, 'outputresolution', 'custom')
    regler(noeud, 'resolutionw', largeur)
    regler(noeud, 'resolutionh', hauteur)

rangee1 = (temps, retour, trace, son, entrees, relais, pollen, lueur, eclat)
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
temps.cook(force=True)
print(f'Spores : {CELLULES} cellules sur la hauteur, {DENSITE:.0%} occupées, temps lu dans la texture : {float(temps.numpyArray()[0, 0, 0]):.2f} s')
print(f'Champ ambiant : {AMBIANCE_BASE} avec du monde, {AMBIANCE_BASE + AMBIANCE_VIDE} quand la salle est vide (source : {absence.name})')
print('Moyennes :', moyenne('pol_trace'), ',', moyenne('revele'), ',', moyenne('pol_pollen'))
attendu = [(trace, (source, retour)), (entrees, (graine, son, absence)), (relais, (trace, revele, entrees)),
           (pollen, (relais, temps, fleurs))]
ordre_correct = all([e.name for e in noeud.inputs] == [n.name for n in entrees] for noeud, entrees in attendu)
print('Ordre des entrées des shaders :', 'correct' if ordre_correct else 'INCORRECT')
if not ordre_correct:
    for noeud, _ in attendu:
        print(' ', noeud.name, ':', [e.name for e in noeud.inputs])
print('Force du son :', 'reliée à son_force' if op('/project1/son_force') is not None else 'à 0 (lancer son_setup.py pour les pétales)')
print('Entrées sortie :', [e.name for e in sortie.inputs])
print('Paramètres introuvables :', manquants or 'aucun')
