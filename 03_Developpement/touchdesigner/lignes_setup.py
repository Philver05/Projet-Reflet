# Portage de 04_Documentation/simulations/lignes.html, première version : les lignes de lumière.
# 70 400 grains sont portés par un courant qui va de gauche à droite et qui s'écarte des personnes.
# Chaque grain est dessiné comme un petit carré dans une image qui s'efface lentement : sa trajectoire devient une ligne.
# Les personnes viennent du masque porté par null1 (la Kinect sur le Mac). SIMULATION = True ajoute deux marcheurs fictifs.
#
# exec(open(project.folder + '/lignes_setup.py', encoding='utf-8').read())
SIMULATION = globals().get('SIMULATION', False)
COURANT = globals().get('COURANT', 1.3)
POUSSEE = globals().get('POUSSEE', 4.0)
GAIN_MASQUE = globals().get('GAIN_MASQUE', 3.0)
TENUE = globals().get('TENUE', 0.95)
ECLAT_DE_BASE = globals().get('ECLAT_DE_BASE', 0.03)
TAILLE_GRAIN = globals().get('TAILLE_GRAIN', 0.0024)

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

HASARD = '''
float hasard(vec3 p)
{
    p = fract(p * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}
'''

# 1. Présence : le masque de mouvement, réduit et flouté à l'échelle d'un corps
reduit = obtenir('lg_masque_reduit', resolutionTOP)
reduit.inputConnectors[0].connect(mouvement)
fixer_taille(reduit, 160, 90, 'rgba8fixed')
masque = obtenir('lg_masque', blurTOP)
masque.inputConnectors[0].connect(reduit)
regler(masque, 'size', 6)

# 2. Courant : dérive de gauche à droite, écartée par la présence. Rouge et vert = vitesse, bleu = présence
courant = shader('lg_courant', f'''#define SIMULATION {1 if SIMULATION else 0}
#define COURANT {float(COURANT)}
#define POUSSEE {float(POUSSEE)}
#define GAIN_MASQUE {float(GAIN_MASQUE)}
uniform vec4 uTemps;
out vec4 fragColor;

float presence(vec2 uv)
{{
    float p = texture(sTD2DInputs[0], uv).r * GAIN_MASQUE;
#if SIMULATION
    for (int i = 0; i < 2; i++)
    {{
        float rang = float(i);
        vec2 marcheur = 0.5 + 0.36 * vec2(sin(uTemps.x * 0.13 + rang * 2.4), cos(uTemps.x * 0.17 + rang * 1.3));
        vec2 ecart = (uv - marcheur) * vec2(1.0, {PROPORTION});
        p += exp(-dot(ecart, ecart) * 900.0);
    }}
#endif
    return clamp(p, 0.0, 1.0);
}}

void main()
{{
    vec2 uv = vUV.st;
    vec2 pas = vec2(0.012, 0.012 / {PROPORTION});
    float ici = presence(uv);
    vec2 pente = vec2(presence(uv + vec2(pas.x, 0.0)) - presence(uv - vec2(pas.x, 0.0)),
                      presence(uv + vec2(0.0, pas.y)) - presence(uv - vec2(0.0, pas.y)));
    vec2 vitesse = vec2(COURANT, 0.0) - pente * POUSSEE;
    vitesse *= 1.0 - 0.8 * ici;
    vitesse += 0.12 * vec2(sin(uv.y * 9.0 + uTemps.x * 0.2), cos(uv.x * 7.0 - uTemps.x * 0.15));
    fragColor = TDOutputSwizzle(vec4(vitesse, ici, 1.0));
}}
''', (masque,), (512, 288, 'rgba16float'))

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
    if (etat.a < 0.5 || dehors || tirage < 0.0012)
    {
        fragColor = TDOutputSwizzle(vec4(hasard(vec3(gl_FragCoord.xy, uTemps.x + 1.0)), hasard(vec3(gl_FragCoord.yx, uTemps.x + 5.0)), 0.0, 1.0));
        return;
    }
    vec3 champ = texture(sTD2DInputs[1], etat.xy).xyz;
    vec2 position = etat.xy + champ.xy * vec2(1.0 / 512.0, 1.0 / 288.0);
    float eveil = max(etat.z * 0.94, smoothstep(0.1, 0.6, champ.z));
    fragColor = TDOutputSwizzle(vec4(position, eveil, 1.0));
}
''', (grains_retour, courant), (GRAINS_L, GRAINS_H, 'rgba32float'))
regler(grains_retour, 'top', grains.name)

# 4. Teinte de chaque grain : bleu profond au calme, presque blanc là où le courant est bousculé
teinte = shader('lg_teinte', HASARD + f'''#define ECLAT_DE_BASE {float(ECLAT_DE_BASE)}
out vec4 fragColor;
void main()
{{
    float eveil = texelFetch(sTD2DInputs[0], ivec2(gl_FragCoord.xy), 0).z;
    float tirage = hasard(vec3(gl_FragCoord.xy, 3.0));
    float eclat = pow(tirage, 5.0);
    vec3 couleur = mix(vec3(0.05, 0.3, 1.0), vec3(0.6, 0.95, 1.0), eveil);
    fragColor = TDOutputSwizzle(vec4(couleur * (ECLAT_DE_BASE * (0.3 + eclat * 2.0) + eveil * 0.06 * (0.4 + tirage)), 1.0));
}}
''', (grains,), (GRAINS_L, GRAINS_H, 'rgba16float'))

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

# 7. Finition : halo, courbe de tons, fond, et un disque sombre sous chaque personne
halo = obtenir('lg_halo', blurTOP)
halo.inputConnectors[0].connect(traine)
regler(halo, 'size', 14)
finale = shader('lg_finale', '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec3 couleur = texture(sTD2DInputs[0], uv).rgb + texture(sTD2DInputs[1], uv).rgb * 0.9;
    couleur = 1.0 - exp(-couleur * 1.15);
    couleur += vec3(0.0, 0.003, 0.012);
    vec2 centre = (uv - 0.5) * vec2(1.15, 1.0);
    couleur *= 1.0 - 0.6 * dot(centre, centre);
    float personne = texture(sTD2DInputs[2], uv).b;
    couleur *= 1.0 - 0.9 * smoothstep(0.45, 0.8, personne);
    fragColor = TDOutputSwizzle(vec4(couleur, 1.0));
}
''', (traine, halo, courant), (LARGEUR, HAUTEUR, 'rgba16float'))

noeuds = (reduit, masque, courant, semis, grains_retour, grains, teinte, matiere, geo, camera, rendu, traine_retour, traine, halo, finale)
for i, noeud in enumerate(noeuds):
    noeud.nodeX = fenetre.nodeX - 2400 + 170 * i
    noeud.nodeY = fenetre.nodeY - 900
for i, noeud in enumerate((courant, grains, teinte, traine, finale)):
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
