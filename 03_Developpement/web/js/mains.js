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
const RAYON_DU_FLOU = 4;
// Les os de la main, d'un point à l'autre, et le contour de la paume
const OS = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [5, 6], [6, 7], [7, 8], [9, 10], [10, 11], [11, 12],
    [13, 14], [14, 15], [15, 16], [0, 17], [17, 18], [18, 19], [19, 20]];
const PAUME = [0, 1, 5, 9, 13, 17];
// Le clap : les deux paumes se rejoignent après avoir été écartées (distances en largeurs de main)
const CLAP_PRES = 1.1, CLAP_LOIN = 2.2;
// La sculpture des mains : sa distance à la vitre et son épaisseur, en mètres. La part de l'image de la caméra
// qui couvre l'écran
const DEVANT = 0.3, EPAISSEUR = 0.35, MARGE = 0.85;
// Près de la caméra, une main remplit un tiers de l'image : à cette taille elle écrasait les bulles. Elle est
// rétrécie autour de sa paume, sans changer l'endroit où elle se trouve
const TAILLE_DES_MAINS = 0.35;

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

// L'état des mains et tout ce que la page en attend. recevoir() prend les points de MediaPipe (x et y de 0 à 1,
// y vers le bas, image non retournée) : il est séparé de la caméra pour pouvoir être essayé seul.
export function mains(au_clap = () => {}) {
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
        change: false, nombre: 0, claps: 0,
    };
    // Les points des mains dans l'aquarium, pour le contact avec les bulles : [x, y, rayon]
    let touches = [];
    let ecartees = false;

    // Le cadre de la caméra couvre toute la vitre, sans déformer les mains. Les mains sont sculptées près de la
    // vitre, à la profondeur des bulles : vues de l'œil, elles tombent sur les bulles qu'elles touchent. Le bord de
    // l'image de la caméra dépasse un peu de l'écran (MARGE) : pas besoin de sortir du champ pour atteindre un coin
    etat.cadrer = (salle, distance_de_l_oeil = 3.0) => {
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
            crayon.lineWidth = taille * 0.22;
            crayon.fill();
            crayon.stroke();
            crayon.lineWidth = taille * 0.2;
            crayon.beginPath();
            for (const [a, b] of OS) { crayon.moveTo(p[a][0], p[a][1]); crayon.lineTo(p[b][0], p[b][1]); }
            crayon.stroke();
        }
        const image = crayon.getImageData(0, 0, L, H).data;
        // La grille a sa ligne 0 en bas
        for (let y = 0; y < H; y++)
            for (let x = 0; x < L; x++) grille[y * L + x] = image[((H - 1 - y) * L + x) * 4 + 3] / 255;
    }

    etat.recevoir = (listes) => {
        listes = (listes || []).filter((main) => main && main.length >= 21).map((main) => {
            const px = [0, 5, 9, 13, 17].reduce((s, k) => s + main[k].x / 5, 0);
            const py = [0, 5, 9, 13, 17].reduce((s, k) => s + main[k].y / 5, 0);
            return main.map((q) => ({ x: px + (q.x - px) * TAILLE_DES_MAINS, y: py + (q.y - py) * TAILLE_DES_MAINS }));
        });
        etat.nombre = listes.length;
        etat.vu = listes.length > 0;
        dessiner(listes);
        flouter();
        for (let i = 0; i < L * H; i++) {
            const dedans = grille[i] > 0.5;
            // La présence monte vite et s'efface en une seconde : la main laisse une traînée qui se dissout
            presence[i] = dedans ? Math.min(1, presence[i] + 0.34) : presence[i] * 0.9;
            // Le relief : 0 au milieu de la main (devant), 1 à son bord (derrière)
            points[i * 4] = (1 - Math.max(0, Math.min(1, (floue[i] - 0.4) / 0.55))) * 255;
            points[i * 4 + 1] = presence[i] * 255;
            points[i * 4 + 3] = 255;
        }
        etat.change = true;
        etat.presence += ((etat.vu ? 1 : 0) - etat.presence) * 0.15;
        touches = [];
        if (!etat.vu) { ecartees = false; return; }
        const paumes = [];
        for (const main of listes) {
            const en_salle_tous = main.map(en_salle);
            const taille = Math.hypot(en_salle_tous[0][0] - en_salle_tous[9][0], en_salle_tous[0][1] - en_salle_tous[9][1]);
            for (const q of en_salle_tous) touches.push([q[0], q[1], taille * 0.2]);
            const paume = [0, 5, 9, 13, 17].reduce((s, k) => [s[0] + en_salle_tous[k][0] / 5, s[1] + en_salle_tous[k][1] / 5], [0, 0]);
            touches.push([paume[0], paume[1], taille * 0.5]);
            // Le clap se juge sur la vraie taille des mains
            paumes.push([paume[0], paume[1], taille / TAILLE_DES_MAINS]);
        }
        const mx = paumes.reduce((s, q) => s + q[0], 0) / paumes.length;
        const my = paumes.reduce((s, q) => s + q[1], 0) / paumes.length;
        etat.cx += (mx - etat.cx) * 0.35;
        etat.cy += (my - etat.cy) * 0.35;
        // La perspective suit les mains, comme elle suit la souris
        etat.oeil[0] = etat.cx * 0.4;
        etat.oeil[1] = etat.cy * 0.35;
        etat.oeil[2] = 3.0;
        if (paumes.length === 2) {
            const ecart = Math.hypot(paumes[0][0] - paumes[1][0], paumes[0][1] - paumes[1][1]) / ((paumes[0][2] + paumes[1][2]) / 2);
            if (ecart > CLAP_LOIN) ecartees = true;
            else if (ecart < CLAP_PRES && ecartees) {
                ecartees = false;
                etat.claps += 1;
                au_clap(mx, my);
            }
        }
    };

    // La bulle est-elle sous un point d'une main ?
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
    return etat;
}

export async function ouvrir(dire = () => {}, au_clap = () => {}) {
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
    const etat = mains(au_clap);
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
