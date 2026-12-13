// « La fenêtre » dans le navigateur : la toile WebGL, la boucle, la main (souris ou doigt) et l'écran d'entrée.

import { SOMMET, fragment } from './shader.js?v=7';
import * as jeu from './jeu.js';
import * as son from './son.js';

const toile = document.getElementById('vitre');
const racine = document.documentElement;
const gl = toile.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });

// La vitre mesure toujours 2,9 m de haut, comme au mur. Sa largeur suit la forme de l'écran
const HAUTEUR = 2.9, PROFONDEUR = 3.0;
const SALLE = { l: 4.6, h: HAUTEUR };
const tactile = window.matchMedia('(pointer: coarse)').matches;
const ETAT = {
    entre: false, panneau: true, temps: 0, avant: 0, reste: 0,
    echelle: 2, plafond: 1, rapides: 0, durees: [], gel: 0, essai: null,
    qualite: tactile || Math.min(window.innerWidth, window.innerHeight) < 500 ? 'legere' : 'pleine',
};
// La main sur la vitre, en mètres. avant : où elle était à l'image précédente (pour percer en balayant vite)
const MAIN = { x: 0, y: 0, ax: 0, ay: 0, dessus: false, appui: false, vue: -1e9, eclat: 0, cx: 0, cy: 0 };
const OEIL = [0, 0, 3], VITESSE = [0, 0, 0], CIBLE = [0, 0, 3];
// Les mains vues par la webcam, quand le visiteur le demande (mains.js, chargé à ce moment-là seulement)
let corps = null;
const INDICE = { texte: '', etape: 0, gestes: 0 };
const guide = document.getElementById('guide');

if (!gl) {
    racine.classList.add('sans-webgl');
} else {
    demarrer();
}

function compiler(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    return shader;
}

function programme(qualite) {
    const p = gl.createProgram();
    gl.attachShader(p, compiler(gl.VERTEX_SHADER, SOMMET));
    gl.attachShader(p, compiler(gl.FRAGMENT_SHADER, fragment(qualite)));
    gl.bindAttribLocation(p, 0, 'aPosition');
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const lieux = {};
    for (const nom of ['uTemps', 'uOeil', 'uBoite', 'uCorps', 'uAmbiance', 'uChoc', 'uFinal', 'uBulles', 'uEtats', 'uSilhouette', 'uMain', 'uCadre', 'uDoigts'])
        lieux[nom] = gl.getUniformLocation(p, nom);
    return { p, lieux };
}

function demarrer() {
    let prog;
    try {
        prog = programme(ETAT.qualite);
    } catch (erreur) {
        console.error(erreur);
        racine.classList.add('sans-webgl');
        return;
    }
    // Un seul triangle qui couvre l'écran
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    // La silhouette : vide tant que la webcam n'est pas demandée
    const silhouette = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, silhouette);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    for (const [nom, valeur] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
        [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]])
        gl.texParameteri(gl.TEXTURE_2D, nom, valeur);

    function mesurer() {
        const largeur = window.innerWidth, hauteur = window.innerHeight;
        SALLE.l = Math.max(1.2, Math.min(7.5, HAUTEUR * largeur / hauteur));
        // Jamais plus de points que l'écran n'en a, et pas plus d'environ 700 000 au départ : le shader est lourd
        ETAT.plafond = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(1600000 / (largeur * hauteur)));
        ETAT.echelle = Math.min(ETAT.echelle, ETAT.plafond, Math.sqrt(700000 / (largeur * hauteur)));
        tailler();
    }
    function tailler() {
        toile.width = Math.max(160, Math.round(window.innerWidth * ETAT.echelle));
        toile.height = Math.max(120, Math.round(window.innerHeight * ETAT.echelle));
        gl.viewport(0, 0, toile.width, toile.height);
    }
    window.addEventListener('resize', mesurer);
    mesurer();

    // La cadence : si l'image tarde, on calcule en plus petit ; si elle tient, on remonte doucement.
    // Quand réduire ne change rien, ce n'est pas le shader qui limite (écran à 30 images par seconde, onglet ralenti
    // par le navigateur) : on revient à la taille d'avant et on n'y touche plus pendant un moment
    function regler(duree) {
        ETAT.durees.push(duree);
        if (ETAT.durees.length < 40) return;
        const moyenne = ETAT.durees.reduce((a, b) => a + b, 0) / ETAT.durees.length;
        ETAT.durees.length = 0;
        ETAT.cadence = 1000 / moyenne;
        if (ETAT.gel > 0) { ETAT.gel -= 1; return; }
        if (ETAT.essai) {
            const { echelle, moyenne: avant } = ETAT.essai;
            ETAT.essai = null;
            if (moyenne > avant * 0.9) {
                ETAT.echelle = echelle;
                ETAT.gel = 25;
                tailler();
                return;
            }
            ETAT.plafond = Math.max(0.3, echelle * 0.97);
        }
        if (moyenne > 21 && ETAT.echelle > 0.3) {
            ETAT.essai = { echelle: ETAT.echelle, moyenne };
            ETAT.echelle = Math.max(0.3, ETAT.echelle * 0.8);
            ETAT.rapides = 0;
            tailler();
        } else if (moyenne < 17.5 && ETAT.echelle < ETAT.plafond - 0.01) {
            ETAT.rapides += 1;
            if (ETAT.rapides >= 4) {
                ETAT.echelle = Math.min(ETAT.plafond, ETAT.echelle * 1.08);
                ETAT.rapides = 0;
                tailler();
            }
        }
    }

    function pas(maintenant) {
        // L'œil : il suit la souris ou le doigt, ou les mains vues par la webcam. Sans personne, il se promène lentement
        const t = ETAT.temps;
        if (corps && corps.vu) {
            [CIBLE[0], CIBLE[1], CIBLE[2]] = corps.oeil;
        } else if (ETAT.entre && maintenant - MAIN.vue < 3000 && !corps) {
            CIBLE[0] = MAIN.x / SALLE.l * Math.max(SALLE.l, 3.2) * 0.7;
            CIBLE[1] = MAIN.y * 0.55;
            CIBLE[2] = 3.0;
        } else {
            CIBLE[0] = 0.9 * Math.sin(t * 0.21);
            CIBLE[1] = 0.1 + 0.3 * Math.sin(t * 0.13);
            CIBLE[2] = 3.0;
        }
        // Un ressort amorti : l'œil ne saute jamais
        for (let i = 0; i < 3; i++) {
            VITESSE[i] += (CIBLE[i] - OEIL[i]) * 0.012 - VITESSE[i] * 0.2;
            OEIL[i] += VITESSE[i];
        }
        const present = ETAT.entre && !ETAT.panneau && !document.hidden;
        const main_active = present && !corps && (tactile ? MAIN.appui : MAIN.dessus);
        MAIN.eclat += ((main_active ? 1 : 0) - MAIN.eclat) * 0.12;
        MAIN.cx += (MAIN.x - MAIN.cx) * 0.2;
        MAIN.cy += (MAIN.y - MAIN.cy) * 0.2;
        const au_corps = corps && corps.actif;
        jeu.avancer({
            l: SALLE.l, h: SALLE.h, present: au_corps ? corps.vu && present : present,
            vu: au_corps ? corps.vu : maintenant - MAIN.vue < 1000,
            cx: au_corps ? corps.cx : MAIN.cx, cy: au_corps ? corps.cy : MAIN.cy,
            touche: au_corps ? (b) => present && corps.touche(b, SALLE) : (b) => main_active && sous_la_main(b),
            pinces: au_corps ? corps.pinces : [],
        });
        son.suivre(present);
        suivre_les_indices();
    }

    // La bulle est-elle sous la main ? Elle est derrière la vitre : on la ramène d'abord là où l'œil la voit
    function sous_la_main(b) {
        const s = OEIL[2] / (OEIL[2] - b.z);
        const bx = OEIL[0] + (b.x - OEIL[0]) * s, by = OEIL[1] + (b.y - OEIL[1]) * s;
        // Distance au trajet de la main depuis l'image précédente : un balayage rapide ne saute pas la bulle
        const dx = MAIN.x - MAIN.ax, dy = MAIN.y - MAIN.ay;
        const longueur = dx * dx + dy * dy;
        const k = longueur > 0 ? Math.max(0, Math.min(1, ((bx - MAIN.ax) * dx + (by - MAIN.ay) * dy) / longueur)) : 0;
        return Math.hypot(bx - (MAIN.ax + dx * k), by - (MAIN.ay + dy * k)) < b.r * s + (tactile ? 0.05 : 0.02);
    }

    function image(maintenant) {
        requestAnimationFrame(image);
        const ecart = Math.min(100, maintenant - (ETAT.avant || maintenant));
        ETAT.avant = maintenant;
        if (document.hidden) return;
        if (ecart > 0) regler(ecart);
        ETAT.temps = (ETAT.temps + ecart / 1000) % 3600;
        ETAT.reste += ecart;
        let pas_faits = 0;
        while (ETAT.reste >= 1000 / 60 && pas_faits < 4) {
            pas(maintenant);
            ETAT.reste -= 1000 / 60;
            pas_faits += 1;
        }
        if (ETAT.reste > 100) ETAT.reste = 0;
        // Le trajet de la main n'est oublié qu'une fois le jeu passé dessus
        if (pas_faits > 0) {
            MAIN.ax = MAIN.x;
            MAIN.ay = MAIN.y;
        }
        if (corps) { corps.cadrer(SALLE, OEIL[2]); corps.televerser(gl, silhouette); }
        const u = jeu.uniformes(), { lieux } = prog;
        gl.useProgram(prog.p);
        gl.uniform4f(lieux.uTemps, ETAT.temps, 0, 0, 0);
        gl.uniform4f(lieux.uOeil, OEIL[0], OEIL[1], Math.max(OEIL[2], 0.5), 0);
        gl.uniform4f(lieux.uBoite, SALLE.l, SALLE.h, PROFONDEUR, 0);
        const au_corps = corps && corps.actif;
        if (au_corps) gl.uniform4f(lieux.uCorps, corps.cx, corps.cy, -1.3, corps.presence);
        else gl.uniform4f(lieux.uCorps, MAIN.cx, MAIN.cy - 0.05, -0.5, MAIN.eclat);
        gl.uniform4fv(lieux.uAmbiance, u.ambiance);
        gl.uniform4fv(lieux.uChoc, u.choc);
        gl.uniform4fv(lieux.uFinal, u.final);
        gl.uniform4fv(lieux.uBulles, u.bulles);
        gl.uniform4fv(lieux.uEtats, u.etats);
        gl.uniform4f(lieux.uMain, MAIN.x, MAIN.y, au_corps ? 0 : MAIN.eclat, au_corps ? corps.proportion : 0);
        if (au_corps) {
            gl.uniform4f(lieux.uCadre, corps.cadre[0], corps.cadre[1], corps.cadre[2], corps.cadre[3]);
            gl.uniform4fv(lieux.uDoigts, corps.doigts);
            if (guide.width) corps.guider(guide);
        }
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, silhouette);
        gl.uniform1i(lieux.uSilhouette, 0);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    requestAnimationFrame(image);
    brancher_la_main();
    brancher_l_ecran();
    window.reflet = { jeu, ETAT, MAIN, OEIL, SALLE, son, gl, tailler, get mains() { return corps; } };
}

function brancher_la_main() {
    const placer = (e, saut) => {
        const cadre = toile.getBoundingClientRect();
        MAIN.x = ((e.clientX - cadre.left) / cadre.width - 0.5) * SALLE.l;
        MAIN.y = (0.5 - (e.clientY - cadre.top) / cadre.height) * SALLE.h;
        // Un doigt qui se pose ne trace pas de trait depuis l'endroit où il s'était levé
        if (saut) [MAIN.ax, MAIN.ay, MAIN.cx, MAIN.cy] = [MAIN.x, MAIN.y, MAIN.x, MAIN.y];
        MAIN.vue = performance.now();
    };
    toile.addEventListener('pointerdown', (e) => {
        placer(e, e.pointerType !== 'mouse' || !MAIN.dessus);
        MAIN.appui = true;
        MAIN.dessus = true;
        son.reveiller();
    });
    toile.addEventListener('pointermove', (e) => {
        placer(e, !MAIN.dessus && !MAIN.appui);
        MAIN.dessus = true;
    });
    const lever = () => { MAIN.appui = false; };
    toile.addEventListener('pointerup', lever);
    toile.addEventListener('pointercancel', lever);
    toile.addEventListener('pointerleave', () => { MAIN.dessus = false; MAIN.appui = false; });
}

// Les indices en bas de l'écran : un seul à la fois, et ils s'effacent dès que le geste est compris
function dire(texte) {
    if (INDICE.texte === texte) return;
    INDICE.texte = texte;
    const el = document.getElementById('indice');
    el.classList.remove('visible');
    if (!texte) return;
    setTimeout(() => {
        if (INDICE.texte !== texte) return;
        el.textContent = texte;
        el.classList.add('visible');
    }, 350);
}
function suivre_les_indices() {
    if (!ETAT.entre || ETAT.panneau) return;
    const au_corps = corps && corps.actif;
    // Aux mains : un rappel quand la caméra ne voit plus de main, ou quand elles sortent de l'écran
    if (au_corps && INDICE.etape > 0 && corps.absent > 90) return dire('Lever les mains devant la caméra.');
    if (au_corps && INDICE.etape > 0 && corps.hors) return dire('Ramener les mains vers le centre.');
    if (au_corps && INDICE.etape === 1 && INDICE.gestes < 600) {
        // Les deux gestes, dits une fois après les premières bulles
        INDICE.gestes += 1;
        dire('Pincer pour attraper une bulle. Fermer puis ouvrir le poing pour souffler.');
        if (jeu.BULLES.some((b) => b.doree && b.eclat === 0)) INDICE.etape = 2;
        return;
    }
    if (INDICE.etape === 0) {
        dire(au_corps ? 'Lever les mains devant la caméra et toucher les bulles.' : tactile ? 'Toucher les bulles pour les percer.' : 'Passer sur les bulles pour les percer.');
        if (jeu.CALME.percees >= 3) INDICE.etape = 1;
    } else if (INDICE.etape === 1) {
        dire('');
        if (jeu.BULLES.some((b) => b.doree && b.eclat === 0)) INDICE.etape = 2;
    } else if (INDICE.etape === 2) {
        dire('La bulle dorée change le décor.');
        if (jeu.ETAT.vers !== 0) INDICE.etape = 3;
    } else if (INDICE.etape === 3) {
        dire('');
    }
}

function brancher_l_ecran() {
    const accueil = document.getElementById('accueil');
    const ouvrir = (oui) => {
        ETAT.panneau = oui;
        racine.classList.toggle('en-jeu', !oui);
        accueil.inert = !oui;
        if (oui) { dire(''); INDICE.texte = ''; document.getElementById('entrer').focus(); } else toile.focus();
    };
    const entrer = async () => {
        ETAT.entre = true;
        document.getElementById('entrer').textContent = 'Reprendre';
        ouvrir(false);
        await son.demarrer();
    };
    document.getElementById('entrer').addEventListener('click', entrer);
    document.getElementById('infos').addEventListener('click', () => ouvrir(true));
    const bouton_son = document.getElementById('son');
    bouton_son.addEventListener('click', () => {
        const coupe = bouton_son.getAttribute('aria-pressed') !== 'true';
        bouton_son.setAttribute('aria-pressed', String(coupe));
        bouton_son.setAttribute('aria-label', coupe ? 'Remettre le son' : 'Couper le son');
        son.couper(coupe);
    });
    const bouton_plein = document.getElementById('plein');
    if (!document.documentElement.requestFullscreen) bouton_plein.hidden = true;
    bouton_plein.addEventListener('click', () => {
        if (document.fullscreenElement) document.exitFullscreen();
        else document.documentElement.requestFullscreen().catch(() => {});
    });
    document.addEventListener('visibilitychange', () => son.suspendre(document.hidden));
    document.addEventListener('keydown', (e) => {
        if (e.code === 'Space' && ETAT.entre && !ETAT.panneau && e.target === toile) {
            e.preventDefault();
            // L'onde de choc, qui répondait à un clap au mur
            if (jeu.CHOC.age < 0) jeu.choc();
        } else if (e.key === 'Escape' && ETAT.entre && !ETAT.panneau) ouvrir(true);
    });
    // La webcam : le module n'est chargé que si le visiteur la demande
    const bouton_corps = document.getElementById('avec-le-corps');
    const etat_corps = document.getElementById('etat-du-corps');
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) bouton_corps.hidden = true;
    bouton_corps.addEventListener('click', async () => {
        if (corps && corps.actif) {
            corps.arreter();
            corps = null;
            racine.classList.remove('aux-mains');
            bouton_corps.textContent = 'Jouer avec mes mains';
            etat_corps.textContent = '';
            return;
        }
        bouton_corps.disabled = true;
        etat_corps.textContent = 'Ouverture de la caméra.';
        // Le son se prépare dès le clic : après l'attente de la caméra, le navigateur ne le permettrait plus
        son.demarrer();
        try {
            const module = await import('./mains.js?v=7');
            corps = await module.ouvrir((message) => { etat_corps.textContent = message; }, (x, y) => {
                // Frapper dans ses mains lance l'onde de choc, comme le clap au mur
                if (ETAT.entre && !ETAT.panneau && jeu.CHOC.age < 0) jeu.choc(x, y);
            }, (x, y) => {
                // Le poing qui s'ouvre chasse les bulles autour de lui
                if (ETAT.entre && !ETAT.panneau) { jeu.souffler(x, y); son.jouer('geste_0'); }
            });
            racine.classList.add('aux-mains');
            bouton_corps.textContent = 'Revenir à la souris';
            etat_corps.textContent = '';
            INDICE.etape = 0;
            await entrer();
        } catch (erreur) {
            console.warn(erreur);
            corps = null;
            etat_corps.textContent = erreur && erreur.name === 'NotAllowedError'
                ? 'La caméra a été refusée. Le jeu marche aussi à la souris ou au doigt.'
                : 'La caméra ne peut pas servir ici. Le jeu marche aussi à la souris ou au doigt.';
        }
        bouton_corps.disabled = false;
    });
    ouvrir(true);
}
