// Les mains vues par la webcam, à la place de la Kinect. Chargé seulement quand le visiteur le demande.
// MediaPipe suit 21 points par main, dans le navigateur : l'image de la caméra ne quitte pas l'appareil.
// Les mains sont redessinées dans une petite image, que le shader sculpte en lignes de lumière comme le corps
// au mur. Une webcam ne mesure pas la profondeur : le relief vient d'un flou du dessin (le milieu de la main et
// des doigts est devant, leurs bords reculent).

const VERSION = '1.4.0';
const BIBLIOTHEQUE = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VERSION}`;
const MODELE = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task';
// La grille du dessin : en miroir, la ligne 0 en bas
const L = 384, H = 288;
const RAYON_DU_FLOU = 3;
// Les os de la main, d'un point à l'autre, avec leur épaisseur (en longueurs de paume) : les doigts s'affinent
const OS = [[0, 1, 0.2], [1, 2, 0.18], [2, 3, 0.15], [3, 4, 0.13],
    [5, 6, 0.16], [6, 7, 0.13], [7, 8, 0.11], [9, 10, 0.16], [10, 11, 0.13], [11, 12, 0.11],
    [13, 14, 0.15], [14, 15, 0.12], [15, 16, 0.1], [17, 18, 0.13], [18, 19, 0.11], [19, 20, 0.09]];
const PAUME = [0, 1, 5, 9, 13, 17];
const BOUTS = [4, 8, 12, 16, 20];
// Le clap : les deux paumes se rejoignent après avoir été écartées (distances en longueurs de paume)
const CLAP_PRES = 1.1, CLAP_LOIN = 2.2;
// La sculpture des mains : sa distance à la vitre et son épaisseur, en mètres. La part de l'image de la caméra
// qui couvre l'écran
const DEVANT = 0.3, EPAISSEUR = 0.35, MARGE = 0.85;
// Près de la caméra, une main remplit un tiers de l'image : à cette taille elle écrasait les bulles. Elle est
// rétrécie autour de sa paume, sans changer l'endroit où elle se trouve
const TAILLE_DES_MAINS = 0.35;
// Une main que la caméra perd reste en place quelques images avant de s'effacer : elle ne clignote pas
const IMAGES_DE_MAINTIEN = 8;
// Les gestes, en longueurs de paume. Pincer : le pouce et l'index se touchent. Le poing : les bouts des doigts
// reviennent près du poignet
const PINCE_FERMEE = 0.45, PINCE_OUVERTE = 0.7, POING_FERME = 1.2, POING_OUVERT = 1.65;
// En dessous de cet écart entre le pouce et l'index, la main s'apprête à pincer : elle ne perce déjà plus, pour
// qu'on puisse fermer les doigts sur une bulle sans la crever
const PINCE_PROCHE = 0.85;

export async function suiveur(mode = 'VIDEO') {
    const { FilesetResolver, HandLandmarker } = await import(`${BIBLIOTHEQUE}/vision_bundle.mjs`);
    const fichiers = await FilesetResolver.forVisionTasks(`${BIBLIOTHEQUE}/wasm`);
    const options = (delegate) => ({
        baseOptions: { modelAssetPath: MODELE, delegate },
        runningMode: mode, numHands: 2,
    });
    try {
        return await HandLandmarker.createFromOptions(fichiers, options('GPU'));
    } catch (erreur) {
        return HandLandmarker.createFromOptions(fichiers, options('CPU'));
    }
}

const ecart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const milieu = (main, lesquels) => lesquels.reduce((s, k) => ({ x: s.x + main[k].x / lesquels.length, y: s.y + main[k].y / lesquels.length }), { x: 0, y: 0 });

// L'état des mains et tout ce que la page en attend. recevoir() prend les points de MediaPipe (x et y de 0 à 1,
// y vers le bas, image non retournée) : il est séparé de la caméra pour pouvoir être essayé seul.
// au_clap(x, y) et au_souffle(x, y) sont appelés quand le geste est fait, à l'endroit du geste dans l'aquarium.
export function mains(au_clap = () => {}, au_souffle = () => {}) {
    const dessin = document.createElement('canvas');
    dessin.width = L;
    dessin.height = H;
    const crayon = dessin.getContext('2d', { willReadFrequently: true });
    const grille = new Float32Array(L * H), floue = new Float32Array(L * H), tampon = new Float32Array(L * H);
    const presence = new Float32Array(L * H);
    const points = new Uint8Array(L * H * 4);
    const etat = {
        actif: true, vu: false, presence: 0, cx: 0, cy: 0, oeil: [0, 0, 3], proportion: 4 / 3,
        // Le cadre de la caméra dans l'aquarium : largeur, hauteur, distance à la vitre, épaisseur de la sculpture
        cadre: [5.2, 3.9, DEVANT, EPAISSEUR],
        // Les dix bouts de doigts pour le shader : x, y dans l'aquarium, éclat, inutilisé
        doigts: new Float32Array(40),
        // Les mains qui pincent : { id, x, y, vx, vy } dans l'aquarium
        pinces: [],
        // Les mains suivies, lissées, telles que la caméra les voit (pour la vignette du guide)
        pistes: [],
        change: false, nombre: 0, claps: 0, souffles: 0, hors: false, absent: 0,
    };
    // Les points des mains dans l'aquarium, pour le contact avec les bulles : [x, y, rayon]
    let touches = [];
    let ecartees = false, prochaine = 1;

    // Le cadre de la caméra couvre toute la vitre, sans déformer les mains. Les mains sont sculptées près de la
    // vitre, à la profondeur des bulles : vues de l'œil, elles tombent sur les bulles qu'elles touchent. Le bord de
    // l'image de la caméra dépasse un peu de l'écran (MARGE) : pas besoin de sortir du champ pour atteindre un coin
    let salle_l = 4.6, salle_h = 2.9;
    etat.cadrer = (salle, distance_de_l_oeil = 3.0) => {
        salle_l = salle.l;
        salle_h = salle.h;
        const recul = (distance_de_l_oeil + DEVANT + EPAISSEUR * 0.5) / distance_de_l_oeil;
        const hauteur = Math.max(salle.h, salle.l / etat.proportion) * recul / MARGE;
        etat.cadre[0] = hauteur * etat.proportion;
        etat.cadre[1] = hauteur;
    };
    // De l'image de la caméra à l'aquarium : même correspondance que la sculpture dans le shader, en miroir
    const en_salle = (p) => [(0.5 - p.x) * etat.cadre[0], (0.5 - p.y) * etat.cadre[1]];

    function flouter() {
        const r = RAYON_DU_FLOU, n = 2 * r + 1;
        for (let y = 0; y < H; y++) {
            let somme = 0;
            for (let x = -r; x <= r; x++) somme += grille[y * L + Math.max(0, Math.min(L - 1, x))];
            for (let x = 0; x < L; x++) {
                tampon[y * L + x] = somme / n;
                somme += grille[y * L + Math.min(L - 1, x + r + 1)] - grille[y * L + Math.max(0, x - r)];
            }
        }
        for (let x = 0; x < L; x++) {
            let somme = 0;
            for (let y = -r; y <= r; y++) somme += tampon[Math.max(0, Math.min(H - 1, y)) * L + x];
            for (let y = 0; y < H; y++) {
                floue[y * L + x] = somme / n;
                somme += tampon[Math.min(H - 1, y + r + 1) * L + x] - tampon[Math.max(0, y - r) * L + x];
            }
        }
    }

    function dessiner(listes) {
        crayon.setTransform(1, 0, 0, 1, 0, 0);
        crayon.clearRect(0, 0, L, H);
        crayon.fillStyle = crayon.strokeStyle = '#fff';
        crayon.lineCap = crayon.lineJoin = 'round';
        for (const main of listes) {
            // En miroir, comme devant une glace
            const p = main.map((q) => [(1 - q.x) * L, q.y * H]);
            const taille = Math.hypot(p[0][0] - p[9][0], p[0][1] - p[9][1]);
            crayon.beginPath();
            PAUME.forEach((k, i) => (i ? crayon.lineTo(p[k][0], p[k][1]) : crayon.moveTo(p[k][0], p[k][1])));
            crayon.closePath();
            crayon.lineWidth = taille * 0.2;
            crayon.fill();
            crayon.stroke();
            for (const [a, b, epaisseur] of OS) {
                crayon.lineWidth = Math.max(1.6, taille * epaisseur);
                crayon.beginPath();
                crayon.moveTo(p[a][0], p[a][1]);
                crayon.lineTo(p[b][0], p[b][1]);
                crayon.stroke();
            }
        }
        const image = crayon.getImageData(0, 0, L, H).data;
        // La grille a sa ligne 0 en bas
        for (let y = 0; y < H; y++)
            for (let x = 0; x < L; x++) grille[y * L + x] = image[((H - 1 - y) * L + x) * 4 + 3] / 255;
    }

    // Chaque main vue est rattachée à la main suivie la plus proche, puis lissée : un point qui bouge peu est
    // retenu (il ne tremble plus), un point qui bouge vite suit sans retard
    function suivre(vues) {
        const libres = new Set(etat.pistes);
        for (const vue of vues) {
            const paume = milieu(vue, [0, 5, 9, 13, 17]);
            let proche = null, distance = 0.3;
            for (const piste of libres) {
                const d = ecart(paume, piste.paume);
                if (d < distance) { proche = piste; distance = d; }
            }
            if (!proche) {
                etat.pistes.push({
                    id: prochaine++, points: vue.map((q) => ({ x: q.x, y: q.y })), paume, perdue: 0, age: 0,
                    pince: false, poing: false, souffle: false,
                });
                continue;
            }
            libres.delete(proche);
            const taille = Math.max(0.02, ecart(vue[0], vue[9]));
            proche.points.forEach((q, k) => {
                const part = Math.max(0.3, Math.min(0.95, 0.3 + ecart(q, vue[k]) / taille * 2.5));
                q.x += (vue[k].x - q.x) * part;
                q.y += (vue[k].y - q.y) * part;
            });
            proche.paume = milieu(proche.points, [0, 5, 9, 13, 17]);
            proche.perdue = 0;
            proche.age += 1;
        }
        for (const piste of libres) piste.perdue += 1;
        etat.pistes = etat.pistes.filter((piste) => piste.perdue <= IMAGES_DE_MAINTIEN);
    }

    function lire_les_gestes(piste) {
        const p = piste.points, taille = Math.max(0.02, ecart(p[0], p[9]));
        const repli = [8, 12, 16, 20].reduce((s, k) => s + ecart(p[k], p[0]) / 4, 0) / taille;
        const etait_poing = piste.poing;
        piste.poing = piste.poing ? repli < POING_OUVERT : repli < POING_FERME;
        // Le poing qui s'ouvre souffle les bulles autour de lui
        piste.souffle = etait_poing && !piste.poing && piste.age > 10;
        const serre = ecart(p[4], p[8]) / taille;
        piste.pince = !piste.poing && (piste.pince ? serre < PINCE_OUVERTE : serre < PINCE_FERMEE);
        piste.presque = serre < PINCE_PROCHE;
    }

    etat.recevoir = (vues) => {
        suivre((vues || []).filter((main) => main && main.length >= 21));
        const presentes = etat.pistes;
        etat.nombre = presentes.length;
        etat.vu = presentes.length > 0;
        etat.absent = etat.vu ? 0 : etat.absent + 1;
        // Les mains rétrécies autour de leur paume : ce sont elles qu'on dessine et qui touchent
        const petites = presentes.map((piste) => piste.points.map((q) => ({
            x: piste.paume.x + (q.x - piste.paume.x) * TAILLE_DES_MAINS, y: piste.paume.y + (q.y - piste.paume.y) * TAILLE_DES_MAINS,
        })));
        dessiner(petites);
        flouter();
        for (let i = 0; i < L * H; i++) {
            const dedans = grille[i] > 0.5;
            // La présence monte vite et s'efface en une seconde : la main laisse une traînée qui se dissout
            presence[i] = dedans ? Math.min(1, presence[i] + 0.4) : presence[i] * 0.93;
            // Le relief : 0 au milieu de la main (devant), 1 à son bord (derrière)
            points[i * 4] = (1 - Math.max(0, Math.min(1, (floue[i] - 0.35) / 0.55))) * 255;
            points[i * 4 + 1] = presence[i] * 255;
            points[i * 4 + 3] = 255;
        }
        etat.change = true;
        etat.presence += ((etat.vu ? 1 : 0) - etat.presence) * 0.15;
        touches = [];
        etat.doigts.fill(0);
        const anciennes = etat.pinces;
        etat.pinces = [];
        etat.hors = false;
        if (!etat.vu) { ecartees = false; return; }
        const paumes = [];
        presentes.forEach((piste, n) => {
            lire_les_gestes(piste);
            const dans_la_salle = petites[n].map(en_salle);
            const taille = Math.hypot(dans_la_salle[0][0] - dans_la_salle[9][0], dans_la_salle[0][1] - dans_la_salle[9][1]);
            const paume = en_salle(piste.paume);
            const visible = 1 - piste.perdue / (IMAGES_DE_MAINTIEN + 1);
            if (Math.abs(paume[0]) > salle_l * 0.5 || Math.abs(paume[1]) > salle_h * 0.5) etat.hors = true;
            if (n < 2) BOUTS.forEach((k, i) => etat.doigts.set([dans_la_salle[k][0], dans_la_salle[k][1], visible * (piste.pince && i < 2 ? 2.2 : 1), 0], (n * 5 + i) * 4));
            if (piste.pince) {
                // Une main qui pince ne perce pas : elle attrape
                const x = (dans_la_salle[4][0] + dans_la_salle[8][0]) / 2, y = (dans_la_salle[4][1] + dans_la_salle[8][1]) / 2;
                const avant = anciennes.find((q) => q.id === piste.id);
                etat.pinces.push({ id: piste.id, x, y, vx: avant ? x - avant.x : 0, vy: avant ? y - avant.y : 0 });
            } else if (!piste.poing && !piste.presque) {
                for (const q of dans_la_salle) touches.push([q[0], q[1], taille * 0.2]);
                touches.push([paume[0], paume[1], taille * 0.5]);
            }
            if (piste.souffle) {
                etat.souffles += 1;
                au_souffle(paume[0], paume[1]);
            }
            // Le clap se juge sur la vraie taille des mains
            paumes.push([paume[0], paume[1], taille / TAILLE_DES_MAINS]);
        });
        const mx = paumes.reduce((s, q) => s + q[0], 0) / paumes.length;
        const my = paumes.reduce((s, q) => s + q[1], 0) / paumes.length;
        etat.cx += (mx - etat.cx) * 0.35;
        etat.cy += (my - etat.cy) * 0.35;
        // La perspective suit les mains, en douceur
        etat.oeil[0] = etat.cx * 0.4;
        etat.oeil[1] = etat.cy * 0.35;
        etat.oeil[2] = 3.0;
        if (paumes.length === 2) {
            const entre = Math.hypot(paumes[0][0] - paumes[1][0], paumes[0][1] - paumes[1][1]) / ((paumes[0][2] + paumes[1][2]) / 2);
            if (entre > CLAP_LOIN) ecartees = true;
            else if (entre < CLAP_PRES && ecartees) {
                ecartees = false;
                etat.claps += 1;
                au_clap(mx, my);
            }
        }
    };

    // La bulle est-elle sous un point d'une main ouverte ?
    etat.touche = (bulle) => {
        for (const [x, y, r] of touches) if (Math.hypot(bulle.x - x, bulle.y - y) < bulle.r + r) return true;
        return false;
    };

    etat.envoyer = (gl, texture) => {
        if (!etat.change) return;
        etat.change = false;
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, L, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, points);
    };

    // La vignette du guide : le champ de la caméra, la part qui tombe dans l'écran, et les mains en traits.
    // Aucune image de la caméra n'y est montrée
    etat.guider = (toile) => {
        const c = toile.getContext('2d'), l = toile.width, h = toile.height;
        c.clearRect(0, 0, l, h);
        c.lineWidth = Math.max(1, l / 90);
        c.lineCap = 'round';
        c.strokeStyle = 'rgba(191, 243, 255, 0.28)';
        c.strokeRect(1, 1, l - 2, h - 2);
        const zl = Math.min(1, salle_l / etat.cadre[0]) * l, zh = Math.min(1, salle_h / etat.cadre[1]) * h;
        c.strokeStyle = etat.hors ? 'rgba(255, 214, 130, 0.95)' : 'rgba(191, 243, 255, 0.75)';
        c.strokeRect((l - zl) / 2, (h - zh) / 2, zl, zh);
        for (const piste of etat.pistes) {
            const p = piste.points.map((q) => [(1 - q.x) * l, q.y * h]);
            c.globalAlpha = 1 - piste.perdue / (IMAGES_DE_MAINTIEN + 1);
            c.strokeStyle = piste.pince ? '#ffd682' : '#e8f7fa';
            c.beginPath();
            for (const [a, b] of OS) { c.moveTo(p[a][0], p[a][1]); c.lineTo(p[b][0], p[b][1]); }
            for (const [a, b] of [[5, 9], [9, 13], [13, 17], [0, 5], [0, 17]]) { c.moveTo(p[a][0], p[a][1]); c.lineTo(p[b][0], p[b][1]); }
            c.stroke();
        }
        c.globalAlpha = 1;
    };
    return etat;
}

export async function ouvrir(dire = () => {}, au_clap = () => {}, au_souffle = () => {}) {
    const flux = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
    const video = document.createElement('video');
    video.playsInline = true;
    video.muted = true;
    video.srcObject = flux;
    let outil;
    try {
        await video.play();
        dire('Préparation du suivi des mains.');
        outil = await suiveur('VIDEO');
    } catch (erreur) {
        flux.getTracks().forEach((piste) => piste.stop());
        throw erreur;
    }
    const etat = mains(au_clap, au_souffle);
    let dernier = -1;

    // Appelé à chaque image : suit les mains sur la dernière image de la caméra, puis envoie le dessin au shader
    etat.televerser = (gl, texture) => {
        if (!etat.actif) return;
        if (video.readyState >= 2 && video.currentTime !== dernier) {
            dernier = video.currentTime;
            if (video.videoWidth) etat.proportion = video.videoWidth / video.videoHeight;
            try {
                etat.recevoir(outil.detectForVideo(video, performance.now()).landmarks);
            } catch (erreur) {
                console.warn(erreur);
            }
        }
        etat.envoyer(gl, texture);
    };

    etat.arreter = () => {
        etat.actif = false;
        etat.vu = false;
        flux.getTracks().forEach((piste) => piste.stop());
        outil.close();
    };
    return etat;
}
