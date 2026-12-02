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
# L'image projetée : 1920 × 1200, donc 16:10
LARGEUR, HAUTEUR = 1280, 800


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


# 1. Les mesures de la salle, en mètres, réglables à la main
reglages = reseau.op('fe_reglages') or reseau.create(constantCHOP, 'fe_reglages')
# Estimées le 1er déc. sur l'image de l'Osmo (hall) : écran d'environ 4,6 × 2,9 m, Kinect sur pied à gauche,
# vers le tiers bas de l'image, un mètre devant la toile. [UNCLEAR] à mesurer au mètre ruban
VALEURS = (('ecran_l', 4.6), ('ecran_h', 2.9), ('kinect_x', -1.9), ('kinect_y', -0.5), ('kinect_z', 1.0),
           ('profondeur', 3.0), ('oeil_x', 0.0), ('oeil_y', 0.0), ('oeil_z', 3.0), ('vu', 0.0))
for rang, (nom, valeur) in enumerate(VALEURS):
    setattr(reglages.par, f'name{rang}', nom)
    if True:
        reglages.par[f'value{rang}'] = valeur

# 2. Le suivi de la tête : le point le plus haut de la plus grande silhouette, et sa distance
suivi = recreer('fe_suivi', executeDAT)
suivi.text = '''import math
import cv2
import numpy as np

# Champ de vision de la Kinect v2 : 70,6 degrés en largeur, 60 en hauteur
TAN_L, TAN_H = math.tan(math.radians(35.3)), math.tan(math.radians(30.0))
OEIL = [0.0, 0.0, 3.0]
VITESSE = [0.0, 0.0, 0.0]
CIBLE = [0.0, 0.0, 3.0]
PERDU = [999]


def lire(nom):
    return op('fe_reglages')[nom].eval()


def ecrire(nom, valeur):
    tableau = op('fe_reglages')
    for rang in range(10):
        if tableau.par[f'name{rang}'].eval() == nom:
            tableau.par[f'value{rang}'] = valeur


def onFrameStart(frame):
    masque = op('kn_masque').numpyArray(delayed=True)
    profondeur = op('kn_profondeur').numpyArray(delayed=True)
    if masque is None or profondeur is None:
        return
    corps = (masque[..., 0] > 0.5).astype(np.uint8)
    nombre, etiquettes, mesures, _ = cv2.connectedComponentsWithStats(corps)
    vu = 0.0
    if nombre > 1:
        plus_grande = 1 + int(np.argmax(mesures[1:, cv2.CC_STAT_AREA]))
        if mesures[plus_grande, cv2.CC_STAT_AREA] > 1500:
            lignes, colonnes = np.nonzero(etiquettes == plus_grande)
            # Le haut de la tête (l'image de TouchDesigner part du bas), puis on descend d'une demi-tête : les yeux
            haut = lignes.max()
            dans_la_tete = lignes > haut - 18
            ligne, colonne = float(np.median(lignes[dans_la_tete])), float(np.median(colonnes[dans_la_tete]))
            hauteur, largeur = corps.shape
            # kn_masque est retourné en miroir, kn_profondeur non
            u, v = colonne / largeur, ligne / hauteur
            ph, pl = profondeur.shape[:2]
            fenetre = profondeur[max(0, int(v * ph) - 6):int(v * ph) + 6, max(0, int((1 - u) * pl) - 6):int((1 - u) * pl) + 6, 0]
            mesurees = fenetre[fenetre > 0.05]
            if mesurees.size:
                z = float(np.median(mesurees)) * 4.5
                # Position de la tête par rapport à la Kinect, puis par rapport au centre de l'image projetée
                x = (u - 0.5) * 2 * TAN_L * z + lire('kinect_x')
                y = (v - 0.5) * 2 * TAN_H * z + lire('kinect_y')
                cible = (x, y, z + lire('kinect_z'))
                # Une mesure aberrante (le bras, un reflet, un trou de profondeur) est ignorée
                if PERDU[0] > 30 or abs(cible[2] - CIBLE[2]) < 0.6:
                    CIBLE[:] = cible
                    vu = 1.0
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
    ecrire('oeil_x', OEIL[0])
    ecrire('oeil_y', OEIL[1])
    ecrire('oeil_z', max(OEIL[2], 0.5))
    ecrire('vu', vu)
    return
'''
suivi.par.framestart = True
suivi.par.active = True

# 3. L'aquarium vu depuis l'œil
code = reseau.op('fe_finale_code') or reseau.create(textDAT, 'fe_finale_code')
code.text = """uniform vec4 uTemps;
uniform vec4 uOeil;
uniform vec4 uBoite;
out vec4 fragColor;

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
vec3 absorber(vec3 c, float d) { return c * exp(-d * vec3(0.75, 0.22, 0.13)); }

void main()
{
    vec2 uv = vUV.st;
    float t = uTemps.x;
    vec2 ecran = uBoite.xy;
    float P = uBoite.z;
    vec3 oeil = uOeil.xyz;
    vec3 vitre = vec3((uv - 0.5) * ecran, 0.0);
    vec3 dir = normalize(vitre - oeil);
    vec3 bornes = vec3(ecran * 0.5, P);
    float tx = (sign(dir.x) * bornes.x - vitre.x) / dir.x;
    float ty = (sign(dir.y) * bornes.y - vitre.y) / dir.y;
    float tz = (-P - vitre.z) / dir.z;
    float tf = min(min(tx, ty), tz);
    vec3 q = vitre + dir * tf;
    float haut = ecran.y * 0.5;

    // La paroi touchée : sable et roche sombres, éclairés par les caustiques qui tombent de la surface
    vec3 paroi;
    if (tf == ty && dir.y > 0.0)
    {
        // La surface de l'eau vue de dessous : un miroir mouvant, très clair là où il laisse passer le ciel
        vec2 vague = q.xz * 2.0 + vec2(t * 0.25, -t * 0.18);
        float ride = bruit(vec3(vague, t * 0.4)) * 0.6 + bruit(vec3(vague * 2.7, t * 0.7)) * 0.4;
        float fenetre_ciel = smoothstep(0.35, 0.8, ride);
        paroi = mix(vec3(0.03, 0.28, 0.36), vec3(0.85, 1.0, 1.0), fenetre_ciel) * 1.3 + caustique(q.xz * 0.45, t * 0.5) * vec3(0.4, 0.7, 0.7);
    }
    else
    {
        vec2 s = (tf == tz) ? q.xy : (tf == tx ? vec2(q.z, q.y) : q.xz);
        float grain = bruit(vec3(s * 9.0, 1.0)) * 0.6 + bruit(vec3(s * 31.0, 4.0)) * 0.4;
        vec3 roche = mix(vec3(0.10, 0.12, 0.11), vec3(0.32, 0.30, 0.24), grain);
        if (tf == ty) roche = mix(vec3(0.38, 0.34, 0.25), vec3(0.62, 0.56, 0.42), grain);   // le sable du fond
        // Les caustiques tombent d'en haut : fortes au sol, plus faibles et étirées sur les parois
        float de_haut = clamp((q.y + haut) / ecran.y, 0.0, 1.0);
        float lumiere = (tf == ty) ? 1.0 : 0.25 + 0.75 * de_haut;
        paroi = roche * (0.35 + 2.2 * caustique(s * 0.45, t * 0.5) * lumiere) + vec3(0.2, 0.5, 0.55) * caustique(s * 0.45, t * 0.5) * lumiere * 0.6;
    }
    // Ce qu'on voit de la paroi, après la traversée de l'eau
    float traversee = tf;
    vec3 couleur = absorber(paroi, traversee * 0.9 + (haut - q.y) * 0.25);

    // L'eau elle-même : la lumière diffusée, plus forte vers la surface, et des rayons qui descendent en biais
    vec3 diffuse = vec3(0.0);
    const int PAS = 28;
    float longueur = min(tf, 6.0) / float(PAS);
    for (int i = 0; i < PAS; i++)
    {
        vec3 p = vitre + dir * (float(i) + 0.5 + 0.5 * hasard(uv.x * 91.0 + uv.y * 7.0)) * longueur;
        float profondeur_ici = haut - p.y;
        // Les rayons : une coupe de la lumière de surface, projetée en biais vers le bas
        vec2 source = p.xz + vec2(0.35, 0.15) * profondeur_ici;
        float rayon = pow(smoothstep(0.35, 1.0, bruit(vec3(source.x * 2.2, 0.0, source.y * 0.6) + vec3(0.0, t * 0.12, 0.0))), 2.0);
        float eclat = (0.04 + 0.75 * rayon) * exp(-profondeur_ici * 0.45);
        diffuse += absorber(vec3(0.55, 0.95, 1.0), float(i) * longueur) * eclat * longueur;
    }
    couleur += diffuse;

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
        float point = smoothstep(0.06, 0.0, length(dans - centre * 0.6)) * step(0.82, n);
        couleur += absorber(vec3(0.7, 0.9, 1.0), tp) * point * 0.5;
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
        couleur += absorber(vec3(0.75, 1.0, 1.0), ts * 0.6) * (1.3 * bord + 2.5 * reflet + 0.05);
    }

    // Finition : courbe de tons douce, léger vignetage
    couleur = 1.0 - exp(-couleur * 1.5);
    vec2 v = uv - 0.5;
    couleur *= 1.0 - 0.35 * dot(v, v) * 2.0;
    fragColor = TDOutputSwizzle(vec4(couleur, 1.0));
}
"""
finale = recreer('fe_finale', glslTOP)
finale.par.pixeldat = code.path
finale.par.outputresolution = 'custom'
finale.par.resolutionw, finale.par.resolutionh = LARGEUR, HAUTEUR
finale.par.format = 'rgba16float'
finale.seq.vec.numBlocks = 3
finale.par.vec0name = 'uTemps'
finale.par.vec0valuex.expr = 'absTime.seconds % 3600'
finale.par.vec1name = 'uOeil'
for axe, canal in zip('xyz', ('oeil_x', 'oeil_y', 'oeil_z')):
    finale.par[f'vec1value{axe}'].expr = f"op('fe_reglages')['{canal}']"
finale.par.vec2name = 'uBoite'
for axe, canal in zip('xyz', ('ecran_l', 'ecran_h', 'profondeur')):
    finale.par[f'vec2value{axe}'].expr = f"op('fe_reglages')['{canal}']"

for i, noeud in enumerate((reglages, suivi, finale)):
    noeud.nodeX, noeud.nodeY = -1600 + 200 * i, -3000
finale.cook(force=True)
print('fe_finale :', finale.errors() or 'compilé sans erreur', f'({finale.width}×{finale.height})')
