// Le son de « La fenêtre », porté de fe_sons (son_fenetre_setup.py) vers Web Audio.
// Une ambiance en boucle par décor, un son de bulle par décor sur les notes ré, fa dièse, la.
// Les sons viennent de 03_Developpement/son/sons/fenetre/, convertis en AAC.

import * as jeu from './jeu.js';

const VOLUMES = { fond: 0.6, bulle: 0.14, eclat: 0.5, apparition: 0.35, dissolution: 0.35, dore: 0.4, choc: 0.5, perle: 0.45,
    meduse: 0.6, flocon: 0.5, voile: 0.45, planete: 0.45, final: 0.6, serie: 0.5, supernova: 0.45 };
// L'ambiance de chaque décor, dans l'ordre de jeu.AMBIANCES, puis la nuit étoilée
const FONDS = ['fond_aquarium', 'fond_lagon', 'fond_abysses', 'fond_banquise', 'fond_aurore', 'fond_nuit'];
const SONS_DES_BULLES = ['eclat', 'perle', 'meduse', 'flocon', 'voile', 'planete'];
// Chargés d'abord : ce qu'on entend dès l'entrée. Le reste suit, dans l'ordre des décors
const D_ABORD = ['fond_aquarium', 'eclat_0', 'eclat_1', 'eclat_2', 'apparition', 'serie_0', 'dore_0', 'choc_0'];
const ENSUITE = ['bulle_0', 'bulle_1', 'bulle_2', 'bulle_3', 'bulle_4', 'bulle_5',
    'fond_lagon', 'perle_0', 'perle_1', 'perle_2', 'fond_abysses', 'meduse_0', 'meduse_1', 'meduse_2',
    'fond_banquise', 'flocon_0', 'flocon_1', 'flocon_2', 'fond_aurore', 'voile_0', 'voile_1', 'voile_2',
    'fond_nuit', 'planete_0', 'planete_1', 'planete_2', 'final_0', 'final_1', 'supernova_0', 'dissolution', 'geste_0'];
const RECOUVREMENT = 2.0;   // secondes de fondu entre la fin d'une boucle et son recommencement

let contexte = null, sortie = null;
export const tampons = {};
const boucles = {};
const SUIVI = { present: false, note: 0, finals: null, coupe: false };

async function charger(nom) {
    try {
        const reponse = await fetch(`sons/${nom}.m4a`);
        tampons[nom] = await contexte.decodeAudioData(await reponse.arrayBuffer());
    } catch (erreur) {
        console.warn('Son non chargé :', nom, erreur);
    }
}

// À appeler sur un geste du visiteur : les navigateurs refusent tout son avant
export async function demarrer() {
    if (contexte) return;
    const Contexte = window.AudioContext || window.webkitAudioContext;
    if (!Contexte) return;
    contexte = new Contexte();
    sortie = contexte.createGain();
    sortie.gain.value = SUIVI.coupe ? 0 : 0.9;
    // Un limiteur doux : plusieurs éclats et une ambiance ensemble ne saturent pas
    const limiteur = contexte.createDynamicsCompressor();
    limiteur.threshold.value = -10;
    limiteur.ratio.value = 6;
    sortie.connect(limiteur).connect(contexte.destination);
    await Promise.all(D_ABORD.map(charger));
    (async () => { for (const nom of ENSUITE) await charger(nom); })();
}

// Pour les essais : l'état du contexte audio et le nombre de sons joués
export const JOUES = [];
export const etat = () => (contexte ? contexte.state : 'absent');

export function couper(oui) {
    SUIVI.coupe = oui;
    if (sortie) sortie.gain.setTargetAtTime(oui ? 0 : 0.9, contexte.currentTime, 0.05);
}

// Safari laisse parfois le contexte en veille : chaque geste sur la vitre le réveille
export function reveiller() {
    if (contexte && contexte.state === 'suspended' && !document.hidden) contexte.resume();
}

export function suspendre(oui) {
    if (!contexte) return;
    if (oui) contexte.suspend(); else contexte.resume();
}

export function jouer(nom, vitesse = 1.0) {
    const tampon = tampons[nom];
    if (!tampon || !contexte || contexte.state !== 'running') return;
    const source = contexte.createBufferSource();
    source.buffer = tampon;
    source.playbackRate.value = vitesse;
    const gain = contexte.createGain();
    gain.gain.value = VOLUMES[nom.split('_')[0]] ?? 0.4;
    source.connect(gain).connect(sortie);
    source.start();
    JOUES.push(nom);
    if (JOUES.length > 40) JOUES.shift();
}

// Une ambiance en boucle : chaque passage commence en fondu pendant que le précédent finit, pour que la reprise ne
// s'entende pas, quel que soit le navigateur
function boucle(nom) {
    if (boucles[nom]) return boucles[nom];
    const gain = contexte.createGain();
    gain.gain.value = 0;
    gain.connect(sortie);
    const b = { gain, prochain: 0, premier: true };
    boucles[nom] = b;
    return b;
}

function entretenir(nom) {
    const tampon = tampons[nom];
    if (!tampon) return;
    const b = boucle(nom);
    const maintenant = contexte.currentTime;
    if (b.prochain === 0) b.prochain = maintenant + 0.05;
    while (b.prochain < maintenant + 1.0) {
        const debut = b.prochain, duree = tampon.duration;
        const source = contexte.createBufferSource();
        source.buffer = tampon;
        const fondu = contexte.createGain();
        fondu.gain.setValueAtTime(b.premier ? 1 : 0, debut);
        if (!b.premier) fondu.gain.linearRampToValueAtTime(1, debut + RECOUVREMENT);
        fondu.gain.setValueAtTime(1, debut + duree - RECOUVREMENT);
        fondu.gain.linearRampToValueAtTime(0, debut + duree);
        source.connect(fondu).connect(b.gain);
        source.start(debut);
        b.premier = false;
        b.prochain = debut + duree - RECOUVREMENT;
    }
}

// À chaque image : règle les ambiances et joue les événements du jeu. present : le visiteur est entré
export function suivre(present) {
    if (!contexte || contexte.state !== 'running') {
        // Sans son, les événements ne s'accumulent pas
        jeu.CREVEES.length = jeu.DOREES.length = jeu.CHOCS.length = jeu.SERIES.length = 0;
        return;
    }
    const decors = jeu.ETAT;
    // L'ambiance du décor : chacune se fond dans la suivante pendant le passage
    FONDS.forEach((nom, rang) => {
        const poids = (decors.depuis === rang ? 1.0 - decors.passage : 0.0) + (decors.vers === rang ? decors.passage : 0.0);
        if (poids > 0 || boucles[nom]) entretenir(nom);
        if (boucles[nom]) boucles[nom].gain.gain.setTargetAtTime(VOLUMES.fond * Math.sqrt(Math.min(1.0, poids)), contexte.currentTime, 0.08);
    });
    if (!SUIVI.present && present) {
        SUIVI.present = true;
        jouer('apparition');
    }
    if (SUIVI.present && !present) {
        SUIVI.present = false;
        jouer('dissolution');
    }
    // Les petites bulles qui s'échappent : seulement dans l'aquarium, rares
    if (SUIVI.present && decors.vers === 0 && Math.random() < 0.003) jouer('bulle_' + Math.floor(Math.random() * 6));
    // Les bulles percées : une note de la gamme chacune. Dans une série, les rangs 3 et 4 sonnent à l'octave
    const son_de_bulle = SONS_DES_BULLES[decors.vers];
    while (jeu.CREVEES.length) {
        const percee = jeu.CREVEES.pop();
        const rang = percee.length > 2 ? percee[2] : SUIVI.note % 3;
        jouer(`${son_de_bulle}_${rang % 3}`, rang >= 3 ? 2.0 : 1.0);
        SUIVI.note += 1;
    }
    while (jeu.SERIES.length) {
        jeu.SERIES.pop();
        jouer('serie_0');
    }
    // L'ouverture du décor final : une montée, un grand coup et un long scintillement
    if (SUIVI.finals !== null && decors.finals > SUIVI.finals) {
        jouer('final_0');
        jouer('final_1');
    }
    SUIVI.finals = decors.finals;
    // La fin du décor final : la montée part quatre secondes avant la supernova, le grand coup tombe dessus
    if (decors.final === 240) jouer('supernova_0');
    else if (decors.final === 36) jouer('final_0');
    while (jeu.DOREES.length) {
        jeu.DOREES.pop();
        jouer('dore_0');
    }
    while (jeu.CHOCS.length) {
        jeu.CHOCS.pop();
        jouer('choc_0');
    }
}
