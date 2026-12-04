"""Essai « La fenêtre » : l'écran devient la vitre d'un aquarium profond, vu depuis la tête du visiteur (préfixe fe_).

La Kinect mesure où est la tête dans l'espace. Le shader lance, pour chaque pixel de l'écran, un rayon depuis l'œil
à travers la vitre, et dessine ce qu'il touche dans la boîte : murs quadrillés, fond, bulles. Comme la perspective
suit la tête, le mur plat semble se creuser quand on se déplace (perspective décentrée, « head-coupled perspective »).

exec(open(project.folder + '/fenetre_essai.py', encoding='utf-8').read())
Pour l'envoyer au projecteur : op('/project1/window1').par.winop = '/project1/fe_finale'

Les mesures réelles se règlent sans relancer : op('/project1/fe_reglages') (largeur et hauteur de l'image projetée,
position de la Kinect par rapport au centre de l'image, en mètres).
"""

reseau = op('/project1')
# Portée de la Kinect en mètres, la même que DISTANCE_MAX_MM de kinect_setup.py : la profondeur lue va de 0 à 1 sur
# cette distance. Au hall, 4,5 m coupait la sculpture dès qu'on reculait ou qu'on allait sur un côté (passée à 6 m)
PORTEE = globals().get('DISTANCE_MAX_MM', 6000) / 1000
# Part haute de l'image de la Kinect ignorée (le plafond), de 0 à 1 depuis le bas
PLAFOND = globals().get('PLAFOND', 0.8)
# L'image projetée : 1920 × 1200, donc 16:10
# 1152 × 720 depuis le 4 déc. : en 1280 × 800 le shader prenait 11 à 15 ms avec une personne devant (49 images par
# seconde mesurées), contre 10 ms et 54 images par seconde ici. La différence ne se voit pas au mur
LARGEUR, HAUTEUR = 1152, 720


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


# 1. Les mesures de la salle, en mètres, réglables à la main
reglages = reseau.op('fe_reglages') or reseau.create(constantCHOP, 'fe_reglages')
# Estimées le 1er déc. au hall : écran d'environ 4,6 × 2,9 m, Kinect centrée sous l'écran (Philippe), vers le tiers
# bas de l'image, un mètre devant la toile. La placer à gauche dans les calculs faisait décrocher la perspective quand
# on allait à droite. [UNCLEAR] à mesurer au mètre ruban
VALEURS = (('ecran_l', 4.6), ('ecran_h', 2.9), ('kinect_x', 0.0), ('kinect_y', -0.5), ('kinect_z', 1.0),
           ('profondeur', 3.0), ('oeil_x', 0.0), ('oeil_y', 0.0), ('oeil_z', 3.0), ('vu', 0.0),
           ('corps_x', 0.0), ('corps_y', 0.0), ('corps_z', -1.3), ('corps_vu', 0.0),
           ('chaleur', 0.0), ('foule_en_plus', 0.0), ('mouvement', 0.0))
for rang, (nom, valeur) in enumerate(VALEURS):
    setattr(reglages.par, f'name{rang}', nom)
    if True:
        reglages.par[f'value{rang}'] = valeur

# 1 bis. Une petite image où chaque point vaut la distance du corps qui s'y trouve (0 ailleurs), en 128 × 106.
# Le suivi la lit au lieu des deux grandes images : il passait de 46 ms à moins d'une par image
petit_code = reseau.op('fe_petit_code') or reseau.create(textDAT, 'fe_petit_code')
petit_code.text = f'#define PLAFOND {PLAFOND}\n' + '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    float corps = texture(sTD2DInputs[1], uv).r;
    // kn_masque est retourné en miroir, kn_profondeur non
    float z = texture(sTD2DInputs[0], vec2(1.0 - uv.x, uv.y)).r;
    // Le haut de l'image est le plafond du hall : ses poutres, vues à plus de 4,5 m, passaient pour des personnes
    if (uv.y > PLAFOND) corps = 0.0;
    fragColor = vec4(corps > 0.5 ? z : 0.0, 0.0, 0.0, 1.0);
}
'''
petit = recreer('fe_petit', glslTOP)
petit.par.pixeldat = petit_code.path
petit.par.outputresolution = 'custom'
petit.par.resolutionw, petit.par.resolutionh = 128, 106
petit.par.format = 'r32float'
petit.inputConnectors[0].connect(reseau.op('kn_profondeur'))
petit.inputConnectors[1].connect(reseau.op('kn_masque'))

# 2. Le suivi de la tête : le point le plus haut de la plus grande silhouette, et sa distance
suivi = recreer('fe_suivi', executeDAT)
suivi.text = f'''PORTEE = {PORTEE}
''' + '''import math
import cv2
import numpy as np

# Champ de vision de la Kinect v2 : 70,6 degrés en largeur, 60 en hauteur
TAN_L, TAN_H = math.tan(math.radians(35.3)), math.tan(math.radians(30.0))
OEIL = [0.0, 0.0, 3.0]
DEBOUT = np.zeros((106, 128, 4), dtype=np.float32)
CORPS = [0.0, 0.0, -1.3, 0.0]
CHALEUR = [0.0]
FOULE_POUR_LA_LAVE = 3          # au hall, trois personnes debout suffisent à faire virer l'aquarium à la lave
NOMBRE = [0]
VITESSE = [0.0, 0.0, 0.0]
CIBLE = [0.0, 0.0, 3.0]
PERDU = [999]


def lire(nom):
    return op('fe_reglages')[nom].eval()


def ecrire(nom, valeur):
    # Une valeur qui s'éteint doucement finit si petite que le paramètre part à l'infini : zéro net en dessous
    if abs(valeur) < 1e-6:
        valeur = 0.0
    tableau = op('fe_reglages')
    for rang in range(24):
        if tableau.par[f'name{rang}'].eval() == nom:
            tableau.par[f'value{rang}'] = valeur


def onFrameStart(frame):
    image = op('fe_petit').numpyArray(delayed=True)
    if image is None:
        return
    profondeur = image[..., 0]
    corps = (profondeur > 0.05).astype(np.uint8)
    nombre, etiquettes, mesures, _ = cv2.connectedComponentsWithStats(corps)
    vu = 0.0
    if nombre > 1:
        # Une personne debout est plus haute que large et occupe une bonne part de la hauteur de l'image.
        # Les taches couchées (une poutre, une table, quelqu'un d'assis tout petit) sont écartées
        debout = [i for i in range(1, nombre) if mesures[i, cv2.CC_STAT_AREA] > 90
                  and mesures[i, cv2.CC_STAT_HEIGHT] > 0.9 * mesures[i, cv2.CC_STAT_WIDTH]
                  and mesures[i, cv2.CC_STAT_HEIGHT] > 0.18 * corps.shape[0]]
        plus_grande = max(debout, key=lambda i: mesures[i, cv2.CC_STAT_AREA]) if debout else 0
        DEBOUT[..., 0] = np.isin(etiquettes, debout) if debout else 0.0
        NOMBRE[0] = len(debout)
        op('fe_debout').cook(force=True)
        if plus_grande:
            # Le centre du corps dans l'aquarium, là où naissent les bulles (mêmes proportions que dans le shader)
            l_, c_ = np.nonzero(etiquettes == plus_grande)
            hh, ll = corps.shape
            cu, cv = float(c_.mean()) / ll, float(l_.mean()) / hh
            zc = float(np.median(profondeur[etiquettes == plus_grande])) * PORTEE
            r_ = op('fe_reglages')
            cible = ((cu - 0.5) * r_['ecran_l'].eval() * 0.62, (cv - 0.5) * r_['ecran_h'].eval() * 0.92 - 0.15, -0.9 - 0.9 * min(max((zc - 1.0) / 4.5, 0.0), 1.0))
            for i in range(3):
                CORPS[i] += (cible[i] - CORPS[i]) * 0.2
            CORPS[3] = min(1.0, CORPS[3] + 0.05)
        if plus_grande:
            lignes, colonnes = np.nonzero(etiquettes == plus_grande)
            # Le haut de la tête (l'image de TouchDesigner part du bas), puis on descend d'une demi-tête : les yeux
            haut = lignes.max()
            dans_la_tete = lignes > haut - 5
            ligne, colonne = float(np.median(lignes[dans_la_tete])), float(np.median(colonnes[dans_la_tete]))
            hauteur, largeur = corps.shape
            u, v = colonne / largeur, ligne / hauteur
            mesurees = profondeur[etiquettes == plus_grande]
            mesurees = mesurees[lignes > haut - 12] if False else profondeur[lignes[dans_la_tete], colonnes[dans_la_tete]]
            if mesurees.size:
                z = float(np.median(mesurees)) * PORTEE
                # Position de la tête par rapport à la Kinect, puis par rapport au centre de l'image projetée
                x = (u - 0.5) * 2 * TAN_L * z + lire('kinect_x')
                y = (v - 0.5) * 2 * TAN_H * z + lire('kinect_y')
                cible = (x, y, z + lire('kinect_z'))
                if not all(math.isfinite(v) for v in cible):
                    cible = tuple(CIBLE)
                # Une mesure aberrante (le bras, un reflet, un trou de profondeur) est ignorée
                if PERDU[0] > 30 or abs(cible[2] - CIBLE[2]) < 0.6:
                    CIBLE[:] = cible
                    vu = 1.0
    if not vu:
        CORPS[3] = max(0.0, CORPS[3] - 0.02)
        if nombre <= 1:
            DEBOUT[..., 0] = 0.0
            op('fe_debout').cook(force=True)
    for nom, valeur in zip(('corps_x', 'corps_y', 'corps_z', 'corps_vu'), CORPS):
        ecrire(nom, valeur)
    # La chaleur : seul, l'eau ; à plusieurs, l'aquarium vire à la lave, lentement, et redescend quand on part
    if not vu and nombre <= 1:
        NOMBRE[0] = 0
    foule = NOMBRE[0] + lire('foule_en_plus')
    cible = min(max((foule - 1) / (FOULE_POUR_LA_LAVE - 1), 0.0), 1.0)
    CHALEUR[0] += (cible - CHALEUR[0]) * 0.006
    ecrire('chaleur', CHALEUR[0])
    PERDU[0] = 0 if vu else PERDU[0] + 1
    if PERDU[0] > 180:
        # Personne depuis trois secondes : l'œil revient doucement au milieu de la salle
        for i, repos in enumerate((0.0, 0.0, 3.0)):
            CIBLE[i] += (repos - CIBLE[i]) * 0.01
    # L'œil suit sa cible comme un ressort amorti : il ne saute jamais, même si la mesure tremble ou se perd un instant.
    # Tenir la dernière position pendant une perte courte évite les allers-retours vers le milieu de la salle
    for i in range(3):
        VITESSE[i] += ((CIBLE[i] - OEIL[i]) * 0.012 - VITESSE[i] * 0.2)
        OEIL[i] += VITESSE[i]
    # Garde-fou : une valeur infinie ou absurde (vue au hall le 1er déc. : l'œil était parti à -inf) remet l'œil
    # au milieu de la salle au lieu de fausser la perspective pour de bon
    bornes = ((-6.0, 6.0), (-4.0, 4.0), (0.5, 8.0))
    if not all(math.isfinite(v) for v in OEIL + CIBLE + VITESSE):
        OEIL[:], CIBLE[:], VITESSE[:] = [0.0, 0.0, 3.0], [0.0, 0.0, 3.0], [0.0, 0.0, 0.0]
    for i, (bas, haut) in enumerate(bornes):
        OEIL[i] = min(max(OEIL[i], bas), haut)
        CIBLE[i] = min(max(CIBLE[i], bas), haut)
    ecrire('oeil_x', OEIL[0])
    ecrire('oeil_y', OEIL[1])
    ecrire('oeil_z', max(OEIL[2], 0.5))
    ecrire('vu', vu)
    return
'''
suivi.par.framestart = True
suivi.par.active = True

# 2 bis. Les silhouettes debout seulement (écrites par le suivi), multipliées par le masque net de la Kinect :
# quelqu'un d'assis au bureau n'est plus sculpté dans l'aquarium
debout = recreer('fe_debout', scriptTOP)
debout.par.outputresolution = 'custom'
debout.par.resolutionw, debout.par.resolutionh = 128, 106
debout.par.format = 'rgba32float'
debout.par.callbacks.eval().text = '''def onCook(scriptOp):
    scriptOp.copyNumpyArray(op('fe_suivi').module.DEBOUT)
    return
'''
debout_doux = recreer('fe_debout_doux', blurTOP)
debout_doux.inputConnectors[0].connect(debout)
debout_doux.par.size = 3
masque_debout = recreer('fe_masque_debout', compositeTOP)
masque_debout.par.operand = 'multiply'
masque_debout.par.outputresolution = 'custom'
masque_debout.par.resolutionw, masque_debout.par.resolutionh = 512, 424
masque_debout.inputConnectors[0].connect(reseau.op('kn_masque'))
masque_debout.inputConnectors[1].connect(debout_doux)

# 3. L'aquarium vu depuis l'œil
code = reseau.op('fe_finale_code') or reseau.create(textDAT, 'fe_finale_code')
# Les dessins des animaux viennent de vivant.glsl : on en garde les fonctions, sans son main()
dessins = open(project.folder + '/vivant.glsl', encoding='utf-8').read()
dessins = dessins[:dessins.index('vec4 fleur(')].replace('uniform vec4 uTemps;', '').replace('out vec4 fragColor;', '')
code.text = """uniform vec4 uTemps;
out vec4 fragColor;
""" + dessins + """
uniform vec4 uOeil;
uniform vec4 uBoite;
uniform vec4 uCorps;
// x : ambiance d'où l'on vient, y : ambiance où l'on va (0 aquarium, 1 lagon, 2 abysses, 3 banquise, 4 aurore),
// z : avancement du passage de l'une à l'autre, w : éclair doré quand une bulle dorée est percée
uniform vec4 uAmbiance;
// L'onde de choc (un clap, un cri, une bulle dorée) : x, y son centre en mètres, z son âge de 0 à 1, w sa force
uniform vec4 uChoc;
// Le décor final : x le nombre de repères allumés en haut de la vitre (un par décor traversé, de 0 à 4),
// y vaut 1 pendant le décor final (les repères battent), z monte de 0 à 1 pendant ses dix dernières secondes
uniform vec4 uFinal;

// Bruit lisse en 3D, pour les vagues et les rayons
float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bruit(vec3 x)
{
    vec3 i = floor(x), f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float hasard(float n) { return fract(sin(n * 127.1) * 43758.5453); }

// Caustiques : le réseau de lumière que la surface ondulée dessine sous l'eau (forme classique « tileable water
// caustic » : une boucle d'interférences qui donne des cellules aux bords brillants)
float caustique(vec2 p, float temps)
{
    vec2 a = mod(p * 6.2831, 6.2831) - 250.0;
    vec2 i = a;
    float c = 1.0;
    float intensite = 0.005;
    for (int n = 0; n < 5; n++)
    {
        float tt = temps * (1.0 - (3.5 / float(n + 1)));
        i = a + vec2(cos(tt - i.x) + sin(tt + i.y), sin(tt - i.y) + cos(tt + i.x));
        c += 1.0 / length(vec2(a.x / (sin(i.x + tt) / intensite), a.y / (cos(i.y + tt) / intensite)));
    }
    c /= 5.0;
    c = 1.17 - pow(c, 1.4);
    return pow(abs(c), 8.0);
}

// L'eau absorbe d'abord le rouge, puis le vert : au loin tout devient bleu-vert, puis noir
float DOSE = 0.0;
vec3 absorber(vec3 c, float d) { return c * exp(-d * mix(vec3(0.75, 0.22, 0.13), vec3(0.06, 0.4, 1.1), DOSE)); }
// Une couleur d'eau, ou sa jumelle dans la lave
vec3 chauffe(vec3 eau, vec3 lave) { return mix(eau, lave, DOSE); }

// Le décor final : la vitre donne sur la nuit. Le ciel est à l'infini, il ne dépend que de la direction du regard :
// en se déplaçant, on découvre un autre morceau de ciel, comme par une vraie fenêtre
vec3 ciel(vec3 d, float t)
{
    vec2 a = d.xy / max(-d.z, 0.15);
    // La montée vers la supernova : le ciel est aspiré vers son milieu, les étoiles s'avivent
    float montee = uFinal.z;
    a *= 1.0 + 0.6 * montee * montee;
    vec3 c = vec3(0.004, 0.006, 0.02);
    float n1 = bruit(vec3(a * 1.2 + vec2(t * 0.01, 0.0), 3.0)) * 0.6 + bruit(vec3(a * 3.1, t * 0.02)) * 0.4;
    float n2 = bruit(vec3(a * 0.9 + 5.0, 9.0 + t * 0.015));
    // Une nébuleuse violette et bleue, avec un cœur doré
    // Des filaments plus fins et des bandes sombres la découpent, pour qu'elle ne soit pas un simple voile
    float filament = 0.25 + 1.1 * pow(bruit(vec3(a * 5.5 + n1 * 1.5, 4.0 + t * 0.02)), 1.6);
    c += mix(vec3(0.5, 0.1, 0.9), vec3(0.1, 0.5, 1.2), n2) * pow(smoothstep(0.4, 0.85, n1), 2.0) * filament * 0.9;
    c += vec3(1.5, 0.85, 0.3) * pow(smoothstep(0.4, 0.8, n1 * n2 * 1.6), 2.0) * filament * 0.7;
    // Trois couches d'étoiles, des plus grosses aux plus fines, qui scintillent chacune à son rythme
    for (int i = 0; i < 3; i++)
    {
        float e = 18.0 + 22.0 * float(i);
        vec2 cel = floor(a * e), dans = fract(a * e) - 0.5;
        float n = hasard(cel.x * 37.0 + cel.y * 91.0 + float(i) * 13.0);
        vec2 centre = (vec2(hasard(n * 5.3), hasard(n * 9.1)) - 0.5) * 0.7;
        float etoile = smoothstep(0.09, 0.0, length(dans - centre)) * step(0.72, n);
        float scint = 0.6 + 0.4 * sin(t * (1.0 + 3.0 * hasard(n * 2.0)) + n * 60.0);
        c += mix(vec3(0.8, 0.9, 1.3), vec3(1.4, 1.1, 0.7), hasard(n * 17.0)) * etoile * scint * (2.2 - 0.6 * float(i)) * (1.0 + 2.0 * montee);
    }
    // Un cœur de lumière grandit au milieu, avec des rayons qui tournent et un battement de plus en plus rapide
    float rayon = length(a);
    float coeur = exp(-rayon * rayon * mix(90.0, 2.5, montee * montee));
    float rais = pow(0.5 + 0.5 * cos(atan(a.y, a.x) * 10.0 + t * 0.8), 6.0) * exp(-rayon * mix(9.0, 1.2, montee));
    c += vec3(2.6, 1.9, 0.9) * (coeur * 1.6 + rais * 0.9) * montee * (1.0 + 0.25 * sin(t * (3.0 + 22.0 * montee)));
    return c;
}

void main()
{
    vec2 uv = vUV.st;
    float t = uTemps.x;
    DOSE = smoothstep(0.0, 1.0, uTemps.y);
    // Dans la lave, l'air tremble de chaleur
    uv += DOSE * 0.0012 * vec2(sin(uv.y * 40.0 + t * 3.0), cos(uv.x * 30.0 + t * 2.5));
    // Les ambiances ouvertes par les bulles dorées : le poids de chacune, de 0 à 1. La lave les efface toutes
    float passage = smoothstep(0.0, 1.0, uAmbiance.z);
    float POIDS[6];
    for (int i = 0; i < 6; i++)
        POIDS[i] = (abs(uAmbiance.x - float(i)) < 0.5 ? 1.0 - passage : 0.0) + (abs(uAmbiance.y - float(i)) < 0.5 ? passage : 0.0);
    float lagon = POIDS[1] * (1.0 - DOSE), abysses = POIDS[2] * (1.0 - DOSE), banquise = POIDS[3] * (1.0 - DOSE), aurore = POIDS[4] * (1.0 - DOSE);
    float cosmos = POIDS[5] * (1.0 - DOSE);
    // L'onde de choc : un anneau qui s'élargit depuis son centre et déforme l'image à son passage, et toute l'eau
    // qui tremble pendant le premier instant
    float onde_choc = 0.0;
    if (uChoc.z >= 0.0 && uChoc.z < 1.0)
    {
        vec2 pc = (uv - 0.5) * uBoite.xy - uChoc.xy;
        float ecart_anneau = length(pc) - uChoc.z * 4.5;
        float reste = 1.0 - uChoc.z;
        onde_choc = exp(-ecart_anneau * ecart_anneau * 20.0) * reste * uChoc.w;
        uv += normalize(pc + 0.0001) * onde_choc * 0.016;
        uv += reste * reste * reste * uChoc.w * 0.003 * vec2(sin(t * 71.0 + uv.y * 30.0), cos(t * 63.0 + uv.x * 30.0));
    }
    // La couleur de l'eau éclairée, selon l'ambiance
    vec3 eau_claire = vec3(0.55, 0.95, 1.0);
    eau_claire = mix(eau_claire, vec3(0.3, 1.25, 1.0), lagon);
    eau_claire = mix(eau_claire, vec3(0.02, 0.06, 0.2), abysses);
    eau_claire = mix(eau_claire, vec3(0.8, 0.95, 1.2), banquise);
    eau_claire = mix(eau_claire, vec3(0.12, 0.7, 0.4), aurore);
    eau_claire = mix(eau_claire, vec3(0.05, 0.03, 0.12), cosmos);
    vec2 ecran = uBoite.xy;
    float P = uBoite.z;
    vec3 oeil = uOeil.xyz;
    vec3 vitre = vec3((uv - 0.5) * ecran, 0.0);
    vec3 dir = normalize(vitre - oeil);
    vec3 bornes = vec3(ecran * 0.5, P);
    float tx = (sign(dir.x) * bornes.x - vitre.x) / dir.x;
    // La surface de l'eau est un peu sous le haut de l'image : au-dessus, un filet d'air, comme dans un vrai aquarium
    float haut = ecran.y * 0.5;
    float S = haut - 0.22;
    if (vitre.y > S + 0.004 * sin(vitre.x * 9.0 + t * 2.0))
    {
        // Au-dessus de l'eau : l'air sombre, la surface vue par la tranche qui brille contre le verre
        float au_dessus = vitre.y - S;
        vec3 air = chauffe(vec3(0.008, 0.02, 0.025), vec3(0.03, 0.008, 0.0)) + chauffe(vec3(0.06, 0.15, 0.16), vec3(0.5, 0.12, 0.02)) * exp(-au_dessus * 14.0);
        air += chauffe(vec3(0.7, 1.0, 1.0), vec3(1.4, 0.7, 0.2)) * smoothstep(0.018, 0.0, au_dessus) * 0.9;
        // Les quatre repères : un petit cercle par décor à traverser, qui s'allume en or une fois le décor ouvert
        for (int i = 0; i < 4; i++)
        {
            float dr = length(vitre.xy - vec2((float(i) - 1.5) * 0.2, S + 0.115));
            float allume = clamp(uFinal.x - float(i), 0.0, 1.0);
            float bat = 1.0 + uFinal.y * 0.5 * sin(t * 4.0 + float(i) * 1.5);
            air += vec3(0.25, 0.4, 0.45) * smoothstep(0.006, 0.0, abs(dr - 0.022)) * 0.5 * (1.0 - allume);
            air += vec3(2.2, 1.4, 0.35) * (smoothstep(0.024, 0.012, dr) + 0.5 * exp(-dr * dr * 900.0)) * allume * bat;
        }
        fragColor = TDOutputSwizzle(vec4(1.0 - exp(-air * 1.5), 1.0));
        return;
    }
    float ty = dir.y > 0.0 ? (S - vitre.y) / dir.y : (-haut - vitre.y) / dir.y;
    float tz = (-P - vitre.z) / dir.z;
    float tf = min(min(tx, ty), tz);
    vec3 q = vitre + dir * tf;

    // La paroi touchée : sable et roche sombres, éclairés par les caustiques qui tombent de la surface
    vec3 paroi;
    if (tf == ty && dir.y > 0.0)
    {
        // La surface de l'eau vue de dessous : un miroir mouvant, très clair là où il laisse passer le ciel
        vec2 vague = q.xz * 2.0 + vec2(t * 0.25, -t * 0.18);
        float ride = bruit(vec3(vague, t * 0.4)) * 0.6 + bruit(vec3(vague * 2.7, t * 0.7)) * 0.4;
        float fenetre_ciel = smoothstep(0.35, 0.8, ride);
        vec3 eau = mix(vec3(0.03, 0.28, 0.36), vec3(0.85, 1.0, 1.0), fenetre_ciel) * 1.3 + caustique(q.xz * 0.45, t * 0.5) * vec3(0.4, 0.7, 0.7);
        // La lave vue de dessous : une croûte sombre, fendue de coulées incandescentes qui bougent lentement
        float coulee = smoothstep(0.45, 0.75, bruit(vec3(q.xz * 1.5 + vec2(t * 0.05, 0.0), t * 0.1)));
        vec3 lave = mix(vec3(0.15, 0.02, 0.0), vec3(2.2, 0.8, 0.15), coulee) + vec3(1.2, 0.35, 0.05) * caustique(q.xz * 0.3, t * 0.2);
        // Lagon : une surface turquoise très claire. Abysses : presque plus de jour
        eau = mix(eau, eau * vec3(0.6, 1.3, 1.1) * 1.3, lagon);
        eau *= mix(1.0, 0.08, abysses);
        // Banquise : une plaque de glace pâle, parcourue de fissures claires qui ne bougent pas
        float fissure = pow(caustique(q.xz * 0.22, 3.0), 0.7);
        vec3 glace = vec3(0.5, 0.72, 0.9) * (0.55 + 0.45 * bruit(vec3(q.xz * 2.5, 2.0))) + vec3(1.0) * fissure * 0.9;
        eau = mix(eau, glace, banquise);
        // Aurore : la nuit au-dessus de l'eau, et de grands voiles verts et violets qui ondulent
        float voile = pow(bruit(vec3(q.x * 1.3 + t * 0.07, q.z * 0.3, t * 0.12)), 2.0) + 0.5 * pow(bruit(vec3(q.x * 2.9 - t * 0.05, q.z * 0.5, t * 0.2 + 7.0)), 3.0);
        vec3 teinte_voile = mix(vec3(0.1, 1.5, 0.55), vec3(0.9, 0.25, 1.4), bruit(vec3(q.x * 0.7, t * 0.08, q.z * 0.6)));
        eau = mix(eau, vec3(0.005, 0.02, 0.05) + teinte_voile * voile * 2.6, aurore);
        paroi = mix(eau, lave, DOSE);
    }
    else
    {
        vec2 s = (tf == tz) ? q.xy : (tf == tx ? vec2(q.z, q.y) : q.xz);
        float grain = bruit(vec3(s * 9.0, 1.0)) * 0.6 + bruit(vec3(s * 31.0, 4.0)) * 0.4;
        vec3 roche = mix(vec3(0.10, 0.12, 0.11), vec3(0.32, 0.30, 0.24), grain);
        if (tf == ty) roche = mix(vec3(0.38, 0.34, 0.25), vec3(0.62, 0.56, 0.42), grain);   // le sable du fond
        // Les caustiques tombent d'en haut : fortes au sol, plus faibles et étirées sur les parois
        float de_haut = clamp((q.y + haut) / (S + haut), 0.0, 1.0);
        float lumiere = (tf == ty) ? 1.0 : 0.25 + 0.75 * de_haut;
        vec3 eau = roche * (0.35 + 2.2 * caustique(s * 0.45, t * 0.5) * lumiere) + vec3(0.2, 0.5, 0.55) * caustique(s * 0.45, t * 0.5) * lumiere * 0.6;
        // Lagon : du sable clair et chaud. Abysses : la roche disparaît dans le noir. Banquise : parois givrées.
        // Aurore : la nuit, avec la lueur verte du ciel qui danse sur le sable
        eau *= mix(vec3(1.0), vec3(1.35, 1.3, 1.0), lagon);
        eau *= mix(1.0, 0.06, abysses);
        eau = mix(eau, eau * vec3(0.85, 1.05, 1.35) + vec3(0.1, 0.14, 0.19) * grain, banquise);
        eau = mix(eau, roche * 0.08 + vec3(0.1, 0.9, 0.45) * caustique(s * 0.45, t * 0.3) * lumiere * 0.7, aurore);
        // Dans la lave : du basalte noir, fendu de veines rougeoyantes qui pulsent
        // Des fissures fines et nettes (réseau serré), pas de larges flammes : on lit de la roche fendue
        float veine = pow(caustique(s * 1.1, t * 0.1), 1.6);
        float braise = smoothstep(0.55, 0.9, bruit(vec3(s * 3.0, t * 0.2))) * 0.15;
        vec3 lave = vec3(0.05, 0.035, 0.03) * (0.5 + grain) + vec3(2.2, 0.6, 0.08) * (veine + braise) * (0.75 + 0.25 * sin(t * 1.3 + s.x * 2.0));
        paroi = mix(eau, lave, DOSE);
    }
    // Ce qu'on voit de la paroi, après la traversée de l'eau
    float traversee = tf;
    vec3 couleur = absorber(paroi, traversee * 0.9 + (S - q.y) * 0.25);
    // Le décor final : les parois disparaissent, la vitre donne sur la nuit
    if (cosmos > 0.001) couleur = mix(couleur, ciel(dir, t), cosmos);
    // Le ménisque : juste sous la surface, l'eau colle au verre et dessine un trait clair
    couleur += chauffe(vec3(0.5, 0.9, 1.0), vec3(1.4, 0.6, 0.15)) * smoothstep(0.03, 0.0, S - vitre.y) * 0.5;

    // L'eau elle-même : la lumière diffusée, plus forte vers la surface, et des rayons qui descendent en biais
    vec3 diffuse = vec3(0.0);
    const int PAS = 28;
    float longueur = min(tf, 6.0) / float(PAS);
    for (int i = 0; i < PAS; i++)
    {
        vec3 p = vitre + dir * (float(i) + 0.5 + 0.5 * hasard(uv.x * 91.0 + uv.y * 7.0)) * longueur;
        float profondeur_ici = S - p.y;
        // Les rayons : une coupe de la lumière de surface, projetée en biais vers le bas
        vec2 source = p.xz + vec2(0.35, 0.15) * profondeur_ici;
        float rayon = pow(smoothstep(0.35, 1.0, bruit(vec3(source.x * 2.2, 0.0, source.y * 0.6) + vec3(0.0, t * 0.12, 0.0))), 2.0);
        float eclat = (0.04 + 0.75 * rayon) * exp(-profondeur_ici * 0.45);
        diffuse += absorber(chauffe(eau_claire, vec3(1.3, 0.45, 0.08)), float(i) * longueur) * eclat * longueur;
    }
    couleur += diffuse * (1.0 - 0.9 * cosmos);

    // La neige marine : des milliers de particules en suspension, à toutes les profondeurs
    for (int i = 0; i < 3; i++)
    {
        float plan = 0.4 + float(i) * 0.8 + 0.3 * hasard(float(i));
        float tp = (-plan - vitre.z) / dir.z;
        if (tp > tf) continue;
        vec3 p = vitre + dir * tp;
        vec2 cellule = floor(p.xy * 14.0);
        vec2 dans = fract(p.xy * 14.0) - 0.5;
        float n = hasard(cellule.x * 31.0 + cellule.y * 17.0 + float(i) * 5.0);
        vec2 centre = vec2(hasard(n * 3.1), hasard(n * 7.7)) - 0.5 + 0.2 * vec2(sin(t * 0.3 + n * 9.0), cos(t * 0.2 + n * 5.0));
        // Abysses et banquise : bien plus de particules (le plancton qui luit, la neige qui tombe sous la glace)
        float point = smoothstep(0.06, 0.0, length(dans - centre * 0.6)) * step(0.82 - 0.4 * abysses - 0.25 * banquise - 0.3 * cosmos, n);
        // Dans les abysses, chaque particule est un être qui luit, turquoise ou violet, et qui pulse
        vec3 plancton = mix(vec3(0.1, 1.6, 1.4), vec3(0.9, 0.4, 1.8), step(0.5, hasard(n * 13.0))) * (0.35 + 0.65 * pow(0.5 + 0.5 * sin(t * 1.5 + n * 50.0), 2.0)) * 4.0;
        vec3 flocon = mix(mix(vec3(0.7, 0.9, 1.0), plancton, abysses), vec3(1.6, 1.8, 2.0), banquise);
        // Dans le décor final : une poussière d'étoiles dorée, proche, qui glisse devant le ciel quand on bouge
        flocon = mix(flocon, vec3(2.6, 2.0, 1.0) * (0.4 + 0.6 * pow(0.5 + 0.5 * sin(t * 2.0 + n * 50.0), 2.0)) * 3.0, cosmos);
        // Dans la lave, la neige marine devient une pluie de braises qui scintillent
        couleur += absorber(chauffe(flocon, vec3(2.5, 1.0, 0.25) * (0.6 + 0.4 * sin(t * 6.0 + n * 40.0))), tp * mix(1.0, 0.25, min(1.0, abysses + cosmos))) * point * 0.5;
    }

    // Les bulles : des chapelets qui montent du sol en ondulant, avec un reflet et un bord brillant
    for (int i = 0; i < 48; i++)
    {
        float n = float(i);
        float colonne = floor(hasard(n * 1.7) * 6.0);
        vec3 depart = vec3((hasard(colonne + 2.0) - 0.5) * ecran.x * 0.85, -haut, -0.3 - hasard(colonne + 9.0) * (P - 0.6));
        float montee = mod(hasard(n) * ecran.y + t * (0.25 + 0.15 * hasard(n + 3.0)), ecran.y);
        vec3 centre = depart + vec3(sin(t * 2.0 + n) * 0.03 + sin(montee * 3.0 + n) * 0.05, montee, 0.0);
        float r = 0.02 + 0.045 * hasard(n + 5.0) * (0.6 + 0.4 * montee / ecran.y);
        vec3 oc = vitre - centre;
        float b = dot(oc, dir);
        float h = b * b - (dot(oc, oc) - r * r);
        if (h < 0.0) continue;
        float ts = -b - sqrt(h);
        if (ts < 0.0 || ts > tf) continue;
        vec3 normale = normalize(vitre + dir * ts - centre);
        float bord = pow(1.0 - abs(dot(normale, -dir)), 3.0);
        float reflet = pow(max(dot(reflect(dir, normale), normalize(vec3(-0.3, 1.0, 0.4))), 0.0), 40.0);
        couleur += absorber(chauffe(vec3(0.75, 1.0, 1.0), vec3(1.6, 0.7, 0.2)), ts * 0.6) * (1.3 * bord + 2.5 * reflet + 0.05) * (1.0 - 0.85 * cosmos);
    }

    // Ton reflet en sculpture de lignes : le corps est découpé en tranches de profondeur ; chaque tranche ne garde que
    // la partie du corps qui s'y trouve, dessinée en fines lignes blanches qui ondulent comme des cheveux dans l'eau.
    // Vues depuis l'œil, les tranches glissent les unes devant les autres : la sculpture a un vrai volume
    const int TRANCHES = 28;
    float devant = 0.9, epaisseur = 0.9;
    vec3 sculpture = vec3(0.0);
    for (int k = 0; k < TRANCHES; k++)
    {
        float zk = -devant - epaisseur * (float(k) + 0.5) / float(TRANCHES);
        float tp = (zk - vitre.z) / dir.z;
        if (tp < 0.0 || tp > tf) continue;
        vec3 p = vitre + dir * tp;
        // La silhouette occupe le milieu de l'aquarium, à la taille d'un buste qu'on regarde dans une vitrine
        vec2 uvc = vec2(p.x / (ecran.x * 0.62) + 0.5, (p.y + 0.15) / (ecran.y * 0.92) + 0.5);
        if (uvc.x < 0.0 || uvc.x > 1.0 || uvc.y < 0.0 || uvc.y > 1.0) continue;
        vec4 c = texture(sTD2DInputs[1], uvc);
        if (c.g < 0.03) continue;
        // La profondeur du corps, ramenée dans l'épaisseur de la sculpture (de 1 à 3,5 m devant la Kinect)
        float zc = -devant - epaisseur * clamp((c.r - 1.0) / 4.5, 0.0, 1.0);
        float dans = 1.0 - smoothstep(0.0, epaisseur / float(TRANCHES) * 1.2, abs(zc - zk));
        if (dans <= 0.0) continue;
        // Les lignes épousent le relief : elles se décalent avec la profondeur du corps, comme des fils tendus sur lui,
        // et ondulent avec le courant
        float relief = (zc + devant) / epaisseur;
        float onde = sin(p.x * 7.0 + t * 0.9 + p.y * 3.0) * 0.012 + sin(p.x * 23.0 - t * 1.7) * 0.004;
        float ligne = smoothstep(0.35, 0.0, abs(fract((p.y + onde - relief * 0.12) * 60.0) - 0.5) * 2.0 - 0.5);
        // Le bord du corps brille, le devant est plus clair que ce qui recule
        float bord = clamp(fwidth(c.g) * 6.0, 0.0, 1.0);
        float face = mix(1.15, 0.5, relief);
        // Dans la lave, la sculpture devient incandescente : des fils de métal en fusion, blancs au bord
        vec3 fil = chauffe(vec3(0.85, 1.0, 1.0), vec3(1.6, 0.6, 0.12) * (0.8 + 0.2 * sin(t * 2.0 + p.y * 9.0)));
        // Dans les abysses, le corps est la seule grande lumière : une sculpture qui luit, turquoise
        fil = mix(fil, vec3(0.3, 2.4, 2.6), abysses);
        fil = mix(fil, vec3(0.5, 1.5, 0.9), aurore * 0.6);
        // Dans le décor final, le corps devient une constellation : des fils d'or semés de points qui scintillent
        fil = mix(fil, vec3(2.6, 1.8, 0.6) * (0.85 + 1.2 * pow(bruit(vec3(p.xy * 16.0, t * 1.5)), 3.0)), cosmos);
        vec3 lumiere_corps = fil * ligne * 0.55 * face + chauffe(vec3(0.85, 1.0, 1.0), vec3(1.8, 1.3, 0.7)) * bord * 0.9 + chauffe(vec3(0.12, 0.35, 0.42), vec3(0.6, 0.15, 0.02)) * 0.06;
        sculpture += absorber(lumiere_corps, tp * 0.5) * dans * c.g;
    }
    couleur += sculpture;
    // Des bulles s'échappent de la sculpture : le corps respire sous l'eau
    if (uCorps.w > 0.05)
    {
        for (int i = 0; i < 18; i++)
        {
            float n = float(i) + 100.0;
            float vie = fract(hasard(n) + t * (0.12 + 0.08 * hasard(n + 1.0)));
            vec3 depart = uCorps.xyz + vec3((hasard(n + 2.0) - 0.5) * 0.5, (hasard(n + 3.0) - 0.3) * 0.6, (hasard(n + 4.0) - 0.5) * 0.3);
            vec3 centre = depart + vec3(sin(t * 2.3 + n) * 0.03, vie * (S - depart.y), 0.0);
            float r = 0.012 + 0.028 * hasard(n + 5.0) * (0.5 + vie);
            vec3 oc = vitre - centre;
            float b = dot(oc, dir);
            float h = b * b - (dot(oc, oc) - r * r);
            if (h < 0.0) continue;
            float ts = -b - sqrt(h);
            if (ts < 0.0 || ts > tf) continue;
            vec3 normale = normalize(vitre + dir * ts - centre);
            float bordb = pow(1.0 - abs(dot(normale, -dir)), 3.0);
            float refletb = pow(max(dot(reflect(dir, normale), normalize(vec3(-0.3, 1.0, 0.4))), 0.0), 40.0);
            couleur += absorber(chauffe(vec3(0.75, 1.0, 1.0), vec3(1.8, 0.8, 0.2)), ts * 0.6) * (1.3 * bordb + 2.5 * refletb + 0.05) * uCorps.w * smoothstep(0.0, 0.1, vie);
        }
    }
    // Les bulles à percer : grosses, irisées, juste derrière la vitre. En éclatant : un anneau et des gouttelettes
    for (int i = 0; i < 16; i++)
    {
        vec4 b = texelFetch(sTD2DInputs[2], ivec2(i, 0), 0);
        vec4 e = texelFetch(sTD2DInputs[2], ivec2(i, 1), 0);
        if (e.y < 0.5 || b.w <= 0.0) continue;
        float tp = (b.z - vitre.z) / dir.z;
        if (tp < 0.0 || tp > tf) continue;
        vec2 ecart = (vitre + dir * tp).xy - b.xy;
        float d = length(ecart);
        // La bulle dorée : rare, plus grosse, entourée d'un halo qui bat. La percer change le décor
        bool doree = e.z > 0.5;
        if (e.x <= 0.0)
        {
            if (doree)
                couleur += vec3(1.5, 0.95, 0.22) * exp(-d * d / (b.w * b.w) * 0.9) * (0.22 + 0.1 * sin(t * 4.0));
            if (d > b.w) continue;
            // Une sphère vue de face : le bord brille, l'intérieur est presque transparent, avec des reflets irisés
            float bord = pow(d / b.w, 6.0);
            float angle = atan(ecart.y, ecart.x);
            vec3 irise = 0.5 + 0.5 * cos(vec3(0.0, 2.1, 4.2) + angle * 2.0 + t * 0.7 + d * 30.0);
            vec3 eau_bulle = chauffe(vec3(0.75, 1.0, 1.0), vec3(1.6, 0.8, 0.25));
            if (doree) { eau_bulle = vec3(2.4, 1.6, 0.4); irise = vec3(1.6, 1.1, 0.3) * (0.6 + 0.4 * irise.r); }
            float reflet = smoothstep(0.35 * b.w, 0.0, length(ecart - vec2(-0.35, 0.4) * b.w));
            vec3 dessin = eau_bulle * (0.06 + 1.1 * bord) + irise * bord * 0.35 + vec3(1.0) * reflet * 0.9;
            // Chaque décor a ses bulles à percer. La bulle dorée, elle, reste la même partout : on la reconnaît
            if (!doree && lagon + abysses + banquise + aurore + cosmos > 0.001)
            {
                float rn = d / b.w, moi = float(i);
                vec2 e1 = ecart / b.w;
                float bombe = sqrt(max(0.0, 1.0 - rn * rn));
                // Lagon : une perle nacrée, pleine, aux reflets changeants
                vec3 perle = mix(vec3(0.95, 1.0, 0.95), vec3(0.25, 1.0, 0.85), rn) * (0.2 + 0.55 * bombe)
                           + (0.5 + 0.5 * cos(vec3(0.0, 2.1, 4.2) + rn * 5.0 + angle + t * 0.5)) * 0.14 + vec3(1.0) * reflet * 0.9;
                // Abysses : une méduse de lumière, un cœur qui bat, turquoise ou violet, et des filaments qui rayonnent
                vec3 teinte_abysse = mix(vec3(0.1, 1.6, 1.4), vec3(0.9, 0.4, 1.8), step(0.5, hasard(moi * 3.3)));
                float pouls = 0.6 + 0.4 * sin(t * 2.5 + moi * 1.7);
                vec3 meduse = teinte_abysse * (exp(-rn * rn * 5.0) * 1.5 * pouls + 0.5 * pow(rn, 8.0)
                            + pow(0.5 + 0.5 * cos(angle * 7.0 + t + moi), 6.0) * rn * (1.0 - rn) * 1.6);
                // Banquise : un flocon, six branches fines et un petit hexagone, qui tourne lentement
                float a6 = (fract((angle + t * 0.2 + moi) / 1.0472 + 0.5) - 0.5) * 1.0472;
                float branche = smoothstep(0.045, 0.0, rn * abs(sin(a6))) * step(rn, 0.95);
                float hexagone = smoothstep(0.04, 0.0, abs(rn * cos(a6) - 0.45));
                float barbe = smoothstep(0.04, 0.0, abs(rn * abs(sin(a6)) - (0.75 - rn * cos(a6)) * 0.6)) * step(0.55, rn * cos(a6)) * step(rn, 0.95);
                vec3 flocon_b = vec3(0.85, 0.95, 1.25) * (branche * 1.3 + hexagone * 0.7 + barbe * 0.9 + 0.35 * pow(rn, 10.0) + 0.04);
                // Aurore : une bulle sombre où danse un voile vert et violet
                vec3 voile_b = mix(vec3(0.1, 1.5, 0.55), vec3(0.9, 0.25, 1.4), 0.5 + 0.5 * sin(e1.x * 3.0 + t * 0.8 + moi))
                             * (0.7 * bombe * pow(0.5 + 0.5 * sin(e1.x * 7.0 + sin(e1.y * 4.0 + t * 1.3) * 1.5 + moi), 2.0) + 0.8 * bord);
                // Nuit étoilée : une petite planète, à bandes, éclairée d'un côté
                vec3 teinte_planete = 0.62 + 0.3 * cos(vec3(0.0, 1.4, 2.6) + moi * 1.9);
                float jour = clamp(dot(vec3(e1, bombe), normalize(vec3(-0.55, 0.5, 0.65))), 0.0, 1.0);
                vec3 planete = teinte_planete * (0.8 + 0.2 * sin(e1.y * 9.0 + moi + 0.25 * sin(e1.x * 3.0))) * (0.05 + 1.3 * jour)
                             + vec3(0.5, 0.7, 1.2) * pow(rn, 7.0) * 0.5;
                dessin = mix(dessin, perle, lagon);
                dessin = mix(dessin, meduse, abysses);
                dessin = mix(dessin, flocon_b, banquise);
                dessin = mix(dessin, voile_b, aurore);
                dessin = mix(dessin, planete, cosmos);
            }
            couleur += absorber(dessin, tp * 0.5 * (1.0 - 0.8 * max(abysses, cosmos)));
        }
        else
        {
            // L'éclatement : un anneau qui s'élargit et pâlit, et huit gouttelettes projetées
            float age = e.x;
            // Dans une série, chaque éclat est plus grand et plus vif que le précédent (e.w : de 0,2 à 1)
            float elan = e.w;
            float anneau = smoothstep(0.012 + 0.012 * elan, 0.0, abs(d - b.w * (1.0 + (2.2 + 2.5 * elan) * age))) * (1.0 - age) * (1.0 + 1.5 * elan);
            float gouttes = 0.0;
            for (int g = 0; g < 8; g++)
            {
                float a = float(g) * 0.785 + 0.3;
                vec2 pos = vec2(cos(a), sin(a)) * b.w * (1.0 + (3.0 + 4.0 * elan) * age) + vec2(0.0, -0.1 * age * age);
                gouttes += smoothstep(0.012 + 0.01 * elan, 0.0, length(ecart - pos)) * (1.0 - age) * (1.0 + 1.5 * elan);
            }
            vec3 teinte_eclat = doree ? vec3(2.6, 1.7, 0.45) : chauffe(vec3(0.8, 1.0, 1.0), vec3(1.8, 0.9, 0.3));
            // L'éclat prend la couleur du décor : turquoise dans les abysses, vert dans l'aurore, or dans la nuit
            if (!doree)
                teinte_eclat = mix(mix(mix(teinte_eclat, vec3(0.3, 2.2, 2.0), abysses), vec3(0.4, 2.0, 0.9), aurore), vec3(2.4, 1.7, 0.6), cosmos);
            couleur += absorber(teinte_eclat * (anneau * 1.2 + gouttes * 1.5), tp * 0.5);
        }
    }

    // L'anneau de l'onde de choc brille en passant, et l'éclair doré d'une bulle dorée percée remplit l'eau un instant
    couleur += chauffe(eau_claire + vec3(0.25), vec3(1.6, 0.7, 0.2)) * onde_choc * 0.55;
    couleur += vec3(1.3, 0.9, 0.28) * uAmbiance.w * 0.45;
    // Finition : courbe de tons douce, léger vignetage
    couleur = 1.0 - exp(-couleur * 1.5);
    vec2 v = uv - 0.5;
    couleur *= 1.0 - 0.35 * dot(v, v) * 2.0;
    fragColor = TDOutputSwizzle(vec4(couleur, 1.0));
}
"""
# 3 bis. Ton reflet : le corps capté par la Kinect, gardé en mémoire. Rouge = distance du corps en mètres,
# vert = présence, qui s'efface en quelques secondes quand la personne s'en va : la sculpture se dissout dans l'eau
corps_code = reseau.op('fe_corps_code') or reseau.create(textDAT, 'fe_corps_code')
corps_code.text = f'#define PORTEE {PORTEE}\n#define PLAFOND {PLAFOND}\n' + '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    vec4 avant = texture(sTD2DInputs[2], uv);
    float masque = uv.y > PLAFOND ? 0.0 : texture(sTD2DInputs[1], uv).r;
    float z = texture(sTD2DInputs[0], vec2(1.0 - uv.x, uv.y)).r * PORTEE;
    if (masque > 0.5 && z > 0.3)
        fragColor = vec4(mix(avant.g > 0.05 ? avant.r : z, z, 0.6), min(avant.g + 0.15, 1.0), 0.0, 1.0);
    else
        fragColor = vec4(avant.r, avant.g * 0.97, 0.0, 1.0);
}
'''
corps = recreer('fe_corps', glslTOP)
corps.par.pixeldat = corps_code.path
corps.par.outputresolution = 'custom'
corps.par.resolutionw, corps.par.resolutionh = 256, 212
corps.par.format = 'rgba32float'
corps_retour = recreer('fe_corps_retour', feedbackTOP)
corps_retour.inputConnectors[0].connect(corps)
corps.inputConnectors[0].connect(reseau.op('kn_profondeur'))
corps.inputConnectors[1].connect(masque_debout)
corps.inputConnectors[2].connect(corps_retour)
corps_retour.par.top = corps.name

# 3 ter. Les bulles à percer : une dizaine de grosses bulles montent lentement juste derrière la vitre. Quand la
# sculpture du visiteur (sa main, son bras, son corps) en touche une, elle éclate : un anneau, des gouttelettes, un son.
bulles_meneur = recreer('fe_bulles_meneur', executeDAT)
bulles_meneur.text = """import math
import random
import numpy as np

NOMBRE = 10
DONNEES = np.zeros((2, 16, 4), dtype=np.float32)
BULLES = []
# Les bulles crevées depuis le dernier passage de fe_sons, qui joue leur son
CREVEES = []
# De même pour les bulles dorées percées et les ondes de choc
DOREES = []
CHOCS = []
# Les ambiances que les bulles dorées ouvrent l'une après l'autre, avant de revenir à l'aquarium
AMBIANCES = ('aquarium', 'lagon', 'abysses', 'banquise', 'aurore')
ETAT = {'depuis': 0, 'vers': 0, 'passage': 1.0, 'eclair': 0.0, 'attente_doree': 60 * 15, 'vide': 0, 'final': 0,
        'finals': 0}
# Le décor final (la nuit étoilée) se mérite : il s'ouvre quand on perce la bulle dorée de l'aurore, donc après avoir
# traversé les quatre décors. Il dure une minute, puis l'aquarium revient et le tour recommence
FINAL = len(AMBIANCES)
IMAGES_DU_FINAL = 60 * 60
# Essai du 4 déc. : 40 s par décor, le tour complet prenait trois minutes et demie. Raccourci pour qu'on atteigne
# le décor final en moins de deux minutes (une démonstration, une vidéo de portfolio)
ATTENTE_DOREE = (60 * 12, 60 * 22)
# Sans personne pendant deux minutes, le décor revient à l'aquarium
IMAGES_AVANT_RETOUR = 60 * 120
CHOC = {'x': 0.0, 'y': 0.0, 'age': -1.0, 'force': 0.0, 'creve': False, 'sons': 0}
# L'aquarium ne laisse personne attendre. Quand quelqu'un est là sans rien percer, il vient le chercher :
# après 5 s les bulles dérivent vers lui, après 8 s la bulle dorée arrive tout de suite près de lui, après 15 s une
# onde part de son corps et une salve de bulles monte autour de lui. Puis le cycle reprend tant qu'il ne perce rien
CALME = {'images': 0, 'relances': 0, 'percees': 0}
# La série : percer des bulles coup sur coup (moins d'une seconde et demie entre deux) fait monter les notes et
# grossir les éclats. La cinquième bulle de la série déclenche une récompense : une onde de lumière part de la main,
# un arpège sonne, et la prochaine bulle dorée arrive cinq secondes plus tôt. Puis la série repart de zéro
SERIE = {'compte': 0, 'images': 999, 'reussies': 0}
# L'accueil : quand quelqu'un arrive (après trois secondes sans personne), toutes les bulles viennent former un anneau
# qui tourne autour de lui, puis une onde douce part de son corps et elles repartent, à portée de main
ACCUEIL = {'absent': 999, 'images': 0, 'faits': 0}
IMAGES_D_ACCUEIL = 100
# La fin du décor final : dix secondes de montée (un cœur de lumière grandit au milieu du ciel), puis la supernova
IMAGES_DE_MONTEE = 60 * 10
SERIES = []
BULLES_PAR_SERIE = 5
IMAGES_ENTRE_DEUX = 90
IMAGES_AVANT_DERIVE, IMAGES_AVANT_DOREE, IMAGES_AVANT_SALVE = 60 * 5, 60 * 8, 60 * 15


def reglage(nom):
    return op('fe_reglages')[nom].eval()


def nouvelle(bulle, en_bas=True):
    l, h = reglage('ecran_l'), reglage('ecran_h')
    bulle.update({'x': random.uniform(-l * 0.32, l * 0.32), 'y': -h / 2 + 0.1 if en_bas else random.uniform(-h / 2, h / 2 - 0.4),
                  'z': random.uniform(-0.35, -0.75), 'r': random.uniform(0.07, 0.12), 'v': random.uniform(0.0016, 0.0028),
                  'phase': random.random() * 6.28, 'eclat': 0.0, 'attente': 0, 'doree': False, 'serie': 0.0})


def choc(x=None, y=None, force=1.0, creve=True):
    # Lance une onde de choc. Sans centre donné : depuis le corps du visiteur, ou le milieu de l'aquarium
    if x is None:
        vu = reglage('corps_vu') > 0.3
        x, y = (reglage('corps_x'), reglage('corps_y')) if vu else (0.0, 0.0)
    CHOC.update({'x': x, 'y': y, 'age': 0.0, 'force': force, 'creve': creve, 'sons': 0})
    if creve:
        CHOCS.append(force)


def changer_d_ambiance(vers=None):
    ETAT['depuis'] = ETAT['vers']
    ETAT['vers'] = (ETAT['vers'] + 1) % len(AMBIANCES) if vers is None else vers
    ETAT['passage'] = 0.0
    if ETAT['vers'] != FINAL:
        ETAT['final'] = 0


def ouvrir_le_final():
    # La vitre cède : un grand éclair, une onde de choc qui part du milieu et crève toutes les bulles, la nuit s'ouvre
    changer_d_ambiance(FINAL)
    ETAT['final'] = IMAGES_DU_FINAL
    ETAT['finals'] += 1
    ETAT['eclair'] = 2.2
    choc(0.0, 0.0, force=1.0, creve=True)
    for b in BULLES:
        if b['doree'] and b['eclat'] == 0:
            b['eclat'] = 0.01


def envoyer_une_doree(pres_de=None, vite=True):
    # La bulle la plus près de revenir (ou la plus basse) devient la bulle dorée. pres_de : elle naît à côté de ce x
    libres = [b for b in BULLES if b['eclat'] == 0 and not b['doree']]
    if not libres:
        return
    b = max(libres, key=lambda b: b['attente'])
    nouvelle(b)
    b.update({'doree': True, 'r': 0.15, 'v': 0.0022, 'z': -0.4})
    if pres_de is not None:
        b['x'] = borner(pres_de + random.choice((-0.45, 0.45)))
        if vite:
            b['v'] = 0.0035


def borner(x):
    limite = reglage('ecran_l') * 0.32
    return max(-limite, min(limite, x))


def salve(x, y):
    # Une onde douce part du corps, et quatre bulles montent tout autour de lui, vite, à portée de main
    choc(x, y, force=0.5, creve=False)
    libres = [b for b in BULLES if not b['doree'] and b['eclat'] == 0][:4]
    for rang, b in enumerate(libres):
        nouvelle(b)
        b.update({'x': borner(x + (-0.55, -0.3, 0.3, 0.55)[rang]), 'y': y - 0.5 - 0.15 * (rang % 2), 'v': 0.004, 'attente': 0})
    CALME['relances'] += 1


def touchee(bulle):
    # La bulle est-elle sur la silhouette d'une personne debout ? Même correspondance que la sculpture dans le shader
    masque = op('fe_suivi').module.DEBOUT[..., 0]
    l, h = reglage('ecran_l'), reglage('ecran_h')
    hauteur, largeur = masque.shape
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        u = (bulle['x'] + dx * bulle['r'] * 0.7) / (l * 0.62) + 0.5
        v = (bulle['y'] + dy * bulle['r'] * 0.7 + 0.15) / (h * 0.92) + 0.5
        if 0 <= u < 1 and 0 <= v < 1 and masque[int(v * hauteur), int(u * largeur)] > 0.5:
            return True
    return False


def onFrameStart(frame):
    if not BULLES:
        for _ in range(NOMBRE):
            b = {}
            nouvelle(b, en_bas=False)
            BULLES.append(b)
    h = reglage('ecran_h')
    surface = h / 2 - 0.22
    # La bulle dorée : une seule à la fois, de temps en temps
    if ETAT['final'] > 0:
        # Le décor final dure une minute, sans bulle dorée, puis l'aquarium revient
        ETAT['final'] -= 1
        if ETAT['final'] == 0:
            # La supernova : un éclair très fort, une onde qui crève tout, et l'aquarium revient dans la lumière
            ETAT['eclair'] = 3.0
            choc(0.0, 0.0, force=1.0, creve=True)
            changer_d_ambiance(0)
            ETAT['attente_doree'] = 60 * 20
    elif not any(b['doree'] for b in BULLES):
        ETAT['attente_doree'] -= 1
        if ETAT['attente_doree'] <= 0:
            # Elle naît près du visiteur s'il y en a un : au bord de l'aquarium, elle repartait sans être vue
            vu_ici = reglage('corps_vu') > 0.3
            envoyer_une_doree(pres_de=reglage('corps_x') + random.uniform(-0.3, 0.3) if vu_ici else None, vite=False)
            ETAT['attente_doree'] = random.randint(*ATTENTE_DOREE)
    # L'onde de choc avance : une seconde et quart pour traverser l'aquarium
    if CHOC['age'] >= 0:
        CHOC['age'] += 1 / 75
        if CHOC['age'] >= 1:
            CHOC['age'] = -1.0
    rayon_du_choc = CHOC['age'] * 4.5 if CHOC['age'] >= 0 and CHOC['creve'] else -1.0
    # Le décor : passage en deux secondes et demie, éclair doré qui retombe, retour à l'aquarium quand la salle est vide
    ETAT['passage'] = min(1.0, ETAT['passage'] + 1 / 150)
    # Ramené à zéro net : à force de multiplier, la valeur devenait si petite que le paramètre du shader partait à
    # l'infini, et tout l'aquarium virait au blanc (4 déc., après deux heures de marche)
    ETAT['eclair'] = ETAT['eclair'] * 0.95 if ETAT['eclair'] > 0.001 else 0.0
    ETAT['vide'] = 0 if reglage('vu') > 0.5 else ETAT['vide'] + 1
    if ETAT['vide'] == IMAGES_AVANT_RETOUR and ETAT['vers'] != 0:
        changer_d_ambiance(0)
    # Quelqu'un est là et ne perce rien : l'aquarium vient le chercher
    present = reglage('corps_vu') > 0.3
    cx, cy = reglage('corps_x'), reglage('corps_y')
    CALME['images'] = CALME['images'] + 1 if present else 0
    if present and ACCUEIL['absent'] > 180 and ACCUEIL['images'] == 0:
        ACCUEIL['images'] = 1
        ACCUEIL['faits'] += 1
        for b in BULLES:
            if b['attente'] > 0:
                nouvelle(b, en_bas=False)
    ACCUEIL['absent'] = 0 if present else ACCUEIL['absent'] + 1
    if ACCUEIL['images'] > 0:
        ACCUEIL['images'] += 1
        CALME['images'] = 0
        ronde = [b for b in BULLES if not b['doree'] and b['eclat'] == 0]
        for rang, b in enumerate(ronde):
            angle = 6.2832 * rang / max(1, len(ronde)) + ACCUEIL['images'] * 0.025
            b['x'] += (cx + 0.7 * math.cos(angle) - b['x']) * 0.07
            b['y'] += (min(surface - 0.15, cy + 0.3 + 0.7 * math.sin(angle)) - b['y']) * 0.07
            b['accueil'] = True
        if ACCUEIL['images'] >= IMAGES_D_ACCUEIL or not present:
            ACCUEIL['images'] = 0
            for b in BULLES:
                b['accueil'] = False
            if present:
                choc(cx, cy, force=0.5, creve=False)
    if CALME['images'] == IMAGES_AVANT_DOREE and ETAT['final'] == 0 and not any(b['doree'] for b in BULLES):
        envoyer_une_doree(pres_de=cx)
        ETAT['attente_doree'] = random.randint(*ATTENTE_DOREE)
        CALME['relances'] += 1
    if CALME['images'] >= IMAGES_AVANT_SALVE:
        salve(cx, cy)
        CALME['images'] = IMAGES_AVANT_DERIVE
    derive = CALME['images'] > IMAGES_AVANT_DERIVE
    SERIE['images'] += 1
    if SERIE['images'] > IMAGES_ENTRE_DEUX:
        SERIE['compte'] = 0
    for b in BULLES:
        if b['attente'] > 0:
            b['attente'] -= 1
            if b['attente'] == 0:
                nouvelle(b)
            continue
        if b.get('accueil') and b['eclat'] == 0:
            continue
        if derive and b['eclat'] == 0:
            b['x'] += max(-0.004, min(0.004, (cx - b['x']) * 0.006))
        elif present and b['doree'] and b['eclat'] == 0 and abs(cx - b['x']) > 0.45:
            # La bulle dorée suit le visiteur de loin : elle reste à portée de bras, sans se jeter sur lui
            b['x'] += max(-0.003, min(0.003, (cx - b['x']) * 0.004))
        if b['eclat'] > 0:
            # Elle éclate en une demi-seconde, puis une autre la remplace un peu plus tard
            b['eclat'] += 1 / 30
            if b['eclat'] >= 1:
                b['eclat'], b['attente'] = 0.0, random.randint(60, 200)
            continue
        b['y'] += b['v']
        b['x'] += math.sin(frame * 0.02 + b['phase']) * 0.0008
        if b['y'] > surface - b['r']:
            # Arrivée à la surface sans être percée : elle crève toute seule, sans bruit
            b['eclat'] = 0.01
            if b['doree']:
                # Une bulle dorée manquée revient vite : on ne fait pas attendre le décor suivant
                ETAT['attente_doree'] = 60 * 4
                CALME['manquees'] = CALME.get('manquees', 0) + 1
        elif touchee(b):
            b['eclat'] = 0.01
            CALME['images'] = 0
            CALME['percees'] += 1
            if b['doree']:
                # La bulle dorée percée : un éclair, une onde douce qui part d'elle, et le décor change
                DOREES.append((b['x'], b['y']))
                if ETAT['vers'] == FINAL - 1:
                    ouvrir_le_final()
                else:
                    ETAT['eclair'] = 1.0
                    changer_d_ambiance()
                    choc(b['x'], b['y'], force=0.6, creve=False)
            else:
                SERIE['compte'] += 1
                SERIE['images'] = 0
                b['serie'] = SERIE['compte'] / BULLES_PAR_SERIE
                CREVEES.append((b['x'], b['y'], SERIE['compte'] - 1))
                if SERIE['compte'] >= BULLES_PAR_SERIE:
                    SERIE['compte'] = 0
                    SERIE['reussies'] += 1
                    SERIES.append((b['x'], b['y']))
                    ETAT['eclair'] = max(ETAT['eclair'], 0.45)
                    choc(b['x'], b['y'], force=0.8, creve=False)
                    ETAT['attente_doree'] -= 60 * 5
        elif not b['doree'] and rayon_du_choc > math.hypot(b['x'] - CHOC['x'], b['y'] - CHOC['y']):
            # L'onde de choc crève les bulles qu'elle atteint (pas la dorée : elle se mérite). Trois sons au plus
            b['eclat'] = 0.01
            if CHOC['sons'] < 3:
                CHOC['sons'] += 1
                CREVEES.append((b['x'], b['y']))
    DONNEES.fill(0)
    for k, b in enumerate(BULLES[:16]):
        if b['attente'] > 0:
            continue
        DONNEES[0, k] = (b['x'], b['y'], b['z'], b['r'])
        DONNEES[1, k] = (b['eclat'], 1.0, 1.0 if b['doree'] else 0.0, b.get('serie', 0.0) if b['eclat'] > 0 else 0.0)
    op('fe_bulles').cook(force=True)
    finale = op('fe_finale')
    if finale is not None:
        finale.par.vec4valuex, finale.par.vec4valuey = ETAT['depuis'], ETAT['vers']
        finale.par.vec4valuez, finale.par.vec4valuew = ETAT['passage'], ETAT['eclair']
        finale.par.vec5valuex, finale.par.vec5valuey = CHOC['x'], CHOC['y']
        finale.par.vec5valuez, finale.par.vec5valuew = CHOC['age'], CHOC['force']
        # Les repères : un par décor ouvert, quatre pendant le décor final, qui s'éteignent au retour à l'aquarium
        avant, apres = min(ETAT['depuis'], FINAL - 1), min(ETAT['vers'], FINAL - 1)
        finale.par.vec6valuex = avant + (apres - avant) * ETAT['passage']
        finale.par.vec6valuey = 1.0 if ETAT['vers'] == FINAL else 0.0
        finale.par.vec6valuez = max(0.0, 1.0 - ETAT['final'] / IMAGES_DE_MONTEE) if ETAT['final'] > 0 else 0.0
    return
"""
bulles_meneur.par.framestart = True
bulles_meneur.par.active = True
bulles_tex = recreer('fe_bulles', scriptTOP)
bulles_tex.par.outputresolution = 'custom'
bulles_tex.par.resolutionw, bulles_tex.par.resolutionh = 16, 2
bulles_tex.par.format = 'rgba32float'
bulles_tex.par.callbacks.eval().text = """def onCook(scriptOp):
    scriptOp.copyNumpyArray(op('fe_bulles_meneur').module.DONNEES)
    return
"""

# 4. La faune en 3D : les animaux de lumière de vivant.glsl, posés à leur profondeur dans l'aquarium.
# fe_faune_meneur les fait nager dans la boîte ; le plus curieux vient à la vitre, devant le visiteur.
faune_meneur = recreer('fe_faune_meneur', executeDAT)
faune_meneur.text = '''import math
import random
import numpy as np

# x, y, z en mètres (la vitre est en z = 0, le fond en z = -profondeur). Une colonne par animal
DONNEES = np.zeros((3, 16, 4), dtype=np.float32)
# espèce (indice de vivant.glsl), rayon en mètres, vitesse de croisière, battement, teinte
MODELES = {
    'poisson': (2, 0.13, 0.010, 0.25, (0.5, 1.1, 1.6)),
    'raie': (1, 0.50, 0.006, 0.04, (0.45, 0.85, 1.3)),
    'tortue': (7, 0.42, 0.005, 0.05, (0.4, 1.2, 0.8)),
    'meduse': (8, 0.34, 0.003, 0.06, (1.1, 0.55, 1.2)),
    'baleine': (0, 1.35, 0.006, 0.02, (0.5, 1.0, 1.4)),
}
ANIMAUX = []
ETAT = {'curieux': None, 'depuis': 0, 'temps': 0}


def ajouter(nom, x, y, z, meneur=None):
    espece, rayon, vitesse, battement, teinte = MODELES[nom]
    ANIMAUX.append({'nom': nom, 'espece': espece, 'rayon': rayon * random.uniform(0.85, 1.15), 'croisiere': vitesse,
                    'battement': battement, 'teinte': teinte, 'p': [x, y, z], 'v': [vitesse, 0.0, 0.0], 'cible': [x, y, z],
                    'nage': random.random() * 6.28, 'meneur': meneur, 'decalage': [random.uniform(-0.35, 0.35) for _ in range(3)]})
    return ANIMAUX[-1]


def boite():
    r = op('fe_reglages')
    return r['ecran_l'].eval(), r['ecran_h'].eval(), r['profondeur'].eval()


def peupler():
    l, h, p = boite()
    chef = ajouter('poisson', 0.0, 0.0, -1.2)
    for _ in range(8):
        ajouter('poisson', random.uniform(-0.5, 0.5), random.uniform(-0.3, 0.3), -1.2 + random.uniform(-0.3, 0.3), chef)
    ajouter('raie', -1.0, -0.6, -1.8)
    ajouter('tortue', 1.2, 0.3, -1.0)
    ajouter('meduse', 0.6, 0.5, -2.0)
    ajouter('baleine', -l, 0.2, -p + 0.4)


def nouvelle_cible(animal):
    l, h, p = boite()
    m = animal['rayon']
    animal['cible'] = [random.uniform(-l / 2 + m, l / 2 - m), random.uniform(-h / 2 + m * 0.6, h / 2 - m * 0.6), random.uniform(-p + m * 0.5, -0.4)]


def onFrameStart(frame):
    if not ANIMAUX:
        peupler()
        for a in ANIMAUX:
            nouvelle_cible(a)
    ETAT['temps'] += 1
    l, h, p = boite()
    r = op('fe_reglages')
    vu = r['vu'].eval() > 0.5
    oeil = (r['oeil_x'].eval(), r['oeil_y'].eval())
    # Le plus curieux : tour à tour la tortue, la raie, la méduse, le banc. Il vient à la vitre, devant le visiteur,
    # reste un moment à le regarder, puis repart et laisse sa place
    candidats = [a for a in ANIMAUX if a['nom'] in ('tortue', 'raie', 'meduse') or (a['nom'] == 'poisson' and a['meneur'] is None)]
    if vu:
        ETAT['depuis'] += 1
        if ETAT['curieux'] is None or ETAT['depuis'] > 60 * 9:
            ancien = ETAT['curieux']
            choix = [a for a in candidats if a is not ancien]
            ETAT['curieux'], ETAT['depuis'] = random.choice(choix), 0
            if ancien is not None:
                nouvelle_cible(ancien)
    else:
        ETAT['curieux'] = None
    for a in ANIMAUX:
        if a is ETAT['curieux']:
            # Devant le visiteur, juste derrière la vitre, un peu de côté pour ne pas se cacher l'un l'autre
            a['cible'] = [max(-l / 2 + a['rayon'], min(l / 2 - a['rayon'], oeil[0] * 0.7 + 0.3 * math.sin(ETAT['temps'] * 0.01))),
                          max(-h / 2 + 0.3, min(h / 2 - 0.3, oeil[1] + 0.1 * math.sin(ETAT['temps'] * 0.017))), -0.25 - a['rayon'] * 0.4]
        elif a['meneur'] is not None:
            m = a['meneur']
            a['cible'] = [m['p'][0] + a['decalage'][0], m['p'][1] + a['decalage'][1] * 0.6, m['p'][2] + a['decalage'][2]]
        elif a['nom'] == 'baleine':
            # La baleine passe au loin, d'un bord à l'autre, puis revient de l'autre côté
            if abs(a['p'][0]) > l * 0.9 and a['v'][0] * a['p'][0] > 0:
                a['p'][0] = -math.copysign(l * 0.9, a['p'][0])
            a['cible'] = [a['p'][0] + math.copysign(1.0, a['v'][0] or 1.0), 0.3 * math.sin(ETAT['temps'] * 0.002), -p + 0.5]
        elif math.dist(a['p'], a['cible']) < 0.3:
            nouvelle_cible(a)
        # Nage souple : la vitesse tourne vers la cible, avec de l'inertie
        d = [a['cible'][i] - a['p'][i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in d)) + 1e-6
        voulu = a['croisiere'] * (1.6 if a is ETAT['curieux'] and n > 0.4 else 1.0) * min(1.0, n * 2.0 + 0.3)
        for i in range(3):
            a['v'][i] += (d[i] / n * voulu - a['v'][i]) * 0.03
            a['p'][i] += a['v'][i]
        a['nage'] += a['battement'] * (0.6 + 40 * math.sqrt(a['v'][0] ** 2 + a['v'][1] ** 2))
    DONNEES.fill(0)
    for k, a in enumerate(ANIMAUX[:16]):
        cap = math.atan2(a['v'][1], a['v'][0])
        DONNEES[0, k] = (a['p'][0], a['p'][1], a['p'][2], a['rayon'])
        DONNEES[1, k] = (cap, a['nage'], a['espece'], min(1.0, 60 * math.sqrt(sum(x * x for x in a['v']))))
        DONNEES[2, k] = (*a['teinte'], 1.0 if a is ETAT['curieux'] else 0.0)
    op('fe_faune').cook(force=True)
    return
'''
faune_meneur.par.framestart = True
# Philippe ne veut pas d'animaux dans l'aquarium (1er déc.) : la faune reste écrite mais éteinte
faune_meneur.par.active = False
faune = recreer('fe_faune', scriptTOP)
faune.par.outputresolution = 'custom'
faune.par.resolutionw, faune.par.resolutionh = 16, 3
faune.par.format = 'rgba32float'
faune.par.callbacks.eval().text = '''def onCook(scriptOp):
    scriptOp.copyNumpyArray(op('fe_faune_meneur').module.DONNEES)
    return
'''

finale = recreer('fe_finale', glslTOP)
finale.par.pixeldat = code.path
finale.par.outputresolution = 'custom'
finale.par.resolutionw, finale.par.resolutionh = LARGEUR, HAUTEUR
finale.par.format = 'rgba16float'
finale.inputConnectors[0].connect(faune)
corps_lisse = recreer('fe_corps_lisse', blurTOP)
corps_lisse.inputConnectors[0].connect(corps)
corps_lisse.par.size = 2
finale.inputConnectors[1].connect(corps_lisse)
finale.inputConnectors[2].connect(bulles_tex)
finale.seq.vec.numBlocks = 7
finale.par.vec0name = 'uTemps'
finale.par.vec0valuex.expr = 'absTime.seconds % 3600'
finale.par.vec0valuey.expr = "op('fe_reglages')['chaleur']"
finale.par.vec1name = 'uOeil'
for axe, canal in zip('xyz', ('oeil_x', 'oeil_y', 'oeil_z')):
    finale.par[f'vec1value{axe}'].expr = f"op('fe_reglages')['{canal}']"
finale.par.vec2name = 'uBoite'
for axe, canal in zip('xyz', ('ecran_l', 'ecran_h', 'profondeur')):
    finale.par[f'vec2value{axe}'].expr = f"op('fe_reglages')['{canal}']"

finale.par.vec3name = 'uCorps'
for axe, canal in zip('xyzw', ('corps_x', 'corps_y', 'corps_z', 'corps_vu')):
    finale.par[f'vec3value{axe}'].expr = f"op('fe_reglages')['{canal}']"
finale.par.vec4name = 'uAmbiance'
finale.par.vec4valuez = 1
finale.par.vec5name = 'uChoc'
finale.par.vec5valuez = -1
finale.par.vec6name = 'uFinal'

for i, noeud in enumerate((reglages, suivi, finale)):
    noeud.nodeX, noeud.nodeY = -1600 + 200 * i, -3000
finale.cook(force=True)
print('fe_finale :', finale.errors() or 'compilé sans erreur', f'({finale.width}×{finale.height})')
