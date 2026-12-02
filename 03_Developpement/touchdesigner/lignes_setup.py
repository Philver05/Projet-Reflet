# Portage de 04_Documentation/simulations/lignes.html, première version : les lignes de lumière.
# 70 400 grains sont portés par une dérive calme dont le sens tourne lentement, et qui contourne les personnes.
# Chaque grain est dessiné comme un petit carré dans une image qui s'efface lentement : sa trajectoire devient une ligne.
# Les personnes viennent du masque porté par null1 (la Kinect sur le Mac). SIMULATION = True ajoute deux marcheurs fictifs.
#
# exec(open(project.folder + '/lignes_setup.py', encoding='utf-8').read())
SIMULATION = globals().get('SIMULATION', False)
# Vitesse du courant, en pixels de lg_courant par image. Plus vite, chaque grain saute plusieurs pixels et les lignes
# deviennent des pointillés
COURANT = globals().get('COURANT', 0.7)
GAIN_MASQUE = globals().get('GAIN_MASQUE', 2.0)
FLOU_MASQUE = globals().get('FLOU_MASQUE', 3)
MEANDRE = globals().get('MEANDRE', 0.02)
TOUR_DU_COURANT = globals().get('TOUR_DU_COURANT', 180.0)
TENUE = globals().get('TENUE', 0.965)
# Vitesse donnée aux grains au cœur d'un jet de la main, en pixels de 512 par image (la dérive en fait moins d'un)
JET = globals().get('JET', 3.5)
# Éclat d'un grain porté par le jet (le fond en a 0,05 au plus)
JET_ECLAT = globals().get('JET_ECLAT', 0.35)
ECLAT_DE_BASE = globals().get('ECLAT_DE_BASE', 0.05)
TAILLE_GRAIN = globals().get('TAILLE_GRAIN', 0.0015)

LARGEUR, HAUTEUR = 1280, 720
GRAINS_L, GRAINS_H = 320, 220
PROPORTION = HAUTEUR / LARGEUR

reseau = op('/project1')
mouvement = op('/project1/null1')
fenetre = op('/project1/window1')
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
    try:
        par.val = valeur
    except Exception:
        manquants.append(f'{noeud.name}.{nom}={valeur}')


def choisir(noeud, nom, candidats):
    """Règle un menu sur le premier nom accepté. Note le menu réel si aucun ne convient."""
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    for candidat in candidats:
        if candidat in par.menuNames:
            par.val = candidat
            return
    manquants.append(f'{noeud.name}.{nom} : menu {list(par.menuNames)}')


def fixer_taille(noeud, largeur, hauteur, format_pixels):
    regler(noeud, 'outputresolution', 'custom')
    regler(noeud, 'resolutionw', largeur)
    regler(noeud, 'resolutionh', hauteur)
    regler(noeud, 'format', format_pixels)


def donner_le_temps(noeud):
    """Passe le temps au shader dans l'uniforme uTemps, ramené sous une heure pour garder la précision."""
    regler(noeud, 'vec0name', 'uTemps')
    par = getattr(noeud.par, 'vec0valuex', None)
    if par is None:
        manquants.append(f'{noeud.name}.vec0valuex')
        return
    par.expr = 'absTime.seconds % 3600'
    par.mode = ParMode.EXPRESSION
    # uTemps.y porte la chaleur (0 = eau, 1 = lave), tenue par vivant_meneur.py dans sc_etat. Sans lui, on reste dans l'eau
    chaleur = noeud.par.vec0valuey
    chaleur.expr = "op('/project1/sc_etat').par.value0.eval() if op('/project1/sc_etat') else 0"
    chaleur.mode = ParMode.EXPRESSION


def shader(nom, texte, entrees, taille):
    # Recréé à chaque lancement : déconnecter une entrée d'un GLSL TOP décale les suivantes
    code = obtenir(nom + '_code', textDAT)
    code.text = texte
    ancien = op('/project1/' + nom)
    if ancien is not None:
        ancien.destroy()
    noeud = reseau.create(glslTOP, nom)
    regler(noeud, 'pixeldat', code.path)
    fixer_taille(noeud, *taille)
    donner_le_temps(noeud)
    for i, entree in enumerate(entrees):
        noeud.inputConnectors[i].connect(entree)
    return noeud


def retour_de(nom, depart, format_pixels):
    """Feedback TOP : rend au shader sa propre image précédente. `depart` sert d'état initial."""
    noeud = obtenir(nom, feedbackTOP)
    noeud.inputConnectors[0].connect(depart)
    regler(noeud, 'format', format_pixels)
    return noeud


if mouvement is None or fenetre is None:
    raise RuntimeError('null1 ou window1 introuvable dans /project1')

# Le fond du courant : une dérive calme, en lignes presque parallèles qui serpentent un peu, dont le sens fait un tour
# complet en TOUR_DU_COURANT secondes. La projection couvre tout le sol : aucun côté n'est privilégié dans la durée.
# (Des remous fermés avaient été essayés : ils donnaient des tourbillons « à la Van Gogh », refusés par Philippe.)
FOND_DU_COURANT = f'''
float fond_du_courant(vec2 uv, float temps)
{{
    float angle = temps * {6.2832 / TOUR_DU_COURANT};
    vec2 sol = vec2(uv.x / {PROPORTION}, uv.y);
    // La pente de cette fonction, tournée d'un quart de tour, donne la vitesse : ici une dérive dans le sens `angle`
    float derive = dot(sol, vec2(-sin(angle), cos(angle)));
    // Les méandres font un nombre entier de tours d'un bord à l'autre de l'image. Sinon la vitesse ne se raccorde pas
    // là où les grains passent d'un bord au bord opposé, et il se forme de grandes bandes claires et sombres
    float meandre = sin(uv.x * 6.2832 + temps * 0.05) * cos(uv.y * 6.2832 - temps * 0.04) + 0.6 * sin(uv.x * 12.5664 - uv.y * 6.2832 + temps * 0.07);
    return derive + {float(MEANDRE)} * meandre;
}}
'''

HASARD = '''
float hasard(vec3 p)
{
    p = fract(p * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}
'''

# 1. Présence : le masque des personnes, réduit et flouté à l'échelle d'un corps.
# Rouge = présence, vert = présence × fond du courant : leur rapport donne le courant au centre de chaque personne
reduit = obtenir('lg_masque_reduit', resolutionTOP)
reduit.inputConnectors[0].connect(mouvement)
fixer_taille(reduit, 160, 90, 'rgba8fixed')
pese = shader('lg_masque_pese', FOND_DU_COURANT + '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    float presence = texture(sTD2DInputs[0], vUV.st).r;
    fragColor = TDOutputSwizzle(vec4(presence, presence * fond_du_courant(vUV.st, uTemps.x), 0.0, 1.0));
}
''', (reduit,), (160, 90, 'rgba16float'))
masque = obtenir('lg_masque', blurTOP)
masque.inputConnectors[0].connect(pese)
regler(masque, 'size', FLOU_MASQUE)

# 1 bis. Les jets : au mur, un courant de lumière jaillit de chaque main tendue (vivant_meneur.py remplit JETS).
# Une ligne de 8 places : x, y du départ (part de l'image), puis direction × force. Vide au sol
jets = obtenir('lg_jets', scriptTOP)
regler(jets, 'outputresolution', 'custom')
regler(jets, 'resolutionw', 8)
regler(jets, 'resolutionh', 1)
regler(jets, 'format', 'rgba32float')
jets.par.callbacks.eval().text = '''import numpy as np
VIDE = np.zeros((1, 8, 4), dtype=np.float32)


def onCook(scriptOp):
    meneur = op('sc_meneur')
    tableau = getattr(meneur.module, 'JETS', None) if meneur is not None else None
    scriptOp.copyNumpyArray(tableau if tableau is not None else VIDE)
    return
'''

# 2. Courant : une dérive calme qui contourne les personnes sans se vider derrière elles.
# La vitesse est tirée d'une fonction de courant (elle en est la pente, tournée d'un quart de tour) : rien ne s'y crée
# ni ne s'y perd, donc les grains qui s'écartent devant une personne se rejoignent derrière elle, sans sillage vide.
# Rouge et vert = vitesse, bleu = présence
courant = shader('lg_courant', FOND_DU_COURANT + f'''#define SIMULATION {1 if SIMULATION else 0}
#define COURANT {float(COURANT)}
#define GAIN_MASQUE {float(GAIN_MASQUE)}
#define HAUTEUR_COURANT 288.0
#define JET {float(JET)}
uniform vec4 uTemps;
out vec4 fragColor;

// x = présence de 0 à 1, y = présence × fond du courant au centre de la personne
vec2 obstacle(vec2 uv)
{{
    vec2 lu = texture(sTD2DInputs[0], uv).rg;
    float presence = clamp(lu.r * GAIN_MASQUE, 0.0, 1.0);
    vec2 o = vec2(presence, lu.g * presence / max(lu.r, 0.0001));
#if SIMULATION
    for (int i = 0; i < 2; i++)
    {{
        float rang = float(i);
        vec2 marcheur = 0.5 + 0.36 * vec2(sin(uTemps.x * 0.13 + rang * 2.4), cos(uTemps.x * 0.17 + rang * 1.3));
        vec2 ecart = (uv - marcheur) * vec2(1.0, {PROPORTION});
        float p = exp(-dot(ecart, ecart) * 900.0);
        o += vec2(p, p * fond_du_courant(marcheur, uTemps.x));
    }}
    o /= max(o.x, 1.0);
#endif
    return o;
}}

// Hors des personnes elle vaut le fond du courant. Dans une personne elle est constante (vitesse nulle)
float fonction_de_courant(vec2 uv)
{{
    vec2 o = obstacle(uv);
    return COURANT * HAUTEUR_COURANT * (fond_du_courant(uv, uTemps.x) * (1.0 - o.x) + o.y);
}}

void main()
{{
    vec2 uv = vUV.st;
    vec2 pas = 2.0 / vec2(512.0, 288.0);
    float vers_le_haut = fonction_de_courant(uv + vec2(0.0, pas.y)) - fonction_de_courant(uv - vec2(0.0, pas.y));
    float vers_la_droite = fonction_de_courant(uv + vec2(pas.x, 0.0)) - fonction_de_courant(uv - vec2(pas.x, 0.0));
    vec2 vitesse = vec2(vers_le_haut, -vers_la_droite) / 4.0;
    // Les jets des mains : un fleuve de lumière qui part de la main, s'élargit et s'épuise en traversant le mur.
    // Alpha = force du jet ici, qui éveille les grains qu'il porte (ils deviennent clairs)
    float porte = 0.0;
    for (int i = 0; i < 8; i++)
    {{
        vec4 jet = texelFetch(sTD2DInputs[1], ivec2(i, 0), 0);
        float force = length(jet.zw);
        if (force < 0.001) continue;
        vec2 sens = jet.zw / force;
        vec2 ecart = (uv - jet.xy) * vec2(1.0, {PROPORTION});
        // Le sol (320 × 180) et l'image (512 × 288) ont les mêmes proportions : le sens se lit tel quel
        float le_long = dot(ecart, sens);
        float en_travers = dot(ecart, vec2(-sens.y, sens.x));
        float largeur = 0.012 + 0.09 * max(le_long, 0.0);
        float poids = smoothstep(-0.02, 0.03, le_long) * exp(-max(le_long, 0.0) * 1.4) * exp(-en_travers * en_travers / (largeur * largeur));
        // Le jet ondule doucement, comme un ruban
        vec2 travers = vec2(-sens.y, sens.x) * sin(le_long * 22.0 - uTemps.x * 3.0) * 0.35;
        vitesse += (sens + travers) * JET * force * poids;
        porte = max(porte, poids * min(force, 1.0));
    }}
    fragColor = TDOutputSwizzle(vec4(vitesse, obstacle(uv).x, porte));
}}
''', (masque, jets), (512, 288, 'rgba16float'))

# 3. Grains : une position par pixel, déplacée par le courant. Alpha à 0 = grain à semer
semis = obtenir('lg_grains_semis', constantTOP)
for canal in ('colorr', 'colorg', 'colorb', 'alpha'):
    regler(semis, canal, 0)
fixer_taille(semis, GRAINS_L, GRAINS_H, 'rgba32float')
grains_retour = retour_de('lg_grains_retour', semis, 'rgba32float')
grains = shader('lg_grains', HASARD + '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    vec4 etat = texelFetch(sTD2DInputs[0], ivec2(gl_FragCoord.xy), 0);
    float tirage = hasard(vec3(gl_FragCoord.xy, uTemps.x));
    bool dehors = etat.x < 0.0 || etat.x > 1.0 || etat.y < 0.0 || etat.y > 1.0;
    if (etat.a < 0.5 || tirage < 0.0012)
    {
        fragColor = TDOutputSwizzle(vec4(hasard(vec3(gl_FragCoord.xy, uTemps.x + 1.0)), hasard(vec3(gl_FragCoord.yx, uTemps.x + 5.0)), 0.0, 1.0));
        return;
    }
    // Un grain qui sort par un bord rentre par le bord opposé : aucun bord ne se vide, quel que soit le sens du courant
    if (dehors) etat.xy = fract(etat.xy);
    vec4 champ = texture(sTD2DInputs[1], etat.xy);
    vec2 position = etat.xy + champ.xy * vec2(1.0 / 512.0, 1.0 / 288.0);
    // Éveillé par une personne toute proche ou porté par le jet d'une main : le grain devient clair, puis s'apaise
    float eveil = max(max(etat.z * 0.8, smoothstep(0.1, 0.6, champ.z)), smoothstep(0.05, 0.5, champ.w));
    fragColor = TDOutputSwizzle(vec4(position, eveil, 1.0));
}
''', (grains_retour, courant), (GRAINS_L, GRAINS_H, 'rgba32float'))
regler(grains_retour, 'top', grains.name)

# 4. Teinte de chaque grain : couleur profonde au calme, presque blanche là où le courant est bousculé.
# La palette glisse de l'eau (bleu) à la lave (rouge orangé) avec la chaleur
teinte = shader('lg_teinte', HASARD + f'''#define ECLAT_DE_BASE {float(ECLAT_DE_BASE)}
#define JET_ECLAT {float(JET_ECLAT)}
uniform vec4 uTemps;
out vec4 fragColor;
void main()
{{
    float dose = smoothstep(0.0, 1.0, uTemps.y);
    vec3 calme = mix(vec3(0.05, 0.3, 1.0), vec3(1.0, 0.16, 0.02), dose);
    vec3 vif = mix(vec3(0.6, 0.95, 1.0), vec3(1.0, 0.8, 0.3), dose);
    vec4 grain = texelFetch(sTD2DInputs[0], ivec2(gl_FragCoord.xy), 0);
    float eveil = grain.z;
    // Un grain pris sous une personne n'avance plus et laisserait un point fixe : il s'éteint tant qu'il y reste
    vec4 champ = texture(sTD2DInputs[1], grain.xy);
    float libre = 1.0 - smoothstep(0.55, 0.85, champ.z);
    float tirage = hasard(vec3(gl_FragCoord.xy, 3.0));
    float eclat = pow(tirage, 5.0);
    vec3 couleur = mix(calme, vif, eveil);
    // Porté par le jet d'une main, le grain brille : le courant devient un fleuve de lumière
    float jet = smoothstep(0.03, 0.6, champ.w);
    fragColor = TDOutputSwizzle(vec4(couleur * libre * (ECLAT_DE_BASE * (0.3 + eclat * 2.0) + eveil * 0.01 * (0.4 + tirage) + jet * JET_ECLAT * (0.3 + tirage)), 1.0));
}}
''', (grains, courant), (GRAINS_L, GRAINS_H, 'rgba16float'))

# 5. Dessin : un petit carré par grain, placé par instanciation depuis l'image des positions
matiere = obtenir('lg_matiere', constantMAT)
regler(matiere, 'blending', True)
choisir(matiere, 'srcblend', ('one',))
choisir(matiere, 'destblend', ('one',))
regler(matiere, 'depthtest', False)
regler(matiere, 'depthwriting', False)

geo = obtenir('lg_geo', geometryCOMP)
for enfant in geo.children:
    enfant.destroy()
carre = geo.create(rectangleSOP, 'carre')
regler(carre, 'sizex', TAILLE_GRAIN)
regler(carre, 'sizey', TAILLE_GRAIN / PROPORTION)
carre.render = True
carre.display = True
# L'image des positions va de 0 à 1 dans les deux sens : l'échelle en y la ramène aux proportions de l'écran
regler(geo, 'sy', PROPORTION)
regler(geo, 'material', matiere.path)
regler(geo, 'instancing', True)
regler(geo, 'instanceop', grains.path)
regler(geo, 'instancetx', 'r')
regler(geo, 'instancety', 'g')
avant_couleur = len(manquants)
regler(geo, 'instancecolorop', teinte.path)
for canal in ('r', 'g', 'b', 'a'):
    regler(geo, 'instance' + canal, canal)
if len(manquants) > avant_couleur:
    # Sans couleur par grain, tous les grains prennent la même teinte bleue
    for canal, valeur in (('colorr', 0.01), ('colorg', 0.05), ('colorb', 0.16)):
        regler(matiere, canal, valeur)

camera = obtenir('lg_camera', cameraCOMP)
choisir(camera, 'projection', ('ortho', 'orthographic'))
regler(camera, 'orthowidth', 1)
regler(camera, 'tx', 0.5)
regler(camera, 'ty', PROPORTION / 2)
regler(camera, 'tz', 5)

rendu = obtenir('lg_rendu', renderTOP)
regler(rendu, 'camera', camera.path)
regler(rendu, 'geometry', geo.path)
regler(rendu, 'lights', '')
fixer_taille(rendu, LARGEUR, HAUTEUR, 'rgba16float')

# 6. Traîne : l'image précédente pâlit, les grains s'y ajoutent
traine_retour = retour_de('lg_traine_retour', rendu, 'rgba16float')
traine = shader('lg_traine', f'''#define TENUE {float(TENUE)}
out vec4 fragColor;
void main()
{{
    vec3 avant = texture(sTD2DInputs[0], vUV.st).rgb;
    vec3 grains = texture(sTD2DInputs[1], vUV.st).rgb;
    fragColor = TDOutputSwizzle(vec4(avant * TENUE + grains, 1.0));
}}
''', (traine_retour, rendu), (LARGEUR, HAUTEUR, 'rgba16float'))
regler(traine_retour, 'top', traine.name)

# 7. Finition : halo, courbe de tons et fond. La personne n'est plus masquée par un disque sombre :
# vivant.glsl pose un repère de lumière à sa place
halo = obtenir('lg_halo', blurTOP)
halo.inputConnectors[0].connect(traine)
regler(halo, 'size', 14)
finale = shader('lg_finale', '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec3 couleur = texture(sTD2DInputs[0], uv).rgb + texture(sTD2DInputs[1], uv).rgb * 0.9;
    couleur = 1.0 - exp(-couleur * 1.15);
    couleur += mix(vec3(0.0, 0.003, 0.012), vec3(0.012, 0.002, 0.0), smoothstep(0.0, 1.0, uTemps.y));
    vec2 centre = (uv - 0.5) * vec2(1.15, 1.0);
    couleur *= 1.0 - 0.6 * dot(centre, centre);
    fragColor = TDOutputSwizzle(vec4(couleur, 1.0));
}
''', (traine, halo, courant), (LARGEUR, HAUTEUR, 'rgba16float'))

noeuds = (reduit, pese, masque, jets, courant, semis, grains_retour, grains, teinte, matiere, geo, camera, rendu, traine_retour, traine, halo, finale)
for i, noeud in enumerate(noeuds):
    noeud.nodeX = fenetre.nodeX - 2400 + 170 * i
    noeud.nodeY = fenetre.nodeY - 900
for i, noeud in enumerate((pese, courant, grains, teinte, traine, finale)):
    code = op('/project1/' + noeud.name + '_code')
    code.nodeX = noeud.nodeX
    code.nodeY = noeud.nodeY - 160

for noeud in (courant, grains, teinte, traine, finale):
    noeud.cook(force=True)
    print(f'Shader {noeud.name} :', noeud.errors() or noeud.warnings() or 'compilé sans erreur', f'({noeud.width}×{noeud.height})')
print(f'Rendu des grains : {rendu.width}×{rendu.height}', rendu.errors() or '')
print('Marcheurs fictifs :', 'oui' if SIMULATION else 'non')
print("Pour voir le résultat sans toucher au projecteur : ouvrir le nœud lg_finale")
print("Pour l'envoyer au projecteur : op('/project1/window1').par.winop = 'lg_finale'")
print("Pour revenir à l'ancien rendu : op('/project1/window1').par.winop = 'sortie'")
print('Paramètres introuvables :', manquants or 'aucun')
