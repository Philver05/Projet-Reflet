// Le corps vu par la webcam, à la place de la Kinect. Chargé seulement quand le visiteur le demande.
// MediaPipe détoure la personne dans le navigateur : l'image de la caméra ne quitte pas l'appareil.
// Une webcam ne mesure pas la profondeur : le relief de la sculpture vient d'un flou de la silhouette (le milieu
// du corps est devant, ses bords reculent).

const VERSION = '1.4.0';
const BIBLIOTHEQUE = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VERSION}`;
const MODELE = 'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite';
// La grille de travail : la silhouette y est rangée en miroir, la ligne 0 en bas
const L = 128, H = 96;
const RAYON_DU_FLOU = 7;

export async function detoureur(mode = 'VIDEO') {
    const { FilesetResolver, ImageSegmenter } = await import(`${BIBLIOTHEQUE}/vision_bundle.mjs`);
    const fichiers = await FilesetResolver.forVisionTasks(`${BIBLIOTHEQUE}/wasm`);
    const options = (delegate) => ({
        baseOptions: { modelAssetPath: MODELE, delegate },
        runningMode: mode, outputConfidenceMasks: true, outputCategoryMask: false,
    });
    try {
        return await ImageSegmenter.createFromOptions(fichiers, options('GPU'));
    } catch (erreur) {
        return ImageSegmenter.createFromOptions(fichiers, options('CPU'));
    }
}

// Range le masque de MediaPipe (personne proche de 1) dans la grille, en miroir et la tête en haut de la grille
export function ranger(resultat, grille) {
    const masque = resultat.confidenceMasks && resultat.confidenceMasks[0];
    if (!masque) return false;
    const donnees = masque.getAsFloat32Array(), l = masque.width, h = masque.height;
    for (let y = 0; y < H; y++) {
        const ligne = Math.min(h - 1, Math.floor((1 - (y + 0.5) / H) * h)) * l;
        for (let x = 0; x < L; x++)
            grille[y * L + x] = donnees[ligne + Math.min(l - 1, Math.floor((1 - (x + 0.5) / L) * l))];
    }
    masque.close();
    return true;
}

export async function ouvrir(dire = () => {}) {
    const flux = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
    const video = document.createElement('video');
    video.playsInline = true;
    video.muted = true;
    video.srcObject = flux;
    let outil;
    try {
        await video.play();
        dire('Préparation du détourage.');
        outil = await detoureur('VIDEO');
    } catch (erreur) {
        flux.getTracks().forEach((piste) => piste.stop());
        throw erreur;
    }

    const grille = new Float32Array(L * H), floue = new Float32Array(L * H), tampon = new Float32Array(L * H);
    const presence = new Float32Array(L * H);
    // Depuis combien d'images chaque point est couvert par le corps (0 : libre)
    const duree = new Uint16Array(L * H);
    const points = new Uint8Array(L * H * 4);
    const corps = {
        actif: true, vu: false, presence: 0, cx: 0, cy: 0, oeil: [0, 0, 3], proportion: 4 / 3,
        perdu: 999, dernier: -1, change: false,
    };

    // Flou en deux passes (lignes puis colonnes), par somme glissante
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

    function analyser(salle_h) {
        flouter();
        let aire = 0, sx = 0, sy = 0, haut = -1;
        for (let y = 0; y < H; y++) {
            let dans_la_ligne = 0;
            for (let x = 0; x < L; x++) {
                const i = y * L + x, dedans = grille[i] > 0.5;
                if (dedans) { aire += 1; sx += x; sy += y; dans_la_ligne += 1; }
                duree[i] = dedans ? Math.min(60000, duree[i] + 1) : 0;
                // La présence monte vite et s'efface en quelques secondes : la sculpture se dissout dans l'eau
                presence[i] = dedans ? Math.min(1, presence[i] + 0.15) : presence[i] * 0.94;
                // Le relief : 0 au milieu du corps (devant), 1 à son bord (derrière)
                const relief = 1 - Math.max(0, Math.min(1, (floue[i] - 0.45) / 0.5));
                points[i * 4] = relief * 255;
                points[i * 4 + 1] = presence[i] * 255;
                points[i * 4 + 3] = 255;
            }
            if (dans_la_ligne >= 3) haut = y;
        }
        corps.change = true;
        corps.vu = aire > L * H * 0.02;
        corps.perdu = corps.vu ? 0 : corps.perdu + 1;
        corps.presence += ((corps.vu ? 1 : 0) - corps.presence) * 0.1;
        if (!corps.vu) return;
        // Le centre du corps dans l'aquarium : mêmes proportions que la sculpture dans le shader
        const largeur = salle_h * 0.92 * corps.proportion, hauteur = salle_h * 0.92;
        const u = sx / aire / L, v = sy / aire / H;
        corps.cx += ((u - 0.5) * largeur - corps.cx) * 0.2;
        corps.cy += ((v - 0.5) * hauteur - 0.15 - corps.cy) * 0.2;
        // La tête : le haut de la silhouette. Elle déplace l'œil, donc la perspective de l'aquarium
        let tx = 0, nt = 0;
        for (let y = Math.max(0, haut - 5); y <= haut; y++)
            for (let x = 0; x < L; x++) if (grille[y * L + x] > 0.5) { tx += x; nt += 1; }
        if (nt > 0) {
            corps.oeil[0] = (tx / nt / L - 0.5) * 3.4;
            corps.oeil[1] = (haut / H - 0.75) * 1.6;
            corps.oeil[2] = 3.0;
        }
    }

    // La bulle est-elle touchée ? Même correspondance que la sculpture dans le shader. Devant un ordinateur, le buste
    // occupe le milieu de l'image sans bouger : seule une partie du corps qui vient d'arriver sur la bulle la perce
    // (une main, un bras, la tête qui se penche). Une bulle qui monte derrière un corps immobile passe son chemin
    const IMAGES_D_ARRIVEE = 12;
    corps.touche = (bulle, salle) => {
        if (!corps.vu) return false;
        const largeur = salle.h * 0.92 * corps.proportion, hauteur = salle.h * 0.92;
        for (const [dx, dy] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) {
            const u = (bulle.x + dx * bulle.r * 0.7) / largeur + 0.5;
            const v = (bulle.y + dy * bulle.r * 0.7 + 0.15) / hauteur + 0.5;
            if (u >= 0 && u < 1 && v >= 0 && v < 1 && duree[Math.floor(v * H) * L + Math.floor(u * L)] > 0
                && duree[Math.floor(v * H) * L + Math.floor(u * L)] <= IMAGES_D_ARRIVEE) return true;
        }
        return false;
    };

    // Appelé à chaque image : détoure la dernière image de la caméra, puis envoie la silhouette au shader
    corps.televerser = (gl, texture) => {
        if (!corps.actif) return;
        if (video.readyState >= 2 && video.currentTime !== corps.dernier) {
            corps.dernier = video.currentTime;
            if (video.videoWidth) corps.proportion = video.videoWidth / video.videoHeight;
            try {
                const resultat = outil.segmentForVideo(video, performance.now());
                if (ranger(resultat, grille)) analyser(corps.salle_h || 2.9);
            } catch (erreur) {
                console.warn(erreur);
            }
        }
        if (!corps.change) return;
        corps.change = false;
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, L, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, points);
    };

    corps.arreter = () => {
        corps.actif = false;
        corps.vu = false;
        flux.getTracks().forEach((piste) => piste.stop());
        outil.close();
    };
    return corps;
}
