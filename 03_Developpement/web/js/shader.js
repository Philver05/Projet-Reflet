// Le shader de « La fenêtre », porté de TouchDesigner (03_Developpement/touchdesigner/fenetre_essai.py) vers WebGL 2.
// Ce qui change : les bulles arrivent par des uniformes au lieu d'une texture, la lave à plusieurs est retirée
// (une seule personne joue), et le relief de la silhouette vient d'un flou de son contour, parce qu'une webcam ne
// mesure pas la profondeur comme la Kinect.

export const SOMMET = `#version 300 es
in vec2 aPosition;
out vec2 vUV;
void main()
{
    vUV = aPosition * 0.5 + 0.5;
    gl_Position = vec4(aPosition, 0.0, 1.0);
}`;

// qualite : 'pleine' (ordinateur) ou 'legere' (téléphone : moins de pas dans l'eau, moins de bulles de décor)
export function fragment(qualite) {
    const legere = qualite === 'legere';
    return `#version 300 es
precision highp float;
#define PAS ${legere ? 12 : 28}
#define CHAPELETS ${legere ? 20 : 48}
#define TRANCHES ${legere ? 16 : 28}
#define PARTICULES ${legere ? 2 : 3}
in vec2 vUV;
out vec4 fragColor;

// x : le temps en secondes
uniform vec4 uTemps;
// La tête du visiteur devant la vitre, en mètres (la vitre est en z = 0)
uniform vec4 uOeil;
// x, y : largeur et hauteur de la vitre en mètres, z : profondeur de l'aquarium
uniform vec4 uBoite;
// Le centre du corps dans l'aquarium (d'où s'échappent de petites bulles), w : sa présence de 0 à 1
uniform vec4 uCorps;
// x : décor d'où l'on vient, y : décor où l'on va (0 aquarium, 1 lagon, 2 abysses, 3 banquise, 4 aurore, 5 nuit),
// z : avancement du passage, w : éclair doré quand une bulle dorée est percée
uniform vec4 uAmbiance;
// L'onde de choc : x, y son centre en mètres, z son âge de 0 à 1, w sa force
uniform vec4 uChoc;
// x : repères allumés en haut de la vitre (de 0 à 4), y : 1 pendant le décor final, z : montée vers la supernova
uniform vec4 uFinal;
// Les bulles à percer. uBulles : x, y, z, rayon. uEtats : éclatement, présente, dorée, élan de la série
uniform vec4 uBulles[16];
uniform vec4 uEtats[16];
// La silhouette vue par la webcam. Rouge : relief (0 devant, 1 derrière), vert : présence
uniform sampler2D uSilhouette;
// x, y : la main (souris ou doigt) sur la vitre, en mètres, z : son éclat, w : largeur sur hauteur de l'image de la webcam quand elle sculpte le corps (0 sinon)
uniform vec4 uMain;
// Le cadre de la webcam posé dans l'aquarium. x, y : sa largeur et sa hauteur en mètres, z : la distance de la
// sculpture à la vitre, w : son épaisseur
uniform vec4 uCadre;
// Les dix bouts de doigts. x, y : dans l'aquarium, z : leur éclat
uniform vec4 uDoigts[10];

float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bruit(vec3 x)
{
    vec3 i = floor(x), f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float hasard(float n) { return fract(sin(n * 127.1) * 43758.5453); }

// Caustiques : le réseau de lumière que la surface ondulée dessine sous l'eau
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

// Le décor final : la vitre donne sur la nuit. Le ciel est à l'infini, il ne dépend que de la direction du regard
vec3 ciel(vec3 d, float t)
{
    vec2 a = d.xy / max(-d.z, 0.15);
    float montee = uFinal.z;
    a *= 1.0 + 0.6 * montee * montee;
    vec3 c = vec3(0.004, 0.006, 0.02);
    float n1 = bruit(vec3(a * 1.2 + vec2(t * 0.01, 0.0), 3.0)) * 0.6 + bruit(vec3(a * 3.1, t * 0.02)) * 0.4;
    float n2 = bruit(vec3(a * 0.9 + 5.0, 9.0 + t * 0.015));
    float filament = 0.25 + 1.1 * pow(bruit(vec3(a * 5.5 + n1 * 1.5, 4.0 + t * 0.02)), 1.6);
    c += mix(vec3(0.5, 0.1, 0.9), vec3(0.1, 0.5, 1.2), n2) * pow(smoothstep(0.4, 0.85, n1), 2.0) * filament * 0.9;
    c += vec3(1.5, 0.85, 0.3) * pow(smoothstep(0.4, 0.8, n1 * n2 * 1.6), 2.0) * filament * 0.7;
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
    vec2 uv = vUV;
    float t = uTemps.x;
    // Le poids de chaque décor, de 0 à 1
    float passage = smoothstep(0.0, 1.0, uAmbiance.z);
    float POIDS[6];
    for (int i = 0; i < 6; i++)
        POIDS[i] = (abs(uAmbiance.x - float(i)) < 0.5 ? 1.0 - passage : 0.0) + (abs(uAmbiance.y - float(i)) < 0.5 ? passage : 0.0);
    float lagon = POIDS[1], abysses = POIDS[2], banquise = POIDS[3], aurore = POIDS[4], cosmos = POIDS[5];
    // L'onde de choc : un anneau qui s'élargit et déforme l'image à son passage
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
    // La couleur de l'eau éclairée, selon le décor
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
        float au_dessus = vitre.y - S;
        vec3 air = vec3(0.008, 0.02, 0.025) + vec3(0.06, 0.15, 0.16) * exp(-au_dessus * 14.0);
        air += vec3(0.7, 1.0, 1.0) * smoothstep(0.018, 0.0, au_dessus) * 0.9;
        // Les quatre repères : un petit cercle par décor à traverser, qui s'allume en or une fois le décor ouvert
        for (int i = 0; i < 4; i++)
        {
            float dr = length(vitre.xy - vec2((float(i) - 1.5) * 0.2, S + 0.115));
            float allume = clamp(uFinal.x - float(i), 0.0, 1.0);
            float bat = 1.0 + uFinal.y * 0.5 * sin(t * 4.0 + float(i) * 1.5);
            air += vec3(0.25, 0.4, 0.45) * smoothstep(0.006, 0.0, abs(dr - 0.022)) * 0.5 * (1.0 - allume);
            air += vec3(2.2, 1.4, 0.35) * (smoothstep(0.024, 0.012, dr) + 0.5 * exp(-dr * dr * 900.0)) * allume * bat;
        }
        air += vec3(1.3, 0.9, 0.28) * uAmbiance.w * 0.1;
        fragColor = vec4(1.0 - exp(-air * 1.5), 1.0);
        return;
    }
    float ty = dir.y > 0.0 ? (S - vitre.y) / dir.y : (-haut - vitre.y) / dir.y;
    float tz = (-P - vitre.z) / dir.z;
    float tf = min(min(tx, ty), tz);
    vec3 q = vitre + dir * tf;

    vec3 paroi;
    if (tf == ty && dir.y > 0.0)
    {
        // La surface de l'eau vue de dessous : un miroir mouvant, très clair là où il laisse passer le ciel
        vec2 vague = q.xz * 2.0 + vec2(t * 0.25, -t * 0.18);
        float ride = bruit(vec3(vague, t * 0.4)) * 0.6 + bruit(vec3(vague * 2.7, t * 0.7)) * 0.4;
        float fenetre_ciel = smoothstep(0.35, 0.8, ride);
        vec3 eau = mix(vec3(0.03, 0.28, 0.36), vec3(0.85, 1.0, 1.0), fenetre_ciel) * 1.3 + caustique(q.xz * 0.45, t * 0.5) * vec3(0.4, 0.7, 0.7);
        eau = mix(eau, eau * vec3(0.6, 1.3, 1.1) * 1.3, lagon);
        eau *= mix(1.0, 0.08, abysses);
        if (banquise > 0.001)
        {
            // Banquise : une plaque de glace pâle, parcourue de fissures claires qui ne bougent pas
            float fissure = pow(caustique(q.xz * 0.22, 3.0), 0.7);
            vec3 glace = vec3(0.5, 0.72, 0.9) * (0.55 + 0.45 * bruit(vec3(q.xz * 2.5, 2.0))) + vec3(1.0) * fissure * 0.9;
            eau = mix(eau, glace, banquise);
        }
        if (aurore > 0.001)
        {
            // Aurore : la nuit au-dessus de l'eau, et de grands voiles verts et violets qui ondulent
            float voile = pow(bruit(vec3(q.x * 1.3 + t * 0.07, q.z * 0.3, t * 0.12)), 2.0) + 0.5 * pow(bruit(vec3(q.x * 2.9 - t * 0.05, q.z * 0.5, t * 0.2 + 7.0)), 3.0);
            vec3 teinte_voile = mix(vec3(0.1, 1.5, 0.55), vec3(0.9, 0.25, 1.4), bruit(vec3(q.x * 0.7, t * 0.08, q.z * 0.6)));
            eau = mix(eau, vec3(0.005, 0.02, 0.05) + teinte_voile * voile * 2.6, aurore);
        }
        paroi = eau;
    }
    else
    {
        vec2 s = (tf == tz) ? q.xy : (tf == tx ? vec2(q.z, q.y) : q.xz);
        float grain = bruit(vec3(s * 9.0, 1.0)) * 0.6 + bruit(vec3(s * 31.0, 4.0)) * 0.4;
        vec3 roche = mix(vec3(0.10, 0.12, 0.11), vec3(0.32, 0.30, 0.24), grain);
        if (tf == ty) roche = mix(vec3(0.38, 0.34, 0.25), vec3(0.62, 0.56, 0.42), grain);   // le sable du fond
        // Les caustiques tombent d'en haut : fortes au sol, plus faibles sur les parois
        float de_haut = clamp((q.y + haut) / (S + haut), 0.0, 1.0);
        float lumiere = (tf == ty) ? 1.0 : 0.25 + 0.75 * de_haut;
        float reseau = caustique(s * 0.45, t * 0.5) * lumiere;
        vec3 eau = roche * (0.35 + 2.2 * reseau) + vec3(0.2, 0.5, 0.55) * reseau * 0.6;
        eau *= mix(vec3(1.0), vec3(1.35, 1.3, 1.0), lagon);
        eau *= mix(1.0, 0.06, abysses);
        eau = mix(eau, eau * vec3(0.85, 1.05, 1.35) + vec3(0.1, 0.14, 0.19) * grain, banquise);
        if (aurore > 0.001)
            eau = mix(eau, roche * 0.08 + vec3(0.1, 0.9, 0.45) * caustique(s * 0.45, t * 0.3) * lumiere * 0.7, aurore);
        paroi = eau;
    }
    // Ce qu'on voit de la paroi, après la traversée de l'eau
    vec3 couleur = absorber(paroi, tf * 0.9 + (S - q.y) * 0.25);
    // Le décor final : les parois disparaissent, la vitre donne sur la nuit
    if (cosmos > 0.001) couleur = mix(couleur, ciel(dir, t), cosmos);
    // Le ménisque : juste sous la surface, l'eau colle au verre et dessine un trait clair
    couleur += vec3(0.5, 0.9, 1.0) * smoothstep(0.03, 0.0, S - vitre.y) * 0.5;

    // L'eau elle-même : la lumière diffusée, plus forte vers la surface, et des rayons qui descendent en biais
    vec3 diffuse = vec3(0.0);
    float longueur = min(tf, 6.0) / float(PAS);
    float gigue = hasard(uv.x * 91.0 + uv.y * 7.0);
    for (int i = 0; i < PAS; i++)
    {
        vec3 p = vitre + dir * (float(i) + 0.5 + 0.5 * gigue) * longueur;
        float profondeur_ici = S - p.y;
        vec2 source = p.xz + vec2(0.35, 0.15) * profondeur_ici;
        float rayon = pow(smoothstep(0.35, 1.0, bruit(vec3(source.x * 2.2, 0.0, source.y * 0.6) + vec3(0.0, t * 0.12, 0.0))), 2.0);
        float eclat = (0.04 + 0.75 * rayon) * exp(-profondeur_ici * 0.45);
        diffuse += absorber(eau_claire, float(i) * longueur) * eclat * longueur;
    }
    couleur += diffuse * (1.0 - 0.9 * cosmos);

    // La neige marine : des particules en suspension, à plusieurs profondeurs
    for (int i = 0; i < PARTICULES; i++)
    {
        float plan = 0.4 + float(i) * 0.8 + 0.3 * hasard(float(i));
        float tp = (-plan - vitre.z) / dir.z;
        if (tp > tf) continue;
        vec3 p = vitre + dir * tp;
        vec2 cellule = floor(p.xy * 14.0);
        vec2 dans = fract(p.xy * 14.0) - 0.5;
        float n = hasard(cellule.x * 31.0 + cellule.y * 17.0 + float(i) * 5.0);
        vec2 centre = vec2(hasard(n * 3.1), hasard(n * 7.7)) - 0.5 + 0.2 * vec2(sin(t * 0.3 + n * 9.0), cos(t * 0.2 + n * 5.0));
        float point = smoothstep(0.06, 0.0, length(dans - centre * 0.6)) * step(0.82 - 0.4 * abysses - 0.25 * banquise - 0.3 * cosmos, n);
        // Dans les abysses, chaque particule est un être qui luit, turquoise ou violet, et qui pulse
        vec3 plancton = mix(vec3(0.1, 1.6, 1.4), vec3(0.9, 0.4, 1.8), step(0.5, hasard(n * 13.0))) * (0.35 + 0.65 * pow(0.5 + 0.5 * sin(t * 1.5 + n * 50.0), 2.0)) * 4.0;
        vec3 flocon = mix(mix(vec3(0.7, 0.9, 1.0), plancton, abysses), vec3(1.6, 1.8, 2.0), banquise);
        // Dans le décor final : une poussière d'étoiles dorée, proche, qui glisse devant le ciel quand on bouge
        flocon = mix(flocon, vec3(2.6, 2.0, 1.0) * (0.4 + 0.6 * pow(0.5 + 0.5 * sin(t * 2.0 + n * 50.0), 2.0)) * 3.0, cosmos);
        couleur += absorber(flocon, tp * mix(1.0, 0.25, min(1.0, abysses + cosmos))) * point * 0.5;
    }

    // Les bulles du décor : des chapelets qui montent du sol en ondulant
    for (int i = 0; i < CHAPELETS; i++)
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
        couleur += absorber(vec3(0.75, 1.0, 1.0), ts * 0.6) * (1.3 * bord + 2.5 * reflet + 0.05) * (1.0 - 0.85 * cosmos);
    }

    // Le reflet en sculpture de lignes : le corps est découpé en tranches de profondeur, dessinées en fines lignes
    // blanches. Vues depuis l'œil, les tranches glissent les unes devant les autres : la sculpture a un volume
    if (uMain.w > 0.01)
    {
        float devant = uCadre.z, epaisseur = uCadre.w;
        vec3 sculpture = vec3(0.0);
        for (int k = 0; k < TRANCHES; k++)
        {
            float zk = -devant - epaisseur * (float(k) + 0.5) / float(TRANCHES);
            float tp = (zk - vitre.z) / dir.z;
            if (tp < 0.0 || tp > tf) continue;
            vec3 p = vitre + dir * tp;
            // Le cadre de la caméra couvre toute la vitre : une main au bord de l'image est au bord de l'écran
            vec2 uvc = vec2(p.x / uCadre.x + 0.5, p.y / uCadre.y + 0.5);
            if (uvc.x < 0.0 || uvc.x > 1.0 || uvc.y < 0.0 || uvc.y > 1.0) continue;
            vec4 c = texture(uSilhouette, uvc);
            if (c.g < 0.03) continue;
            float relief = clamp(c.r, 0.0, 1.0);
            float zc = -devant - epaisseur * relief;
            float dans = 1.0 - smoothstep(0.0, epaisseur / float(TRANCHES) * 1.2, abs(zc - zk));
            if (dans <= 0.0) continue;
            float onde = sin(p.x * 7.0 + t * 0.9 + p.y * 3.0) * 0.012 + sin(p.x * 23.0 - t * 1.7) * 0.004;
            float ligne = smoothstep(0.35, 0.0, abs(fract((p.y + onde - relief * 0.12) * 60.0) - 0.5) * 2.0 - 0.5);
            float bord = clamp(fwidth(c.g) * 6.0, 0.0, 1.0);
            float face = mix(1.15, 0.5, relief);
            vec3 fil = vec3(0.85, 1.0, 1.0);
            fil = mix(fil, vec3(0.3, 2.4, 2.6), abysses);
            fil = mix(fil, vec3(0.5, 1.5, 0.9), aurore * 0.6);
            // Dans le décor final, le corps devient une constellation : des fils d'or semés de points qui scintillent
            fil = mix(fil, vec3(2.6, 1.8, 0.6) * (0.85 + 1.2 * pow(bruit(vec3(p.xy * 16.0, t * 1.5)), 3.0)), cosmos);
            vec3 lumiere_corps = fil * ligne * 0.55 * face + vec3(0.85, 1.0, 1.0) * bord * 0.9 + vec3(0.12, 0.35, 0.42) * 0.06;
            sculpture += absorber(lumiere_corps, tp * 0.5) * dans * c.g;
        }
        couleur += sculpture;
    }
    // De petites bulles s'échappent du corps (ou de la main) : il respire sous l'eau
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
            couleur += absorber(vec3(0.75, 1.0, 1.0), ts * 0.6) * (1.3 * bordb + 2.5 * refletb + 0.05) * uCorps.w * smoothstep(0.0, 0.1, vie);
        }
    }
    // Les bulles à percer : grosses, irisées, juste derrière la vitre. En éclatant : un anneau et des gouttelettes
    for (int i = 0; i < 16; i++)
    {
        vec4 b = uBulles[i];
        vec4 e = uEtats[i];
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
            float bord = pow(d / b.w, 6.0);
            float angle = atan(ecart.y, ecart.x);
            vec3 irise = 0.5 + 0.5 * cos(vec3(0.0, 2.1, 4.2) + angle * 2.0 + t * 0.7 + d * 30.0);
            vec3 eau_bulle = vec3(0.75, 1.0, 1.0);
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
                // Abysses : une méduse de lumière, un cœur qui bat et des filaments qui rayonnent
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
            // L'éclatement : un anneau qui s'élargit et pâlit, et huit gouttelettes projetées.
            // Dans une série, chaque éclat est plus grand et plus vif que le précédent (e.w : de 0,2 à 1)
            float age = e.x;
            float elan = e.w;
            float anneau = smoothstep(0.012 + 0.012 * elan, 0.0, abs(d - b.w * (1.0 + (2.2 + 2.5 * elan) * age))) * (1.0 - age) * (1.0 + 1.5 * elan);
            float gouttes = 0.0;
            for (int g = 0; g < 8; g++)
            {
                float a = float(g) * 0.785 + 0.3;
                vec2 pos = vec2(cos(a), sin(a)) * b.w * (1.0 + (3.0 + 4.0 * elan) * age) + vec2(0.0, -0.1 * age * age);
                gouttes += smoothstep(0.012 + 0.01 * elan, 0.0, length(ecart - pos)) * (1.0 - age) * (1.0 + 1.5 * elan);
            }
            vec3 teinte_eclat = doree ? vec3(2.6, 1.7, 0.45) : vec3(0.8, 1.0, 1.0);
            if (!doree)
                teinte_eclat = mix(mix(mix(teinte_eclat, vec3(0.3, 2.2, 2.0), abysses), vec3(0.4, 2.0, 0.9), aurore), vec3(2.4, 1.7, 0.6), cosmos);
            couleur += absorber(teinte_eclat * (anneau * 1.2 + gouttes * 1.5), tp * 0.5);
        }
    }

    // Une lueur au bout de chaque doigt : on sait d'où part le geste, même quand la main est petite
    if (uMain.w > 0.01)
    {
        float zd = -uCadre.z - uCadre.w * 0.35;
        float td = (zd - vitre.z) / dir.z;
        vec2 pd = (vitre + dir * td).xy;
        float lueur = 0.0;
        for (int k = 0; k < 10; k++)
        {
            float dd = length(pd - uDoigts[k].xy);
            lueur += (exp(-dd * dd * 2600.0) * 0.9 + exp(-dd * dd * 260.0) * 0.16) * uDoigts[k].z;
        }
        couleur += mix(vec3(0.7, 1.0, 1.0), vec3(2.2, 1.6, 0.6), cosmos) * lueur;
    }

    // La main sur la vitre, quand le corps n'est pas sculpté : un petit anneau de lumière, pour savoir où l'on est
    if (uMain.z > 0.01)
    {
        float dm = length(vitre.xy - uMain.xy);
        vec3 teinte_main = mix(vec3(0.7, 1.0, 1.0), vec3(2.2, 1.6, 0.6), cosmos);
        couleur += teinte_main * (smoothstep(0.012, 0.0, abs(dm - 0.055)) * 0.55 + exp(-dm * dm * 500.0) * 0.3) * uMain.z;
    }

    // L'anneau de l'onde de choc brille en passant, et l'éclair doré d'une bulle dorée percée remplit l'eau un instant
    couleur += (eau_claire + vec3(0.25)) * onde_choc * 0.55;
    couleur += vec3(1.3, 0.9, 0.28) * uAmbiance.w * 0.45;
    // Finition : courbe de tons douce, léger vignetage
    couleur = 1.0 - exp(-couleur * 1.5);
    vec2 v = uv - 0.5;
    couleur *= 1.0 - 0.35 * dot(v, v) * 2.0;
    fragColor = vec4(couleur, 1.0);
}`;
}
