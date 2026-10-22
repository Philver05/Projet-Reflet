# Réglages validés

Version validée au mur par Philippe le 21 octobre 2026, sur le PC de l'école. Elle est marquée dans Git par l'étiquette `mur-21-oct` : `git checkout mur-21-oct` retrouve exactement ce projet. Les valeurs ci-dessous ont été relevées dans le `.toe` envoyé ce soir-là, lu avec `toeexpand`.

## Génération (StreamDiffusionTD)

| Réglage | Valeur | Script | Pourquoi |
|---|---|---|---|
| Modèle | `stabilityai/sd-turbo`, TensorRT | | 6 fois plus rapide que SDXL-Turbo pour une qualité jugée équivalente |
| Résolution | 768×640 | `resolution_setup.py` | Compromis entre détail et fluidité. L'affichage reste en 1280×720 |
| Débruitage (`t_index`) | 13 sur 50 | `entree_setup.py` | À 1, l'IA ignorait l'entrée. À 13, la végétation suit la trace et reste stable |
| Cohérence V2V | active | `vitesse_setup.py` | Garde les formes d'une image à l'autre |
| Débogage du serveur | coupé | `vitesse_setup.py` | Évite une journalisation à chaque image |
| ControlNet | désactivé | | Le rendu est validé sans lui, et il coûterait de la mémoire et des images par seconde |
| Prompts | lichen, mycélium, fleurs néon | `energie_setup.py` | Direction « sous-bois bioluminescent », choisie sur la planche d'exploration |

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
| Halo | proche 0,5, large 0,8, mode screen | `halo_setup.py` |
| Spores | 26 cellules, 35 % occupées, cyan, pétales magenta au clap | `pollen_setup.py` |
| Champ ambiant | 0,12 avec du monde, 0,47 salle vide | `pollen_setup.py` |
| Clap | seuils recalés à 0,143 et 0,629 sur le niveau brut | `son_setup.py`, `son_verif_setup.py` |
| Tailles | silhouette à la taille de la caméra, projection en 1280×720 | `tailles_setup.py` |

## Écrit mais pas encore actif dans cette version

- `boucle_setup.py` : le masque qui ignore le mouvement là où la projection vient de changer. La boucle est confirmée (objectif couvert, la végétation se calme), mais le résultat validé a été obtenu sans le masque.
- La détection du clap par sa forme (`son_setup.py` depuis le commit `8135ec2` : passe-haut et écart au fond sonore).
- Le prompt de fleurs détaillé (`energie_setup.py` depuis le commit `4abd650`).

À tester un par un, en revenant à `mur-21-oct` si le rendu se dégrade.

## Mesures de référence

- L'IA produisait 4,3 images par seconde en 1024×832. La mesure en 768×640 reste à faire avec `latence_setup.py`.
- TouchDesigner tournait à 16,9 images par seconde.
- La licence Non-Commercial de TouchDesigner limite toute image à 1280 pixels de côté.
