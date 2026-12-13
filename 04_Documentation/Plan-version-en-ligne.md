# Plan de la version en ligne de « La fenêtre »

Écrit le 13 décembre 2026. Construite le 13 décembre dans `03_Developpement/web/`, en ligne sur https://philver05.github.io/Projet-Reflet/. Décisions prises en route : la webcam est offerte dès l'entrée (détourage par MediaPipe, dans le navigateur), le clap est remplacé par la barre d'espace. Reste à essayer sur un vrai téléphone et devant une vraie webcam.

## Le but

Un visiteur du portfolio ou du dépôt GitHub ouvre un lien et joue à « La fenêtre » dans son navigateur, sans Kinect ni projecteur. La page doit faire sentir l'installation en moins de dix secondes : l'aquarium, les bulles qu'on perce, la série, les bulles dorées qui changent le décor, la nuit étoilée et la supernova.

Ce n'est pas un remplacement de l'installation. C'est une adaptation, et la page le dit : une ligne et un lien vers la vidéo du vrai mur.

## Ce qui existe déjà et ce qu'il devient

| Dans TouchDesigner | Dans le navigateur |
|---|---|
| Shader de la scène, environ 430 lignes de GLSL dans `fenetre_essai.py` (aquarium, six décors, bulles, lave, final) | Le même shader en WebGL 2, presque tel quel. `sTD2DInputs[n]` devient trois textures nommées |
| Shader de la sculpture (lignes en volume d'après la profondeur de la Kinect) | Gardé, mais le relief vient d'un flou de la silhouette, puisqu'une webcam ne mesure pas la profondeur |
| `fe_bulles_meneur` (bulles, série, dorées, décors, accueil, relances, final), en Python | Réécrit en JavaScript, mêmes noms et mêmes réglages. Les durées comptées en images passent en secondes |
| `fe_suivi` (tête et corps par la Kinect) | Remplacé par les entrées ci-dessous |
| 43 sons dans `son/sons/fenetre/` (27 Mo en WAV) | Convertis en un format léger (visé : moins de 3 Mo), joués par Web Audio. Aucun son avant le premier geste du visiteur, c'est une règle des navigateurs |
| Clap par le micro de la Kinect | Une touche ou un double appui lance l'onde. Pas de micro à la première version |
| Lave à trois personnes | Retirée de la version en ligne. Une seule personne joue |

## Les entrées, dans l'ordre de construction

1. **Souris et doigt.** Le pointeur est la main : il perce les bulles et sa position déplace l'œil, ce qui donne la perspective de l'aquarium. Marche partout, sans permission. C'est la version de base, et elle doit être complète à elle seule.
2. **Webcam, au choix du visiteur.** Un bouton « Jouer avec mon corps » demande la caméra. La silhouette vient d'une segmentation dans le navigateur (MediaPipe), la tête donne la perspective, la sculpture de lignes revient. L'image de la caméra ne quitte jamais l'appareil, et la page le dit.

Sur téléphone : étape 1 seulement, au doigt, en plein écran.

## Les étapes

| Étape | Contenu | Terminée quand |
|---|---|---|
| 1 | Page vide avec le shader porté, décor de l'aquarium, perspective à la souris | L'image ressemble à une capture du mur, à 60 images par seconde sur le Mac |
| 2 | Bulles, percée, série, sons des bulles et ambiance | On perce une série de cinq et on entend l'arpège |
| 3 | Bulles dorées, six décors, repères, nuit étoilée, supernova, un son par décor | Le tour complet se joue d'un trait, en moins de deux minutes |
| 4 | Accueil, relances d'inactivité, écran d'entrée (titre, une phrase, « Toucher pour commencer »), lien vers la vidéo et le dépôt | Un inconnu comprend quoi faire sans explication |
| 5 | Téléphone et grands écrans | Vérifié à 375, 768, 1440, 1920 et 2560 px, rien ne déborde, aucun défilement de côté |
| 6 | Webcam : silhouette, tête, sculpture | Essayé par Philippe devant son Mac |
| 7 | Mise en ligne, lien dans le portfolio et dans le README | Lien ouvert sur un téléphone réel et sur un autre ordinateur |

Les étapes 1 à 5 font une version publiable. L'étape 6 est un supplément : si la silhouette par webcam est laide ou lente, la version reste à la souris et au doigt.

## Les risques

- **La cadence.** Le shader coûte 11 à 15 ms par image sur le MacBook Air M5 en 1280 × 800. Sur un téléphone, il faudra calculer en plus petit puis agrandir, et peut-être retirer des couches (caustiques, particules). Mesure prévue dès l'étape 1, avant d'aller plus loin.
- **La silhouette par webcam.** Elle sera moins nette que celle de la Kinect et dépendra de l'éclairage de la pièce du visiteur.
- **Les droits des sons.** Les sons courts viennent de la banque locale d'earshot. À vérifier avant la mise en ligne : sa licence permet-elle de les servir sur un site public ? Sinon, les refabriquer par synthèse comme les ambiances.
- **La dérive.** Ne rien ajouter que l'installation n'a pas. La version en ligne suit le mur.

## Où ça vit

Un dossier `03_Developpement/web/` dans ce dépôt, en HTML, CSS et JavaScript sans cadre de travail ni étape de construction, pour que le code se lise d'un coup d'œil sur GitHub. Hébergement : GitHub Pages (gratuit, même dépôt), choisi par Philippe le 13 décembre.

## Décisions à prendre par Philippe

1. La webcam (étape 6) : dans la première mise en ligne, ou plus tard.
2. Le clap : une touche, ou rien.
