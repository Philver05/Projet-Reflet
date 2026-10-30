# Réglages validés

Version validée au mur par Philippe le 21 octobre 2026, sur le PC de l'école, en deux temps :
- `mur-21-oct` (21 h 21) : la version de base ;
- `mur-21-oct-soir` (21 h 48) : la même, avec le clap reconnu à sa forme et le prompt de fleurs détaillé. **C'est la version de référence.**

`git checkout mur-21-oct-soir` retrouve exactement ce projet. Les valeurs ci-dessous ont été relevées dans le `.toe` envoyé à 21 h 48, lu avec `toeexpand`.

## Génération (StreamDiffusionTD)

| Réglage | Valeur | Script | Pourquoi |
|---|---|---|---|
| Modèle | `stabilityai/sd-turbo`, TensorRT | | 6 fois plus rapide que SDXL-Turbo pour une qualité jugée équivalente |
| Résolution | 768×640 | `resolution_setup.py` | Compromis entre détail et fluidité. L'affichage reste en 1280×720 |
| Débruitage (`t_index`) | 13 sur 50 | `entree_setup.py` | À 1, l'IA ignorait l'entrée. À 13, la végétation suit la trace et reste stable. 11 a été essayé : plus détaillé, moins stable |
| Cohérence V2V | active, mémoire de 4 images (2 avant le 28 oct.) | `vitesse_setup.py` | Garde les formes d'une image à l'autre. 4 calme les fleurs, validé le 28 oct. |
| Débogage du serveur | coupé | `vitesse_setup.py` | Évite une journalisation à chaque image |
| ControlNet | désactivé | | Le rendu est validé sans lui, et il coûterait de la mémoire et des images par seconde |
| Prompts | lichen, mycélium, fleurs néon aux pétales veinés et étamines fines | `energie_setup.py` | Direction « sous-bois bioluminescent », choisie sur la planche d'exploration. Prompt détaillé validé à l'œil |

## Entrée de l'IA et masques

| Réglage | Valeur | Script | Pourquoi |
|---|---|---|---|
| Image d'entrée | forme × palette douce et fixe | `entree_setup.py` | L'ancien bruit arc-en-ciel animé faisait tout redessiner à chaque image |
| Palette | turquoise au calme, magenta à pleine énergie | `entree_setup.py` | « L'énergie fait fleurir », appliqué à la couleur |
| Apparition | instantanée (`MONTEE = 1.0`) | `apparition_setup.py` | Choix de Philippe : la végétation suit le geste sans délai |
| Mort lente | 4 % par image | `apparition_setup.py` | La plante fane doucement après le passage |
| Énergie | montée 1 s, descente 4 s | `energie_setup.py` | Les fleurs suivent le geste, le retour au calme reste doux |
| Affichage du masque | gain jusqu'à 0,4 puis gamma 0,5 | `affichage_setup.py` | Les fleurs gardent leur éclat |
| Alignement caméra/projection | calibré par mires | `alignement_setup.py` | La végétation pousse sous les pieds |

## Ce qui s'ajoute à l'image

| Réglage | Valeur | Script |
|---|---|---|
| Fondu entre deux images de l'IA | 25 % par image de TouchDesigner | `fondu_setup.py` |
| Gel des fleurs déjà poussées | accueil 0,02-0,12, mémoire 0,95 par image, renouveau 2 % (validé le 30 oct.) | `gel_setup.py` |
| Halo | proche 0,5, large 0,8, mode screen | `halo_setup.py` |
| Spores | 26 cellules, 35 % occupées, cyan, pétales magenta au clap | `pollen_setup.py` |
| Champ ambiant | 0,12 avec du monde, 0,47 salle vide | `pollen_setup.py` |
| Clap | passe-haut à 10 000 Hz, écart au fond sonore lissé sur 1,5 s, seuils recalés à 0,052 et 0,333. Mesuré en classe : claps 116 fois au-dessus du bruit, poids des fleurs de 0 à 1 | `son_setup.py`, `son_verif_setup.py` |
| Tailles | silhouette à la taille de la caméra, projection en 1280×720 | `tailles_setup.py` |

## Écrit mais pas encore actif dans cette version

- `boucle_setup.py` : le masque qui ignore le mouvement là où la projection vient de changer. La boucle est confirmée (objectif couvert, la végétation se calme), mais au mur elle reste légère et le résultat validé a été obtenu sans le masque. À tester au sol, où la caméra verra la projection de face.

La détection du clap par sa forme et le prompt détaillé, écrits plus tôt le même jour, ont été validés à 21 h 48.

## Mesures de référence

- L'IA produisait 4,3 images par seconde en 1024×832. La mesure en 768×640 a été lancée le 21 au soir, mais son résultat n'a pas été relevé : à refaire avec `latence_setup.py`.
- TouchDesigner tournait à 16,9 images par seconde.
- La licence Non-Commercial de TouchDesigner limite toute image à 1280 pixels de côté.
