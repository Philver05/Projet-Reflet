// Dessine la faune et les fleurs par-dessus les lignes. Portage des shaders de 04_Documentation/simulations/lignes.html.
// Entrée 0 : sc_donnees, une colonne par animal ou par fleur (voir vivant_meneur.py).
// Chaque animal est fait de points de lumière avec un contour brillant, vu du dessus, la tête vers +x.
// Sortie : rouge, vert, bleu = lumière à ajouter. Alpha = opacité des fleurs, qui cachent les lignes.

uniform vec4 uTemps;
out vec4 fragColor;

// Nombres de places au plus. Le meneur écrit dans la colonne 63 combien sont vraiment occupées
const int PLACES_FAUNE = 52;
const int PLACES_FLEURS = 24;
const int PLACES_FILETS = 8;
const int PLACES_VISITEURS = 16;
const int PLACES_ONDES = 8;
const vec2 SOL = vec2(320.0, 180.0);

// Réglages de l'animal en cours de dessin
vec3 teinte;
float nage;
float eclat;
float pliAvant;
float pliArriere;
// De 0 (l'animal glisse, presque immobile) à 1 (il nage de toutes ses forces)
float effort;

float hasard(vec3 p)
{
    p = fract(p * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}

// Écart du corps par rapport à l'axe, à la distance s de la tête (0) à la queue (1)
float epine(float s)
{
    float milieu = 0.5 * (pliAvant + pliArriere);
    float angle = 0.0, ecart = 0.0;
    for (int i = 0; i < 12; i++)
    {
        float u = (float(i) + 0.5) / 12.0;
        float part = clamp(s * 12.0 - float(i), 0.0, 1.0);
        float k = u < 0.5 ? mix(pliAvant, milieu, u * 2.0) : mix(milieu, pliArriere, u * 2.0 - 1.0);
        angle += k * part / 12.0;
        ecart += angle * part / 12.0;
    }
    return ecart;
}

float membre(vec2 p, vec2 a, vec2 b, vec2 rayons)
{
    vec2 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    float rayon = mix(rayons.x, rayons.y, h);
    return smoothstep(rayon, rayon - 0.025, length(pa - ba * h));
}

// Courbe le corps le long du chemin de la tête, et le disperse en poussière quand l'animal éclate
vec2 assouplir(vec2 q)
{
    vec2 bloc = floor(q * 90.0);
    q += (vec2(hasard(vec3(bloc, 1.0)), hasard(vec3(bloc, 2.0))) - 0.5) * eclat * 0.3;
    q.y -= epine(clamp((0.85 - q.x) / 1.8, 0.0, 1.0)) * 1.2;
    return q;
}

// Remplit une forme de points de lumière qui scintillent, avec un contour brillant
vec3 habiller(vec2 q, float forme)
{
    float contour = forme * (1.0 - forme) * 4.0 * (1.0 - eclat);
    vec2 maille = q * 85.0;
    vec2 caseGrain = floor(maille);
    float tirage = hasard(vec3(caseGrain, 3.0));
    vec2 decalage = vec2(hasard(vec3(caseGrain, 4.0)), hasard(vec3(caseGrain, 5.0))) - 0.5;
    float point = smoothstep(0.32, 0.08, length(fract(maille) - 0.5 - decalage * 0.5)) * step(0.3, tirage);
    float scintille = 0.5 + 0.5 * sin(nage * 3.0 + tirage * 40.0);
    float lueur = forme * (0.05 + 0.12 * smoothstep(0.0, 1.0, forme));
    return teinte * (lueur + contour * 0.55 + point * forme * (0.35 + tirage) * scintille);
}

vec3 baleine(vec2 q)
{
    q = assouplir(q);
    // Vue du dessus, une baleine ne se tortille pas : sa queue bat de haut en bas. Seul l'arrière serpente un peu
    q.y -= sin(nage - q.x * 2.0) * (0.02 + 0.05 * effort) * pow(smoothstep(0.2, -1.0, q.x), 2.0);
    float ax = q.x, ay = abs(q.y);
    float large = 0.25 * sqrt(clamp((0.94 - ax) / 0.5, 0.0, 1.0)) * (0.13 + 0.87 * pow(smoothstep(-0.7, 0.35, ax), 1.4));
    float tronc = smoothstep(large, large - 0.03, ay) * step(-0.72, ax);
    float envergure = 0.3 * smoothstep(-0.66, -0.86, ax) * smoothstep(-1.0, -0.92, ax);
    float encoche = 0.12 * smoothstep(-0.84, -0.98, ax);
    float palmes = smoothstep(envergure, envergure - 0.03, ay) * smoothstep(encoche - 0.02, encoche + 0.02, ay) * step(ax, -0.64);
    float pedoncule = smoothstep(0.05, 0.02, ay) * step(ax, -0.62) * step(-0.86, ax);
    // Les nageoires rament lentement, même quand la baleine glisse
    float battement = (0.04 + 0.05 * effort) * sin(nage * 0.5);
    float nageoire = membre(vec2(ax, ay), vec2(0.3, 0.16), vec2(0.12, 0.3 + battement), vec2(0.075, 0.06));
    nageoire = max(nageoire, membre(vec2(ax, ay), vec2(0.12, 0.3 + battement), vec2(-0.12, 0.4 + battement), vec2(0.06, 0.02)));
    return habiller(q, max(max(tronc, nageoire), max(palmes, pedoncule)));
}

vec3 raie(vec2 q)
{
    q = assouplir(q);
    float ax = q.x;
    // Les ailes battent : elles se replient et se déploient en une vague qui part de la tête
    float ay = abs(q.y) * (1.0 + (0.1 + 0.3 * effort) * sin(nage - ax * 2.2));
    float pointe = ax + 0.3 * ay;
    float envergure = 0.9 * pow(clamp(1.0 - abs(pointe - 0.12) / 0.4, 0.0, 1.0), 1.5);
    float ailes = smoothstep(envergure, envergure - 0.04, ay);
    ailes = max(ailes, smoothstep(1.0, 0.8, length(vec2((ax - 0.05) / 0.52, ay / 0.2))));
    float queue = smoothstep(0.035, 0.012, abs(q.y - sin(nage - ax * 5.0) * 0.1 * smoothstep(-0.3, -0.97, ax))) * step(ax, -0.3) * step(-0.97, ax);
    float cornes = membre(vec2(ax, abs(q.y)), vec2(0.45, 0.1), vec2(0.7, 0.15), vec2(0.05, 0.025));
    return habiller(q, max(max(ailes, queue), cornes));
}

vec3 poisson(vec2 q)
{
    q.y -= sin(nage - q.x * 3.5) * (0.04 + 0.1 * effort) * smoothstep(0.35, -0.9, q.x);
    float profil = 0.2 * smoothstep(-0.7, -0.05, q.x) * smoothstep(0.92, 0.5, q.x) + 0.035 * step(-0.72, q.x) * step(q.x, 0.0);
    float queue = 0.2 * smoothstep(-0.6, -0.95, q.x) * step(-0.97, q.x);
    float nageoires = 0.085 * exp(-pow((q.x - 0.25) / 0.09, 2.0));
    float epaisseur = max(profil + nageoires, queue);
    return habiller(q, smoothstep(epaisseur, epaisseur - 0.045, abs(q.y)) * step(0.001, epaisseur));
}

vec3 salamandre(vec2 q)
{
    q = assouplir(q);
    q.y -= sin(nage - q.x * 4.5) * (0.06 + 0.14 * effort) * smoothstep(0.6, -1.0, q.x);
    float ax = q.x, ay = abs(q.y);
    float large = 0.135 * pow(smoothstep(-1.0, -0.1, ax), 0.8) * (1.0 - 0.25 * smoothstep(0.3, 0.55, ax)) + 0.012;
    float tronc = smoothstep(large, large - 0.03, ay) * step(ax, 0.6) * step(-0.98, ax);
    float tete = smoothstep(1.0, 0.75, length(vec2((ax - 0.66) / 0.24, ay / (0.17 - 0.1 * smoothstep(0.66, 0.9, ax)))));
    float cote = sign(q.y);
    float pattes = 0.0;
    for (int k = 0; k < 2; k++)
    {
        float attache = k == 0 ? 0.4 : -0.08;
        float pas = 0.09 * sin(nage * 2.0 + float(k) * 3.1416) * cote;
        vec2 genou = vec2(attache - 0.03, 0.25);
        vec2 pied = vec2(attache + pas + 0.1, 0.36);
        pattes = max(pattes, membre(vec2(ax, ay), vec2(attache, 0.08), genou, vec2(0.05, 0.04)));
        pattes = max(pattes, membre(vec2(ax, ay), genou, pied, vec2(0.04, 0.03)));
        pattes = max(pattes, smoothstep(0.065, 0.04, length(vec2(ax, ay) - pied)));
    }
    return habiller(q, max(max(tronc, tete), pattes));
}

vec3 phenix(vec2 q)
{
    q = assouplir(q);
    float ax = q.x, ay = abs(q.y);
    // Le phénix plane ailes ouvertes, et ne les replie que lorsqu'il force
    float battement = 1.0 - (0.08 + 0.4 * effort) * (0.5 + 0.5 * sin(nage));
    float pointe = ax + 0.45 * ay;
    float envergure = 0.95 * battement * pow(clamp(1.0 - abs(pointe - 0.3) / 0.34, 0.0, 1.0), 1.2);
    float plumes = 0.93 + 0.07 * cos(ay * 30.0);
    float ailes = smoothstep(envergure * plumes, envergure * plumes - 0.04, ay);
    float tronc = smoothstep(1.0, 0.75, length(vec2((ax - 0.08) / 0.46, ay / 0.1)));
    float tete = max(smoothstep(0.1, 0.07, length(vec2(ax - 0.56, ay))), membre(vec2(ax, ay), vec2(0.6, 0.0), vec2(0.78, 0.0), vec2(0.05, 0.008)));
    float traine = 0.0;
    for (int k = -1; k <= 1; k++)
    {
        float cote = float(k);
        float onde = sin(nage * 0.8 - ax * 5.0 + cote) * 0.05 * smoothstep(-0.3, -0.95, ax);
        traine = max(traine, membre(vec2(ax, q.y - onde), vec2(-0.3, cote * 0.03), vec2(-0.96, cote * 0.24), vec2(0.05, 0.012)));
    }
    return habiller(q, max(max(ailes, tronc), max(tete, traine)));
}

vec3 serpent(vec2 q)
{
    q = assouplir(q);
    q.y -= sin(nage - q.x * 7.0) * (0.1 + 0.12 * effort) * smoothstep(0.85, 0.1, q.x);
    float ax = q.x, ay = abs(q.y);
    float large = 0.075 * pow(smoothstep(-0.98, -0.3, ax), 0.7) + 0.008;
    float tronc = smoothstep(large, large - 0.03, ay) * step(ax, 0.72) * step(-0.98, ax);
    float tete = smoothstep(1.0, 0.75, length(vec2((ax - 0.76) / 0.17, ay / (0.12 - 0.07 * smoothstep(0.76, 0.93, ax)))));
    float langue = membre(vec2(ax, ay), vec2(0.9, 0.0), vec2(0.99, 0.04), vec2(0.014, 0.008));
    return habiller(q, max(max(tronc, tete), langue));
}

vec3 papillon(vec2 q)
{
    q = assouplir(q);
    float pli = 0.25 + 0.75 * abs(sin(nage));
    vec2 p = vec2(q.x, abs(q.y));
    float haute = smoothstep(1.0, 0.8, length(vec2((p.x - 0.22 - 0.25 * p.y) / 0.3, (p.y - 0.5 * pli) / (0.42 * pli))));
    float basse = smoothstep(1.0, 0.8, length(vec2((p.x + 0.28) / 0.22, (p.y - 0.33 * pli) / (0.27 * pli))));
    float tronc = smoothstep(1.0, 0.7, length(vec2(p.x / 0.55, p.y / 0.05)));
    return habiller(q, max(max(haute, basse), tronc));
}

// Une forme ronde : 1 au centre, 0 au-delà du bord
float galet(vec2 p, vec2 centre, vec2 rayons)
{
    return smoothstep(1.0, 0.8, length((p - centre) / rayons));
}

vec3 tortue(vec2 q)
{
    q = assouplir(q);
    float ax = q.x, ay = abs(q.y);
    float carapace = galet(vec2(ax, ay), vec2(-0.02, 0.0), vec2(0.5, 0.38));
    float tete = galet(vec2(ax, ay), vec2(0.63, 0.0), vec2(0.17, 0.11));
    // Les grandes palmes de devant rament ensemble, celles de derrière traînent
    float rame = (0.08 + 0.2 * effort) * sin(nage);
    float devant = membre(vec2(ax, ay), vec2(0.3, 0.26), vec2(0.12 - rame, 0.8), vec2(0.11, 0.035));
    float derriere = membre(vec2(ax, ay), vec2(-0.36, 0.24), vec2(-0.66, 0.42 + 0.3 * rame), vec2(0.075, 0.035));
    float queue = membre(vec2(ax, ay), vec2(-0.48, 0.0), vec2(-0.7, 0.0), vec2(0.04, 0.008));
    return habiller(q, max(max(carapace, tete), max(max(devant, derriere), queue)));
}

vec3 meduse(vec2 q)
{
    q = assouplir(q);
    // L'ombrelle se contracte pour avancer, puis se rouvre
    float pouls = sin(nage);
    float ombrelle = galet(q, vec2(0.48, 0.0), vec2(0.3 * (1.0 + 0.14 * pouls), 0.4 * (1.0 - (0.08 + 0.12 * effort) * pouls)));
    float filaments = 0.0;
    for (int k = -3; k <= 3; k++)
    {
        float rang = float(k);
        float ecarte = rang * 0.1 * (1.0 + 0.6 * smoothstep(0.3, -0.9, q.x));
        float onde = sin(nage * 0.7 - q.x * 6.0 + rang * 1.7) * 0.05 * smoothstep(0.3, -0.9, q.x);
        float finesse = mix(0.008, 0.03, smoothstep(-0.95, 0.3, q.x));
        filaments = max(filaments, smoothstep(finesse, finesse * 0.3, abs(q.y - ecarte - onde)) * step(q.x, 0.35) * step(-0.95 + 0.06 * abs(rang), q.x));
    }
    return habiller(q, max(ombrelle, filaments * 0.8));
}

vec3 requin(vec2 q)
{
    q = assouplir(q);
    q.y -= sin(nage - q.x * 3.5) * (0.03 + 0.08 * effort) * smoothstep(0.3, -1.0, q.x);
    float ax = q.x, ay = abs(q.y);
    float large = 0.17 * sqrt(clamp((0.96 - ax) / 0.45, 0.0, 1.0)) * (0.1 + 0.9 * pow(smoothstep(-0.85, 0.2, ax), 1.2));
    float tronc = smoothstep(large, large - 0.03, ay) * step(-0.82, ax);
    float ailerons = membre(vec2(ax, ay), vec2(0.26, 0.1), vec2(-0.06, 0.44), vec2(0.09, 0.015));
    float ventrales = membre(vec2(ax, ay), vec2(-0.34, 0.05), vec2(-0.5, 0.17), vec2(0.04, 0.008));
    float queue = membre(vec2(ax, ay), vec2(-0.76, 0.0), vec2(-0.98, 0.27), vec2(0.05, 0.012));
    return habiller(q, max(max(tronc, ailerons), max(ventrales, queue)));
}

vec3 pieuvre(vec2 q)
{
    q = assouplir(q);
    float ax = q.x, ay = abs(q.y);
    // Elle nage le manteau en avant, en se contractant, les bras en traîne
    float pouls = sin(nage);
    float manteau = galet(vec2(ax, ay), vec2(0.52, 0.0), vec2(0.36 * (1.0 + 0.08 * pouls), 0.25 * (1.0 - 0.1 * pouls)));
    float tete = galet(vec2(ax, ay), vec2(0.13, 0.0), vec2(0.2, 0.19));
    float bras = 0.0;
    for (int k = 0; k < 4; k++)
    {
        float rang = float(k);
        float onde = sin(nage - ax * 5.0 + rang * 1.3) * (0.04 + 0.05 * effort) * smoothstep(0.0, -0.9, ax);
        float ouverture = (0.04 + 0.16 * rang) * (1.0 - 0.35 * pouls);
        bras = max(bras, membre(vec2(ax, ay - onde), vec2(0.0, 0.04 + 0.04 * rang), vec2(-0.93 + 0.08 * rang, 0.06 + ouverture), vec2(0.06, 0.01)));
    }
    return habiller(q, max(max(manteau, tete), bras));
}

vec3 scarabee(vec2 q)
{
    q = assouplir(q);
    float ax = q.x, ay = abs(q.y);
    float cote = sign(q.y);
    float ventre = galet(vec2(ax, ay), vec2(-0.14, 0.0), vec2(0.5, 0.33));
    float thorax = galet(vec2(ax, ay), vec2(0.42, 0.0), vec2(0.22, 0.26));
    float tete = galet(vec2(ax, ay), vec2(0.7, 0.0), vec2(0.12, 0.13));
    float corne = max(membre(vec2(ax, ay), vec2(0.78, 0.0), vec2(0.98, 0.0), vec2(0.04, 0.012)), membre(vec2(ax, ay), vec2(0.78, 0.06), vec2(0.92, 0.16), vec2(0.03, 0.01)));
    float pattes = 0.0;
    for (int k = 0; k < 3; k++)
    {
        float attache = 0.38 - 0.34 * float(k);
        // Les pattes avancent par trois, en alternance, comme chez un insecte qui court
        float pas = 0.1 * sin(nage * 2.0 + float(k) * 3.1416) * cote;
        vec2 genou = vec2(attache + 0.06 - 0.1 * float(k), 0.52);
        vec2 pied = vec2(attache + pas - 0.08 * float(k), 0.82);
        pattes = max(pattes, membre(vec2(ax, ay), vec2(attache, 0.22), genou, vec2(0.035, 0.028)));
        pattes = max(pattes, membre(vec2(ax, ay), genou, pied, vec2(0.028, 0.012)));
    }
    // Le trait qui sépare les deux élytres
    float elytres = 1.0 - 0.6 * smoothstep(0.02, 0.0, ay) * step(ax, 0.2) * step(-0.6, ax);
    return habiller(q, max(max(ventre, thorax), max(max(tete, corne), pattes)) * elytres);
}

vec3 dragon(vec2 q)
{
    q = assouplir(q);
    q.y -= sin(nage - q.x * 5.0) * (0.06 + 0.08 * effort) * smoothstep(0.7, -0.2, q.x);
    float ax = q.x, ay = abs(q.y);
    float large = 0.085 * pow(smoothstep(-0.98, -0.2, ax), 0.7) * (1.0 + 0.5 * smoothstep(0.35, 0.05, abs(ax - 0.2))) + 0.008;
    float tronc = smoothstep(large, large - 0.03, ay) * step(ax, 0.72) * step(-0.98, ax);
    float tete = smoothstep(1.0, 0.75, length(vec2((ax - 0.78) / 0.18, ay / (0.13 - 0.08 * smoothstep(0.78, 0.95, ax)))));
    float cornes = membre(vec2(ax, ay), vec2(0.7, 0.07), vec2(0.56, 0.2), vec2(0.03, 0.006));
    // Les ailes s'ouvrent en planant et se replient quand il force
    float battement = 1.0 - (0.1 + 0.45 * effort) * (0.5 + 0.5 * sin(nage));
    float pointe = ax + 0.55 * ay;
    float envergure = 0.85 * battement * pow(clamp(1.0 - abs(pointe - 0.3) / 0.26, 0.0, 1.0), 1.1);
    float doigts = 0.9 + 0.1 * cos(ay * 22.0);
    float ailes = smoothstep(envergure * doigts, envergure * doigts - 0.04, ay);
    float dard = membre(vec2(ax, ay), vec2(-0.9, 0.0), vec2(-0.99, 0.07), vec2(0.03, 0.006));
    return habiller(q, max(max(tronc, tete), max(max(ailes, cornes), dard)));
}

vec3 dessiner_l_animal(int espece, vec2 q)
{
    if (espece == 0) return baleine(q);
    if (espece == 1) return raie(q);
    if (espece == 2) return poisson(q);
    if (espece == 3) return salamandre(q);
    if (espece == 4) return phenix(q);
    if (espece == 5) return serpent(q);
    if (espece == 7) return tortue(q);
    if (espece == 8) return meduse(q);
    if (espece == 9) return requin(q);
    if (espece == 10) return pieuvre(q);
    if (espece == 11) return scarabee(q);
    if (espece == 12) return dragon(q);
    return papillon(q);
}

// Ramène un point du sol dans le repère d'un dessin : centre à l'origine, tourné de `angle`, bord à la distance 1
vec2 placer(vec2 ecart, float angle, float rayon)
{
    float c = cos(angle), s = sin(angle);
    return vec2(dot(ecart, vec2(c, s)), dot(ecart, vec2(-s, c))) / rayon;
}

// Trois couronnes de pétales qui s'ouvrent, faites des mêmes points de lumière que les animaux.
// Renvoie la lumière et l'opacité : la fleur assombrit un peu les lignes qu'elle recouvre
vec4 fleur(vec2 q, float ouverture, vec3 petale)
{
    float r = length(q);
    float angle = atan(q.y, q.x);
    vec3 lumiere = vec3(0.0);
    float pleine = 0.0;
    nage = uTemps.x * 0.6;
    eclat = 0.0;
    for (int k = 0; k < 3; k++)
    {
        float rang = float(k);
        float petales = 6.0 + rang;
        float portee = ouverture * (0.92 - 0.27 * rang);
        float bord = portee * (0.5 + 0.5 * pow(abs(cos(angle * petales * 0.5 + rang * 0.9)), 0.6));
        float dedans = smoothstep(bord, bord - 0.07, r);
        // Les couronnes du centre sont plus claires et plus vives
        teinte = mix(petale, vec3(1.0, 0.95, 0.9), 0.22 * rang) * (1.0 + 0.5 * rang);
        lumiere += habiller(q, dedans);
        pleine = max(pleine, dedans);
    }
    float coeur = smoothstep(0.16, 0.04, r / (ouverture + 0.001));
    lumiere += vec3(1.0, 0.85, 0.3) * coeur * 0.9;
    return vec4(lumiere, pleine * 0.55);
}

// Au mur, la fleur est remplacée par une touffe de corail : des branches qui partent du pied et se dédoublent,
// faites des mêmes points de lumière
vec4 touffe(vec2 q, float ouverture, vec3 corail)
{
    float r = length(q);
    float tordu = atan(q.y, q.x) + 0.3 * sin(r * 7.0 + atan(q.y, q.x) * 3.0);
    float part = r / (ouverture + 0.001);
    // Chaque branche a sa propre longueur
    float longueur = 0.7 + 0.3 * fract(sin(floor(tordu * 7.0 / 3.1416 + 0.5) * 12.9898) * 43758.5453);
    float large = mix(0.5, 0.22, part);
    float grosses = smoothstep(1.0 - large, 1.0 - large + 0.12, abs(sin(tordu * 3.5))) * smoothstep(0.62, 0.5, part);
    float fines = smoothstep(1.0 - large * 0.8, 1.0 - large * 0.8 + 0.12, abs(sin(tordu * 7.0 + 0.6))) * smoothstep(0.38, 0.5, part) * smoothstep(longueur, longueur - 0.1, part);
    float dedans = max(grosses, fines) * step(0.02, ouverture);
    nage = uTemps.x * 0.6;
    eclat = 0.0;
    teinte = corail * (1.0 + 0.6 * part);
    vec3 lumiere = habiller(q, dedans);
    lumiere += corail * smoothstep(0.14, 0.03, part) * 0.8;
    return vec4(lumiere, dedans * 0.5);
}

void main()
{
    vec2 sol = vUV.st * SOL;
    vec3 lumiere = vec3(0.0);
    float opacite = 0.0;
    vec4 comptes = texelFetch(sTD2DInputs[0], ivec2(63, 0), 0);
    int nombre_faune = min(int(comptes.x + 0.5), PLACES_FAUNE);
    int nombre_fleurs = min(int(comptes.y + 0.5), PLACES_FLEURS);
    int nombre_visiteurs = min(int(comptes.z + 0.5), PLACES_VISITEURS);
    int nombre_filets = min(int(comptes.w + 0.5), PLACES_FILETS);
    int nombre_ondes = min(int(texelFetch(sTD2DInputs[0], ivec2(63, 1), 0).x + 0.5), PLACES_ONDES);

    for (int i = 0; i < nombre_faune; i++)
    {
        vec4 place = texelFetch(sTD2DInputs[0], ivec2(i, 0), 0);
        vec2 ecart = sol - place.xy;
        if (place.z <= 0.0 || dot(ecart, ecart) > place.z * place.z) continue;
        vec4 couleur = texelFetch(sTD2DInputs[0], ivec2(i, 2), 0);
        if (couleur.r + couleur.g + couleur.b < 0.003) continue;
        vec4 posture = texelFetch(sTD2DInputs[0], ivec2(i, 1), 0);
        teinte = couleur.rgb;
        nage = posture.x;
        eclat = posture.y;
        pliAvant = posture.z;
        pliArriere = posture.w;
        effort = texelFetch(sTD2DInputs[0], ivec2(i, 5), 0).x;
        // Le dessin occupe 85 % du cadre : la queue garde de la place pour se courber sans être coupée
        lumiere += dessiner_l_animal(int(couleur.a + 0.5), placer(ecart, place.w, place.z * 0.85));
    }

    for (int i = 0; i < nombre_fleurs; i++)
    {
        vec4 place = texelFetch(sTD2DInputs[0], ivec2(i, 3), 0);
        vec2 ecart = sol - place.xy;
        if (place.z <= 0.0 || dot(ecart, ecart) > place.z * place.z) continue;
        vec4 petales = texelFetch(sTD2DInputs[0], ivec2(i, 4), 0);
        vec2 q = placer(ecart, place.w, place.z);
        vec4 dessin = uTemps.z > 0.5 ? touffe(q, petales.x, petales.gba) : fleur(q, petales.x, petales.gba);
        lumiere = lumiere * (1.0 - dessin.a) + dessin.rgb;
        opacite = max(opacite, dessin.a);
    }

    // Le repère de chaque personne : un point de lumière et une onde qui s'en écarte, ajoutés sans rien cacher
    vec3 eclat_du_repere = mix(vec3(0.6, 0.95, 1.0), vec3(1.0, 0.8, 0.3), smoothstep(0.0, 1.0, uTemps.y));
    for (int i = 0; i < nombre_visiteurs; i++)
    {
        vec4 visiteur = texelFetch(sTD2DInputs[0], ivec2(i, 6), 0);
        float distance_au_repere = length(sol - visiteur.xy);
        if (visiteur.z < 0.5 || distance_au_repere > 26.0) continue;
        if (uTemps.z > 0.5)
        {
            // Au mur : la lumière qui se charge dans la main tendue. Elle grossit, s'avive et vibre jusqu'à se détacher
            float charge = clamp(visiteur.w, 0.0, 1.0);
            float rayon = 1.5 + 5.0 * charge;
            float vibre = 1.0 + 0.25 * charge * sin(uTemps.x * (8.0 + 22.0 * charge));
            float globe = exp(-distance_au_repere * distance_au_repere / (rayon * rayon * vibre));
            float age_m = fract(uTemps.x * (0.8 + 2.0 * charge) + float(i) * 0.37);
            // Des anneaux qui se resserrent vers la main : la lumière est aspirée vers elle
            float aspire = smoothstep(1.2, 0.0, abs(distance_au_repere - 22.0 * (1.0 - age_m))) * age_m * charge;
            lumiere += eclat_du_repere * (1.4 * globe * (0.3 + charge) + 0.5 * aspire);
            continue;
        }
        float coeur = exp(-distance_au_repere * distance_au_repere / 6.0);
        float anneau = smoothstep(1.6, 0.0, abs(distance_au_repere - 6.5));
        float age = fract(uTemps.x * 0.5 + float(i) * 0.37);
        float onde = smoothstep(1.8, 0.0, abs(distance_au_repere - (6.5 + 18.0 * age))) * (1.0 - age);
        lumiere += eclat_du_repere * (0.9 * coeur + 0.45 * anneau + 0.3 * onde);
    }

    // Les filets : un fil de lumière tendu entre deux personnes proches, qui frémit légèrement
    for (int i = 0; i < nombre_filets; i++)
    {
        vec4 fil = texelFetch(sTD2DInputs[0], ivec2(i, 8), 0);
        float force = texelFetch(sTD2DInputs[0], ivec2(55 + i, 1), 0).x;
        if (force < 0.01) continue;
        vec2 le_long = fil.zw - fil.xy;
        float part = clamp(dot(sol - fil.xy, le_long) / dot(le_long, le_long), 0.0, 1.0);
        vec2 travers = normalize(vec2(-le_long.y, le_long.x));
        // Le fil se creuse au milieu et ondule, comme une corde tendue entre deux mains
        float fleche = sin(part * 3.1416) * 2.5 * sin(uTemps.x * 2.3 + part * 9.0);
        float ecart_au_fil = length(sol - (fil.xy + le_long * part + travers * fleche));
        lumiere += eclat_du_repere * force * (0.9 * smoothstep(1.3, 0.0, ecart_au_fil) + 0.16 * smoothstep(7.0, 0.0, ecart_au_fil));
    }

    // Les ondes des prises : un anneau de lumière qui s'élargit sur le sol et pâlit
    for (int i = 0; i < nombre_ondes; i++)
    {
        vec4 onde = texelFetch(sTD2DInputs[0], ivec2(i, 7), 0);
        if (onde.w < 0.01) continue;
        float ecart_a_l_anneau = abs(length(sol - onde.xy) - onde.z);
        float epaisseur = 2.0 + onde.z * 0.03;
        lumiere += eclat_du_repere * onde.w * (0.6 * smoothstep(epaisseur, 0.0, ecart_a_l_anneau) + 0.12 * smoothstep(epaisseur * 6.0, 0.0, ecart_a_l_anneau));
    }

    fragColor = TDOutputSwizzle(vec4(lumiere, opacite));
}
