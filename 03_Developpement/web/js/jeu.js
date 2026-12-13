// Les règles de « La fenêtre », portées de fe_bulles_meneur (fenetre_essai.py). Mêmes noms, mêmes réglages.
// Le jeu avance par pas fixes de 1/60 s, comme dans TouchDesigner : les durées restent comptées en images.

const hasard = (a, b) => a + Math.random() * (b - a);
const entier = (a, b) => Math.floor(hasard(a, b + 1));

export const BULLES = [];
// Les événements que le son joue puis vide (voir son.js)
export const CREVEES = [];
export const DOREES = [];
export const CHOCS = [];
export const SERIES = [];
// Les décors que les bulles dorées ouvrent l'un après l'autre, avant de revenir à l'aquarium
export const AMBIANCES = ['aquarium', 'lagon', 'abysses', 'banquise', 'aurore'];
// Le décor final (la nuit étoilée) se mérite : il s'ouvre quand on perce la bulle dorée de l'aurore
export const FINAL = AMBIANCES.length;
export const ETAT = { depuis: 0, vers: 0, passage: 1.0, eclair: 0.0, attente_doree: 60 * 15, vide: 0, final: 0, finals: 0, image: 0 };
export const CHOC = { x: 0.0, y: 0.0, age: -1.0, force: 0.0, creve: false, sons: 0 };
// L'aquarium ne laisse personne attendre : après 5 s sans bulle percée les bulles dérivent vers le visiteur,
// après 8 s la bulle dorée arrive près de lui, après 15 s une onde part de lui et une salve de bulles monte
export const CALME = { images: 0, relances: 0, percees: 0, manquees: 0 };
// La série : percer cinq bulles coup sur coup fait monter les notes et grossir les éclats
export const SERIE = { compte: 0, images: 999, reussies: 0 };
// L'accueil : à l'arrivée, les bulles forment un anneau qui tourne autour du visiteur
export const ACCUEIL = { absent: 999, images: 0, faits: 0 };

const IMAGES_DU_FINAL = 60 * 60;
const ATTENTE_DOREE = [60 * 12, 60 * 22];
const IMAGES_AVANT_RETOUR = 60 * 120;
const IMAGES_D_ACCUEIL = 100;
export const IMAGES_DE_MONTEE = 60 * 10;
const BULLES_PAR_SERIE = 5;
const IMAGES_ENTRE_DEUX = 90;
const IMAGES_AVANT_DERIVE = 60 * 5, IMAGES_AVANT_DOREE = 60 * 8, IMAGES_AVANT_SALVE = 60 * 15;

// La salle : largeur et hauteur de la vitre en mètres, et le visiteur (présence, centre, fonction de contact)
const SALLE = { l: 4.6, h: 2.9, present: false, vu: false, cx: 0, cy: 0, touche: () => false, pinces: [] };
// Les gestes des mains (webcam) : bulles attrapées, bulles soufflées
export const GESTES = { prises: 0, souffles: 0 };
const PORTEE_DE_LA_PINCE = 0.22, PORTEE_DU_SOUFFLE = 1.3;

// Sur un écran étroit (téléphone), les bulles occupent plus de largeur et sont moins nombreuses
const etendue = () => SALLE.l * (SALLE.l < 2.4 ? 0.4 : 0.32);
const nombre = () => (SALLE.l < 2.4 ? 7 : 10);
const borner = (x) => Math.max(-etendue(), Math.min(etendue(), x));

function nouvelle(bulle, en_bas = true) {
    const { h } = SALLE;
    Object.assign(bulle, {
        x: hasard(-etendue(), etendue()), y: en_bas ? -h / 2 + 0.1 : hasard(-h / 2, h / 2 - 0.4),
        z: hasard(-0.75, -0.35), r: hasard(0.07, 0.12), v: hasard(0.0016, 0.0028),
        phase: Math.random() * 6.28, eclat: 0.0, attente: 0, doree: false, serie: 0.0, accueil: false,
        tenue: 0, vx: 0, vy: 0, grace: 0,
    });
}

// Lance une onde de choc. Sans centre donné : depuis le visiteur, ou le milieu de l'aquarium
export function choc(x = null, y = null, force = 1.0, creve = true) {
    if (x === null) [x, y] = SALLE.present ? [SALLE.cx, SALLE.cy] : [0.0, 0.0];
    Object.assign(CHOC, { x, y, age: 0.0, force, creve, sons: 0 });
    if (creve) CHOCS.push(force);
}

// Le souffle d'un poing qui s'ouvre : les bulles autour sont chassées, sans être crevées
export function souffler(x, y) {
    GESTES.souffles += 1;
    for (const b of BULLES) {
        if (b.attente > 0 || b.eclat > 0 || b.tenue) continue;
        const d = Math.hypot(b.x - x, b.y - y);
        if (d > PORTEE_DU_SOUFFLE) continue;
        const force = 0.07 * (1 - d / PORTEE_DU_SOUFFLE), a = d > 0.01 ? Math.atan2(b.y - y, b.x - x) : Math.random() * 6.28;
        b.vx += Math.cos(a) * force;
        b.vy += Math.sin(a) * force;
        b.grace = 20;
    }
    choc(x, y, 0.45, false);
}

export function changer_d_ambiance(vers = null) {
    ETAT.depuis = ETAT.vers;
    ETAT.vers = vers === null ? (ETAT.vers + 1) % AMBIANCES.length : vers;
    ETAT.passage = 0.0;
    if (ETAT.vers !== FINAL) ETAT.final = 0;
}

// La vitre cède : un grand éclair, une onde de choc qui crève toutes les bulles, la nuit s'ouvre
export function ouvrir_le_final() {
    changer_d_ambiance(FINAL);
    ETAT.final = IMAGES_DU_FINAL;
    ETAT.finals += 1;
    ETAT.eclair = 2.2;
    choc(0.0, 0.0, 1.0, true);
    for (const b of BULLES) if (b.doree && b.eclat === 0) b.eclat = 0.01;
}

// La bulle la plus près de revenir devient la bulle dorée. pres_de : elle naît à côté de ce x
export function envoyer_une_doree(pres_de = null, vite = true) {
    const libres = BULLES.filter((b) => b.eclat === 0 && !b.doree);
    if (!libres.length) return;
    const b = libres.reduce((a, c) => (c.attente > a.attente ? c : a));
    nouvelle(b);
    Object.assign(b, { doree: true, r: 0.15, v: 0.0022, z: -0.4 });
    if (pres_de !== null) {
        const ecart = Math.min(0.45, etendue() * 0.6);
        b.x = borner(pres_de + (Math.random() < 0.5 ? -ecart : ecart));
        if (vite) b.v = 0.0035;
    }
}

// Une onde douce part du visiteur, et quatre bulles montent tout autour de lui, vite, à portée de main
function salve(x, y) {
    choc(x, y, 0.5, false);
    const libres = BULLES.filter((b) => !b.doree && b.eclat === 0).slice(0, 4);
    const k = Math.min(1, etendue() / 0.9);
    libres.forEach((b, rang) => {
        nouvelle(b);
        Object.assign(b, { x: borner(x + [-0.55, -0.3, 0.3, 0.55][rang] * k), y: y - 0.5 - 0.15 * (rang % 2), v: 0.004, attente: 0 });
    });
    CALME.relances += 1;
}

// Un pas de 1/60 s. salle : { l, h, present, vu, cx, cy, touche(bulle) }
export function avancer(salle) {
    Object.assign(SALLE, salle);
    ETAT.image += 1;
    const image = ETAT.image;
    while (BULLES.length < nombre()) {
        const b = {};
        nouvelle(b, false);
        BULLES.push(b);
    }
    while (BULLES.length > nombre()) BULLES.pop();
    const { h, present, cx, cy } = SALLE;
    const surface = h / 2 - 0.22;
    // La bulle dorée : une seule à la fois, de temps en temps
    if (ETAT.final > 0) {
        // Le décor final dure une minute, sans bulle dorée, puis l'aquarium revient
        ETAT.final -= 1;
        if (ETAT.final === 0) {
            // La supernova : un éclair très fort, une onde qui crève tout, et l'aquarium revient dans la lumière
            ETAT.eclair = 3.0;
            choc(0.0, 0.0, 1.0, true);
            changer_d_ambiance(0);
            ETAT.attente_doree = 60 * 20;
        }
    } else if (!BULLES.some((b) => b.doree)) {
        ETAT.attente_doree -= 1;
        if (ETAT.attente_doree <= 0) {
            envoyer_une_doree(present ? cx + hasard(-0.3, 0.3) : null, false);
            ETAT.attente_doree = entier(...ATTENTE_DOREE);
        }
    }
    // L'onde de choc avance : une seconde et quart pour traverser l'aquarium
    if (CHOC.age >= 0) {
        CHOC.age += 1 / 75;
        if (CHOC.age >= 1) CHOC.age = -1.0;
    }
    const rayon_du_choc = CHOC.age >= 0 && CHOC.creve ? CHOC.age * 4.5 : -1.0;
    // Le décor : passage en deux secondes et demie, éclair doré qui retombe, retour à l'aquarium après deux minutes
    // sans personne
    ETAT.passage = Math.min(1.0, ETAT.passage + 1 / 150);
    ETAT.eclair = ETAT.eclair > 0.001 ? ETAT.eclair * 0.95 : 0.0;
    ETAT.vide = SALLE.vu ? 0 : ETAT.vide + 1;
    if (ETAT.vide === IMAGES_AVANT_RETOUR && ETAT.vers !== 0) changer_d_ambiance(0);
    // Quelqu'un est là et ne perce rien : l'aquarium vient le chercher
    CALME.images = present ? CALME.images + 1 : 0;
    if (present && ACCUEIL.absent > 180 && ACCUEIL.images === 0) {
        ACCUEIL.images = 1;
        ACCUEIL.faits += 1;
        for (const b of BULLES) if (b.attente > 0) nouvelle(b, false);
    }
    ACCUEIL.absent = present ? 0 : ACCUEIL.absent + 1;
    if (ACCUEIL.images > 0) {
        ACCUEIL.images += 1;
        CALME.images = 0;
        const ronde = BULLES.filter((b) => !b.doree && b.eclat === 0);
        const rayon = Math.min(0.7, etendue() * 0.95);
        ronde.forEach((b, rang) => {
            const angle = (6.2832 * rang) / Math.max(1, ronde.length) + ACCUEIL.images * 0.025;
            b.x += (cx + rayon * Math.cos(angle) - b.x) * 0.07;
            b.y += (Math.min(surface - 0.15, cy + 0.3 + rayon * Math.sin(angle)) - b.y) * 0.07;
            b.accueil = true;
        });
        if (ACCUEIL.images >= IMAGES_D_ACCUEIL || !present) {
            ACCUEIL.images = 0;
            for (const b of BULLES) b.accueil = false;
            if (present) choc(cx, cy, 0.5, false);
        }
    }
    if (CALME.images === IMAGES_AVANT_DOREE && ETAT.final === 0 && !BULLES.some((b) => b.doree)) {
        envoyer_une_doree(cx);
        ETAT.attente_doree = entier(...ATTENTE_DOREE);
        CALME.relances += 1;
    }
    if (CALME.images >= IMAGES_AVANT_SALVE) {
        salve(cx, cy);
        CALME.images = IMAGES_AVANT_DERIVE;
    }
    const derive = CALME.images > IMAGES_AVANT_DERIVE;
    SERIE.images += 1;
    if (SERIE.images > IMAGES_ENTRE_DEUX) SERIE.compte = 0;
    const portee = Math.min(0.45, etendue() * 0.6);
    // Une main qui pince attrape la bulle ordinaire la plus proche de ses doigts, et la garde tant qu'elle serre
    const pinces = present ? SALLE.pinces || [] : [];
    for (const pince of pinces) {
        if (BULLES.some((b) => b.tenue === pince.id)) continue;
        let proche = null, distance = PORTEE_DE_LA_PINCE;
        for (const b of BULLES) {
            if (b.attente > 0 || b.eclat > 0 || b.doree || b.tenue) continue;
            const d = Math.hypot(b.x - pince.x, b.y - pince.y) - b.r;
            if (d < distance) { proche = b; distance = d; }
        }
        if (proche) {
            proche.tenue = pince.id;
            proche.accueil = false;
            GESTES.prises += 1;
        }
    }
    for (const b of BULLES) {
        if (b.attente > 0) {
            b.attente -= 1;
            if (b.attente === 0) nouvelle(b);
            continue;
        }
        if (b.accueil && b.eclat === 0) {
            // Pendant la ronde d'accueil, une bulle se perce quand même si on la touche
            if (!SALLE.touche(b)) continue;
        }
        if (derive && b.eclat === 0) b.x += Math.max(-0.004, Math.min(0.004, (cx - b.x) * 0.006));
        else if (present && b.doree && b.eclat === 0 && Math.abs(cx - b.x) > portee)
            // La bulle dorée suit le visiteur de loin : elle reste à portée, sans se jeter sur lui
            b.x += Math.max(-0.003, Math.min(0.003, (cx - b.x) * 0.004));
        if (b.eclat > 0) {
            // Elle éclate en une demi-seconde, puis une autre la remplace un peu plus tard
            b.eclat += 1 / 30;
            if (b.eclat >= 1) {
                b.eclat = 0.0;
                b.attente = entier(60, 200);
            }
            continue;
        }
        if (b.tenue) {
            const pince = pinces.find((q) => q.id === b.tenue);
            if (pince) {
                // Tenue entre deux doigts : elle suit la main, et on ne s'ennuie pas
                b.x += (pince.x - b.x) * 0.4;
                b.y += (Math.min(surface - b.r - 0.02, pince.y) - b.y) * 0.4;
                b.vx = pince.vx;
                b.vy = pince.vy;
                CALME.images = 0;
                continue;
            }
            // Lâchée : elle garde l'élan du geste, et la main qui s'ouvre ne la crève pas tout de suite
            b.tenue = 0;
            b.vx = Math.max(-0.06, Math.min(0.06, b.vx));
            b.vy = Math.max(-0.06, Math.min(0.06, b.vy));
            b.grace = 45;
        }
        if (b.grace > 0) b.grace -= 1;
        b.x = Math.max(-SALLE.l * 0.47, Math.min(SALLE.l * 0.47, b.x + b.vx));
        b.y = Math.max(-h / 2 + b.r, b.y + b.vy);
        b.vx *= 0.94;
        b.vy *= 0.94;
        b.y += b.v;
        b.x += Math.sin(image * 0.02 + b.phase) * 0.0008;
        if (b.y > surface - b.r) {
            // Arrivée à la surface sans être percée : elle crève toute seule, sans bruit
            b.eclat = 0.01;
            if (b.doree) {
                // Une bulle dorée manquée revient vite : on ne fait pas attendre le décor suivant
                ETAT.attente_doree = 60 * 4;
                CALME.manquees += 1;
            }
        } else if (b.grace === 0 && SALLE.touche(b)) {
            b.eclat = 0.01;
            b.accueil = false;
            CALME.images = 0;
            CALME.percees += 1;
            if (b.doree) {
                // La bulle dorée percée : un éclair, une onde douce qui part d'elle, et le décor change
                DOREES.push([b.x, b.y]);
                if (ETAT.vers === FINAL - 1) ouvrir_le_final();
                else {
                    ETAT.eclair = 1.0;
                    changer_d_ambiance();
                    choc(b.x, b.y, 0.6, false);
                }
            } else {
                SERIE.compte += 1;
                SERIE.images = 0;
                b.serie = SERIE.compte / BULLES_PAR_SERIE;
                CREVEES.push([b.x, b.y, SERIE.compte - 1]);
                if (SERIE.compte >= BULLES_PAR_SERIE) {
                    SERIE.compte = 0;
                    SERIE.reussies += 1;
                    SERIES.push([b.x, b.y]);
                    ETAT.eclair = Math.max(ETAT.eclair, 0.45);
                    choc(b.x, b.y, 0.8, false);
                    ETAT.attente_doree -= 60 * 5;
                }
            }
        } else if (!b.doree && rayon_du_choc > Math.hypot(b.x - CHOC.x, b.y - CHOC.y)) {
            // L'onde de choc crève les bulles qu'elle atteint (pas la dorée : elle se mérite). Trois sons au plus
            b.eclat = 0.01;
            if (CHOC.sons < 3) {
                CHOC.sons += 1;
                CREVEES.push([b.x, b.y]);
            }
        }
    }
}

// Ce que le shader lit : les bulles, le décor, l'onde, les repères
export function uniformes() {
    const bulles = new Float32Array(64), etats = new Float32Array(64);
    BULLES.slice(0, 16).forEach((b, k) => {
        if (b.attente > 0) return;
        bulles.set([b.x, b.y, b.z, b.r], k * 4);
        etats.set([b.eclat, 1.0, b.doree ? 1.0 : 0.0, b.eclat > 0 ? b.serie : 0.0], k * 4);
    });
    const avant = Math.min(ETAT.depuis, FINAL - 1), apres = Math.min(ETAT.vers, FINAL - 1);
    return {
        bulles, etats,
        ambiance: [ETAT.depuis, ETAT.vers, ETAT.passage, ETAT.eclair],
        choc: [CHOC.x, CHOC.y, CHOC.age, CHOC.force],
        final: [avant + (apres - avant) * ETAT.passage, ETAT.vers === FINAL ? 1.0 : 0.0,
            ETAT.final > 0 ? Math.max(0.0, 1.0 - ETAT.final / IMAGES_DE_MONTEE) : 0.0, 0.0],
    };
}
