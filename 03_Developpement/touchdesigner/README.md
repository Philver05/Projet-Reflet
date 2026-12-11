# Guide du dossier `touchdesigner`

Ce dossier contient les scripts Python qui construisent le réseau TouchDesigner. Le projet a changé trois fois de direction, et les scripts des trois périodes sont restés côte à côte : les déplacer casserait `tout_setup.py`, qui les appelle par leur nom. Ce guide dit lesquels font tourner la version finale et lesquels gardent la trace du chemin.

Chaque script se lance depuis le Textport de TouchDesigner :

```python
exec(open(project.folder + '/nom_du_script.py', encoding='utf-8').read())
```

## 1. La version finale : « La fenêtre » (décembre)

Projet : `reflet_mac.toe`. Un seul script reconstruit tout, en mode mur :

```python
MODE = 'mur'; MIROIR = True; DISTANCE_MAX_MM = 6000; DISTANCE_DE_JEU_MIN_MM = 1000
exec(open(project.folder + '/tout_setup.py', encoding='utf-8').read())
```

Les scripts qu'il lance, dans l'ordre :

| Script | Rôle | Préfixe des nœuds |
|---|---|---|
| `tout_setup.py` | Le script maître : lance tous les autres dans l'ordre | |
| `mac_setup.py` | Prépare le projet du Mac | |
| `kinect_setup.py` | Présence des personnes par la profondeur de la Kinect v2, décor mémorisé qui se corrige seul | `kn_` |
| `lignes_setup.py` | Les lignes de lumière (version de novembre, recouverte par la fenêtre) | `lg_` |
| `vivant_setup.py` | Suivi des personnes et jeu des animaux (version de novembre, coupé en mode fenêtre) | `sv_`, `sc_` |
| `son_setup.py` | Sortie du son, et sons du jeu des animaux | `son_` |
| `yeux_setup.py` | Un nœud par caméra branchée, pour filmer le mur | `oeil_` |
| `projecteur_setup.py` | Image finale en plein écran sur le projecteur | |
| **`fenetre_essai.py`** | **Le cœur de la version finale** : l'aquarium en perspective suivie par la tête, la sculpture du corps, les bulles, la série, les bulles dorées, les six décors, le final en supernova, la lave à plusieurs. Un seul shader GLSL dessine tout | `fe_` |
| `journal_setup.py` | Journal continu d'un essai : relevés et images à intervalle fixe | `jo_` |
| `son_fenetre_setup.py` | Le son de la fenêtre : une ambiance par décor, un son de bulle par décor | `sfe_` |
| `clap_setup.py` | Le clap : le micro de la Kinect lance une onde de choc | `cl_` |

Fichiers liés : `vivant_meneur.py` (logique du jeu des animaux) et `vivant.glsl` (dessin des animaux), chargés par `vivant_setup.py`.

Le nom `fenetre_essai.py` date du premier essai du 1er décembre. Il est resté parce que `tout_setup.py` l'appelle ainsi. À ne pas confondre avec `fenetre_setup.py`, un script d'octobre qui règle la fenêtre de sortie.

## 2. La direction de novembre : lignes et jeu des animaux

Même projet, `reflet_mac.toe`. Cette version reste jouable : `FENETRE = False` avant `tout_setup.py`, ou l'étiquette git `jeu-des-animaux-18-nov`.

| Script | Rôle |
|---|---|
| `lignes_setup.py`, `vivant_setup.py`, `vivant_meneur.py`, `vivant.glsl`, `son_setup.py` | Voir le tableau ci-dessus |
| `sol_setup.py` | Version au sol : aligne la projection sur la Kinect en marchant sur quatre points de lumière |
| `kinect_vue.py` | Fenêtre de contrôle : ce que voit la Kinect, en direct |
| `mesure_setup.py` | Relève mémoire graphique, charge et cadence, pour comparer les directions |
| `verif_setup.py` | Vérifications de la première séance du portage |
| `film_etiquettes.py` | Dessine les titres des cinq vues des films de `pont/film.sh` |
| `corps_essai.py` | Essai non retenu : le corps en nuage de points |

## 3. La première direction : végétation générée par IA (septembre et octobre)

Projet : `reflet.toe`, sur le PC de l'école (Windows, carte NVIDIA, StreamDiffusionTD). Ces scripts ne servent plus à la version finale. Ils sont gardés comme trace du travail. Le détail est dans [Première direction](../../04_Documentation/Premiere-direction-vegetation-IA.md).

| Script | Rôle |
|---|---|
| `saisons_setup.py`, `energie_setup.py`, `lichen_setup.py` | Les prompts de l'IA, choisis selon l'énergie du mouvement |
| `entree_setup.py`, `organique_setup.py` | L'image d'entrée donnée à l'IA |
| `revele_setup.py`, `apparition_setup.py`, `front_setup.py`, `gel_setup.py` | Le masque qui révèle la végétation, son apparition, le front de pousse, le gel des fleurs |
| `affichage_setup.py`, `fondu_setup.py`, `halo_setup.py`, `pollen_setup.py` | L'image affichée : éclat, fondu entre deux générations, halo, spores |
| `resolution_setup.py`, `tailles_setup.py`, `vitesse_setup.py` | Taille de génération, taille de chaque maillon, mémoire entre les images |
| `boucle_setup.py` | Masque contre la boucle caméra et projection |
| `alignement_setup.py`, `alignement_calibrage.py`, `calibrage_captures.npz` | Alignement de la caméra sur la projection |
| `latence_setup.py`, `latence_mesure.py` | Mesure de la fluidité |
| `son_verif_setup.py`, `son_verif_mesure.py` | Vérification de la détection du son |
| `demarrage_setup.py`, `invitation_setup.py`, `fenetre_setup.py` | Démarrage automatique, mode invitation quand personne n'est là, fenêtre de sortie |

## Les sous-dossiers

| Dossier | Contenu |
|---|---|
| `pont/` | Le pont de pilotage (`td.sh` envoie du Python à TouchDesigner) et les outils de mesure et de tournage : cadence réelle, image d'un nœud, film à cinq vues, observation d'un essai |
| `Plugins/` | Le plugin [FreenectTD](https://github.com/stosumarte/FreenectTD) (LGPL-2.1), qui lit la Kinect v2 sur macOS |
| `calibrages/` | Alignements gardés du sol (classe du 18 novembre, hall du 1er décembre) |
| `sauvegardes/` | Copie de l'essai « Ton animal » du 1er décembre |
| `tests/` | Test de l'outil d'alignement d'octobre |

`pont_setup.py` installe le pont dans un projet neuf.
