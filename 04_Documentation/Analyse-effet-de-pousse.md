# Analyse : se rapprocher d'un vrai effet de pousse (28 octobre 2026)

## Le constat

Vidéos `fleurs.mp4` et `fv2.mp4` (phase des fleurs). Avec `MEMOIRE = 2`, le bouquet change d'orientation 3 ou 4 fois en 3 secondes. Avec `MEMOIRE = 4`, il garde sa structure environ une seconde, mais Philippe voit toujours « des images les unes après les autres » et pas une pousse.

## Pourquoi

Une plante qui pousse a trois propriétés :
1. **Elle persiste** : une fleur déjà là ne change pas de forme.
2. **Elle avance par un front** : elle part d'un point et s'étend, sans apparaître d'un bloc.
3. **Elle mûrit sur place** : bourgeon, puis fleur, à l'endroit même.

Le système actuel n'en a aucune. StreamDiffusion repeint toute l'image environ 4 fois par seconde, chaque image étant calculée presque indépendamment de la précédente. Les auteurs de StreamV2V décrivent ce défaut. Le masque `revele` fait apparaître la végétation d'un coup (`MONTEE = 1.0`), et la maturité (feuilles, bourgeons, fleurs) est **globale** : elle suit l'énergie de toute l'image, pas l'âge de chaque endroit.

Aucun réglage de l'IA (mémoire, fondu, débruitage) ne crée ces trois propriétés. Ils rendent seulement le remplacement plus doux. La pousse doit donc venir de TouchDesigner, qui tourne à plus de 20 images par seconde, et l'IA doit fournir la matière (les fleurs) au lieu de l'animation.

## Pistes étudiées

| Piste | Persistance | Front | Maturité locale | Coût | Verdict |
|---|---|---|---|---|---|
| A. Régler l'IA (mémoire, fondu, débruitage) | faible | non | non | nul | Déjà fait : plus doux, pas une pousse |
| B. Figer ce qui a poussé (gel par zone) | **oui** | non | non | 1 shader | **Retenue, étape 1** |
| C. Front de pousse organique (masque qui s'étend avec des bords bruités) | non | **oui** | non | 1 shader + 1 Feedback | **Retenue, étape 2** |
| D. Carte d'âge (chaque pixel sait depuis quand il a poussé) | non | non | **oui** | 1 shader + 1 Feedback | **Retenue, étape 3** |
| E. Réaction-diffusion Gray-Scott (motif de mycélium simulé) | oui | oui | non | moyen, réglage délicat | Variante possible de C, colle à la direction « mycélium » |
| F. Animations d'éclosion pré-générées (sprites vidéo) | oui | oui | oui | gros | Écartée : remplace l'IA en direct par du préenregistré, trop long avant le 28 novembre |
| G. StreamDiffusionV2 ou autre pipeline vidéo | moyenne | non | non | réinstallation complète | Écartée : risque trop élevé à un mois de la remise |

## La solution recommandée : B + C + D, dans cet ordre

**Étape 1, le gel (B). Validée par Philippe le 30 octobre (« c'est bien en vrai »), `gel_setup.py`.** Un shader garde l'image affichée en mémoire (Feedback TOP). Il n'accepte une nouvelle image de l'IA que là où le masque `revele` vient de monter, donc là où il y a du mouvement récent. Ailleurs, les fleurs restent identiques, avec un renouvellement très lent (environ 2 % par image) pour qu'elles gardent un peu de vie. La mort lente actuelle ne change pas. *Effet : les fleurs tiennent, le sentier se dessine derrière la personne.*

**Étape 2, le front (C). Installé le 30 octobre (`front_setup.py`, vitesse 0,2), visible dans la vidéo de test : la tache naît petite et s'étend en vrilles. Vitesse à juger après le calibrage au sol, car le recadrage agrandira les silhouettes et changera la durée de la pousse. Le stade lichen passe en filaments (`lichen_setup.py`) pour suivre le front.** Le masque de révélation ne s'allume plus d'un bloc. Il part du mouvement et s'étend en une à deux secondes, par une dilatation dans une boucle de Feedback, freinée par un bruit fixe. Le bord avance alors en vrilles irrégulières au lieu d'un cercle. Comme l'image dessous est figée (étape 1), on voit les fleurs **se découvrir en poussant**. La vitesse du front peut suivre l'énergie, et un clap peut provoquer une poussée brusque. *Effet : la végétation rampe et s'étend.*

**Étape 3, la maturité locale (D).** Une carte d'âge (Feedback qui compte le temps depuis l'apparition) colore chaque zone selon son âge. Les zones jeunes sont sombres et turquoise, comme du lichen ou un bourgeon. Elles deviennent magenta et lumineuses en 1 à 2 secondes, puis fanent. Le halo suit la même carte. *Effet : chaque endroit éclot à son rythme, le bord du sentier est jeune et le centre est en fleur.*

## Pourquoi cet ordre

- Chaque étape est visible seule et testable au mur en une séance, réversible par un script.
- L'étape 1 règle le défaut principal (images qui se remplacent) pour un coût minimal.
- Rien ne touche l'IA ni sa vitesse : le coût est de quelques shaders à la résolution d'affichage.
- Le test au sol reste prioritaire. Ces étapes se font en parallèle, à l'école ou sur le laptop.

## Risques

- **Personne immobile** : sous elle, l'image reste figée. C'est voulu, la plante a fini de pousser.
- **Boucle caméra/projection** : le front part du mouvement de la caméra, comme le masque actuel. Le risque ne change pas.
- **Gel trop strict** : si les fleurs paraissent « collées », augmenter le renouvellement (de 2 % à 5 %).

## Sources

- StreamV2V, défaut de scintillement de StreamDiffusion en vidéo : https://arxiv.org/html/2405.15757v3
- StreamDiffusion (Stream Batch) : https://arxiv.org/pdf/2312.12491
- Mise à jour des seuls pixels changés en stylisation temps réel : https://www2.informatik.uni-hamburg.de/wtm/publications/2018/XWH18/Real-Time-Video-Stylization_2018.pdf
- Réaction-diffusion par Feedback dans TouchDesigner : https://derivative.ca/community-post/tutorial/reaction-diffusion-feedback-effects-touchdesigner-tutorial/66191
