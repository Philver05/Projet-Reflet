# Reflet, première direction : la végétation générée par IA (septembre et octobre 2026)

> Ce document est l'ancien README du dépôt. Il décrit la première version du projet, abandonnée en novembre. La version actuelle est présentée dans le [README](../README.md).

**Une webcam transforme le mouvement des passants en végétation générée par IA, projetée en temps réel au sol.**

![Python](https://img.shields.io/badge/Python-3.11%2F3.12-blue)
![TouchDesigner](https://img.shields.io/badge/TouchDesigner-2025-orange)
![Status](https://img.shields.io/badge/status-en%20d%C3%A9veloppement-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

<p align="center">
  <img src="rendu/reflet-test-mur.gif" width="360" alt="Test au mur : une tige fleurie générée par IA pousse là où la personne bouge">
  <img src="rendu/reflet-mort-lente.gif" width="360" alt="Test au mur : une fougère reste après le départ de la personne puis s'efface lentement">
  <br><em>Tests en projection murale du 2 octobre, avec la première direction visuelle. À gauche, des fleurs poussent là où la personne bouge. À droite, la fougère reste après son départ, puis s'efface lentement. La direction bioluminescente actuelle est présentée dans la section « Exploration visuelle ».</em>
</p>

TP de spécialisation multimédia, Cégep de Matane, remise le 28 novembre 2026. Une installation de projection interactive : là où une personne marche, des feuilles et des fleurs poussent sous ses pas, générées image par image par un modèle de diffusion, à partir de la trace laissée par son mouvement.

La suite du projet, lot par lot et semaine par semaine jusqu'à la remise, est décrite dans [PLAN.md](../PLAN.md).

## Intention

Un miroir renvoie notre image. Reflet renvoie notre façon de bouger. Le sol reste vide tant que personne ne bouge. Une marche calme laisse une traînée de feuilles, une danse fait bourgeonner puis éclore des fleurs, et tout fane lentement quand on s'arrête. Le visiteur découvre que sa présence laisse une trace vivante, mais éphémère. Texte complet : [01_Concept/Intention.md](../01_Concept/Intention.md).

## Pipeline

Pipeline de production, entièrement dans TouchDesigner :

```
Webcam
  │
  ▼
Alignement : la caméra est redressée dans l'espace du projecteur (homographie)  → aligne
  │
  ▼
Extraction du mouvement : soustraction d'images décalées + traînée (feedback)   → MotionMask
  │
  ▼
Formes organiques : flou, seuil                                                   → org_forme
  │                                        │
  │                                        └─► Énergie (surface en mouvement, lissée)
  ▼                                              │
Mode invitation : + graine fantôme quand la scène est vide                       → inv_forme
  │                                              │
  ├─► × palette fixe (énergie) ─► StreamDiffusionTD ◄─┘ poids de 3 prompts : lichen / mycélium / fleurs
  │                                   │ fondu entre deux images
  ├─► Masque de révélation (apparition rapide, mort lente) ─► × gain + gamma     → comp2
  │                                                         │ halo lumineux
  └─► Spores bioluminescentes (shaders GLSL) ───────────────┴─► +                → sortie (1280×720)
                                                    │
                                                    ▼
                                        Window COMP → Projecteur
```

Deux pipelines de génération coexistent dans ce projet :

| | Pipeline diffusers | Pipeline StreamDiffusionTD |
|---|---|---|
| Statut | Stable, solution de secours | **Retenu comme pipeline de production** |
| Vitesse | ~2,3-2,7 FPS | ~14,8 FPS en 512×512 ; 8,2 FPS sur le laptop (6 Go) avec la cohérence temporelle V2V |
| Intégration | Python autonome + Spout vers TouchDesigner | Natif dans TouchDesigner (TensorRT) |
| Modèle | SD-Turbo | SD-Turbo |

SDXL-Turbo a d'abord été testé pour StreamDiffusionTD (qualité visuelle jugée supérieure en comparaison directe), mais saturait toute la VRAM disponible (12 Go) pour un gain de vitesse presque nul par rapport au pipeline diffusers. Le cas d'usage réel (des motifs de feuilles générés sur une traînée de mouvement déjà bien définie par le masque) ne nécessitait pas la capacité de représentation complète d'un modèle XL. Le passage à SD-Turbo a donné un gain de vitesse marqué (~6x) avec une qualité jugée équivalente sur les prompts du projet, et une marge de VRAM confortable pour la stabilité longue durée visée en fin de projet.

## Fonctionnalités

- Extraction de mouvement en temps réel avec traînée à mémoire (feedback loop en numpy)
- Masquage : la génération IA reste confinée à la zone réellement parcourue, pas appliquée à l'image entière
- Bruit procédural composé sur la traînée avant diffusion, pour une texture plus détaillée
- **L'énergie fait fleurir** : la quantité de mouvement fait évoluer la végétation de feuilles en bourgeons puis en fleurs, par un mélange de trois prompts pondérés en temps réel
- **Direction bioluminescente** : du lichen turquoise au calme, un réseau de mycélium lumineux, puis des fleurs néon cyan et magenta, vus du dessus sur fond noir. Un halo fait rayonner la végétation sur le sol noir
- **Formes organiques** : la traînée est arrondie en blobs (flou + seuil), puis remplie d'une palette douce et fixe avant la génération : turquoise au calme, de plus en plus magenta avec l'énergie
- **Apparition immédiate, mort lente** : la végétation apparaît dès le geste et meurt doucement après le passage, au lieu de s'éteindre d'un coup
- **Mode invitation** : quand la scène reste vide, une graine fantôme apparaît en environ 4 secondes, erre lentement et laisse un sentier de végétation. Elle s'efface en une demi-seconde dès qu'une personne entre dans le champ
- **Spores bioluminescentes** : des orbes cyan de tailles variées, inspirées des lucioles, s'allument sous les pas dès la première image, avant que l'IA ait fini de générer. Elles s'éteignent pendant que la plante se dévoile. Salle vide, un champ de spores discret dérive sur tout le sol pour inviter les passants
- **Applaudir** : un clap fait éclore les fleurs et soulève des spores magenta sur la végétation déjà visible
- **Alignement par mires** : le projecteur affiche quatre mires, et le script calcule seul la correspondance entre la caméra et la projection, pour que la végétation pousse sous les pieds
- **Affichage plus franc** : le masque de révélation reçoit un gain calé sur la mesure réelle et un gamma, pour que les fleurs gardent leur éclat sans que la mort lente raccourcisse
- **Démarrage automatique** : le stream se lance seul 8 secondes après l'ouverture du projet
- Ancrage de style (vue du dessus, pétales détaillés, fond noir) pour une cohérence visuelle d'une génération à l'autre
- Sortie projecteur via TouchDesigner (Window COMP, écran étendu)
- Réglages posés par scripts Python exécutés dans le Textport ([`03_Developpement/touchdesigner/`](../03_Developpement/touchdesigner/)), pour reproduire la configuration d'une machine à l'autre

## Exploration visuelle

Le 21 octobre, la direction visuelle a été choisie sur des images générées par le vrai modèle, et non sur des descriptions. [`apercu_directions.py`](../03_Developpement/python/apercu_directions.py) génère sur le laptop chaque piste en trois stades (calme, moyen, intense), sur une entrée qui imite la trace d'un visiteur, avec le même masquage qu'à la projection.

<p align="center">
  <img src="exploration-visuelle/planche-directions.jpg" width="520" alt="Planche de quatre directions visuelles en trois stades : tapis de pétales, bassin de nénuphars, sous-bois bioluminescent, herbier cyanotype">
  <br><em>Les quatre pistes comparées à l'existant. Philippe a choisi le sous-bois bioluminescent.</em>
</p>

Chaque réglage visuel a ensuite été testé de la même façon, avant d'être appliqué à l'école :

| Essai | Ce qu'il a montré |
|---|---|
| [Halo avant et après](exploration-visuelle/halo-avant-apres.jpg) | La végétation rayonne sur le sol noir sans blanchir les détails |
| [Pollen contre spores](exploration-visuelle/pollen-avant-apres.gif) | Des orbes de tailles variées remplacent une poussière de pixels |
| [Champ ambiant](exploration-visuelle/champ-ambiant.gif) | Salle vide, un ciel de spores invite les passants ; un visiteur les fait s'allumer autour de lui |
| [Débruitage](exploration-visuelle/debruitage-t-index.jpg) | À `t_index 1`, l'IA ignore la trace ; au-delà de 20, elle recopie l'entrée |
| [Stabilité de l'entrée](exploration-visuelle/entree-palette-stabilite.jpg) | Une palette douce et fixe divise par deux l'écart entre deux images successives |
| [Palette et détail](exploration-visuelle/palette-energie-detail.jpg) | La palette bascule vers le magenta avec l'énergie ; un débruitage plus bas donne de vraies fleurs |

## Référence et inspiration

Au départ, je voulais reproduire le principe de [La Serre des mondes](https://momentfactory.com/fr/products/la-serre-des-mondes-au-futuroscope), une installation de Moment Factory au Futuroscope : une expérience immersive qui réagit à la présence du public. En cours de route, je suis tombé sur une vidéo de **The Media Workshop** qui présente leur installation « Market Hall », une projection au sol où de la végétation générée par IA pousse sous les pas des visiteurs ([publication Instagram](https://www.instagram.com/p/DY7ZWd3IOhh/)). Cette vidéo m'a beaucoup inspiré et m'a beaucoup aidé dans mon travail, et elle est devenue la référence de résultat visée par le projet. Mon analyse détaillée, avec des captures commentées et créditées, se trouve dans [04_Documentation/Reference-Video.md](Reference-Video.md).

**Ce qui vient de The Media Workshop**, à partir des principes présentés dans leur vidéo :

- l'extraction du mouvement par soustraction d'images décalées dans le temps, avec une traînée entretenue par du feedback ;
- la génération avec StreamDiffusion directement dans TouchDesigner ;
- la chaîne qui transforme le mouvement en formes organiques avant la génération (flou, seuil, bruit coloré) ;
- le vocabulaire de leurs prompts (vue du dessus, grappes de fleurs, détails botaniques), dont je me suis servi pour écrire les miens ;
- l'idée du filtre passe-infrarouge 850 nm sur la caméra pour couper la boucle entre la caméra et la projection (pas encore installé ici).

**Ce que j'ai développé moi-même :**

- **l'énergie qui fait fleurir** : la quantité de mouvement fait passer la végétation des feuilles aux bourgeons puis aux fleurs, par un mélange de trois prompts pondérés en temps réel ;
- **la révélation lente** : la végétation apparaît progressivement et meurt doucement après le passage, grâce à un masque lissé dans le temps ;
- **le mode invitation, le pollen instantané et le démarrage automatique**, pensés pour capter un passant en quelques secondes et masquer la latence de la génération ;
- le masquage après la génération, qui garantit un mur vide tant que personne ne bouge ;
- le **pipeline Python de secours** (OpenCV, diffusers et SD-Turbo, relié à TouchDesigner par Spout) ;
- **tous les diagnostics** documentés dans ce dépôt (installation de StreamDiffusionTD, ControlNet à poids nul puis trouvé désactivé, NumPy rétrogradé, ONNX figé à l'ancienne résolution, connecteurs d'entrée du GLSL TOP, etc.) ;
- le **calibrage** : choix du modèle SD-Turbo face à SDXL-Turbo sur mesures, résolution par machine, mesure de l'énergie sur les formes organiques plutôt que sur le masque brut ;
- les scripts qui posent ces réglages dans TouchDesigner, pour reproduire la configuration d'une machine à l'autre.

## Stack et choix techniques

- **OpenCV** pour la capture webcam et l'extraction de mouvement : contrôle direct sur l'algorithme de traînée, pas de dépendance à un plugin TouchDesigner tiers pour cette étape critique.
- **diffusers + SD-Turbo** comme pipeline de base : stable, prévisible, tourne en Python pur sans dépendre de l'écosystème TensorRT (donc portable d'une machine à l'autre sans recompilation de moteur).
- **StreamDiffusionTD + TensorRT** comme pipeline accéléré : gain de vitesse significatif (jusqu'à 3x), au prix d'une installation nettement plus fragile (voir plus bas) et d'une recompilation de moteur propre à chaque machine.
- **Spout** comme pont GPU-à-GPU entre Python et TouchDesigner pour le pipeline diffusers, pour éviter un aller-retour CPU coûteux.
- **TouchDesigner** pour la composition finale et la sortie projecteur : outil standard de l'industrie pour l'art génératif temps réel, permet un contrôle visuel du réseau de traitement.

## Décisions techniques notables

**Abandon du récepteur Spout côté Python.** Le pipeline devait à l'origine faire l'aller-retour complet TouchDesigner → Python → TouchDesigner via Spout dans les deux sens. Le receiver Python (SpoutGL 0.1.1) ne lisait jamais les pixels de la texture GPU malgré une connexion établie, sans erreur explicite. Plutôt que de s'acharner sur un bug de binding tiers non documenté, la capture webcam et l'extraction de mouvement ont été déplacées entièrement côté Python (équivalent numpy du feedback loop), ne gardant Spout que dans un seul sens (Python → TouchDesigner). Une contrainte technique bloquante est devenue une simplification d'architecture.

**Une version de dépendance qui n'existe pas.** L'installation de StreamDiffusionTD échouait systématiquement sur `onnxruntime-gpu==1.24.3`, une version demandée par le projet mais absente de PyPI (contrairement à `onnxruntime` simple, qui existe bien en 1.24.3). Diagnostiqué en interrogeant directement l'index PyPI (`pip index versions`) plutôt qu'en supposant un problème d'environnement local, puis contourné avec la version la plus proche réellement publiée.

**Une case à cocher qui ne protège pas ce qu'elle promet.** L'installation de CUDA Toolkit a rétrogradé silencieusement le driver GPU (610→522), cassant torch au passage, alors même que l'option "Driver components" avait été explicitement décochée dans l'installation personnalisée. La leçon retenue : après toute installation de CUDA Toolkit, revérifier systématiquement la version du driver plutôt que de faire confiance à une case à cocher.

**Remettre en question sa propre décision face à de nouvelles données.** SDXL-Turbo avait été retenu comme modèle de production après une comparaison visuelle jugeant sa qualité supérieure à SD-Turbo. Mais ce choix n'avait jamais été confronté à des chiffres : SDXL-Turbo saturait toute la VRAM disponible (12/12 Go) pour un FPS à peine meilleur que le pipeline de secours. Un simple test A/B direct dans StreamDiffusionTD a montré que SD-Turbo suffisait largement pour le cas d'usage réel (des motifs de feuilles sur une zone de mouvement déjà bien définie), avec un gain de vitesse de ~6x (14,8 FPS contre ~2,1-2,5) et une marge de VRAM confortable. La première décision n'était pas mauvaise en soi, elle manquait juste de données de comparaison directe.

**Mesurer la forme du mouvement plutôt que le signal brut.** L'énergie qui fait éclore les fleurs était d'abord la moyenne du masque de mouvement. À l'école, ça marchait. Dans une pièce plus sombre, la webcam monte son gain et le masque se couvre de bruit coloré : sa moyenne restait la même qu'on danse ou non, et la plante ne dépassait jamais le stade des feuilles. Plutôt que de recalibrer à chaque lieu, la mesure a été déplacée sur les blobs organiques déjà calculés pour la génération : le flou efface le bruit en grains fins, le seuil ne garde que les vraies zones de mouvement (scène vide ~0,003 contre ~0,11 en mouvement). Conséquence assumée : l'énergie mesure la surface parcourue plutôt que la vitesse, donc plus il y a de monde, plus ça fleurit.

**Remplacer une chaîne de nodes par un shader quand le calcul doit être exact.** Le pollen était d'abord une chaîne de quinze Composite TOP (trace, soustraction des zones fleuries, multiplication par le grain). À l'école, il couvrait tout le mur, même là où personne n'avait bougé. Un test intégré au script a écarté la première hypothèse : la soustraction allait bien dans le bon sens. La cause exacte n'a pas pu être mesurée, et le suspect principal reste la transparence : une soustraction 1 − 1 rend le pixel transparent, et le Composite TOP ne traite pas forcément un pixel transparent comme un simple zéro. Plutôt que de chercher la règle cachée de chaque opération, le calcul a été réécrit dans des GLSL TOP. Ils lisent chaque entrée sur un canal précis, coupent les valeurs négatives et forcent l'opacité à 1, et la formule entière tient dans un Text DAT. Le passage aux shaders a révélé deux pièges de TouchDesigner, documentés dans les leçons apprises : pendant un script, un GLSL TOP neuf n'expose que trois connecteurs d'entrée, et brancher depuis la sortie remplace l'entrée 0 au lieu d'en ajouter une.

**Caler les seuils sur la mesure plutôt que les deviner.** Deux réglages visuels sont calculés à partir des données réelles au lancement du script. La densité du pollen vient d'un quantile du bruit (seuls 4 % des pixels deviennent des grains, mesuré à 3,9 %). L'éclat des fleurs vient du 90e centile du masque de révélation dans la zone active : la mesure de l'école donnait une médiane de 0,20, donc les fleurs s'affichaient à un cinquième de leur éclat. Un gain calé sur ce centile, suivi d'un gamma, ramène la partie dense de la zone à pleine luminosité. Le 0 reste à 0, donc la mort lente se termine au même moment.

**Fixer la taille de chaque image au lieu de compter sur l'héritage.** Le 21 octobre, un rapport des tailles affiché par script a montré que l'IA recevait la silhouette en 256×256 depuis deux semaines, et que la végétation était affichée dans la même taille. Un Composite TOP prend la taille de sa dernière entrée, et non de la première, et un GLSL TOP créé par script sort en 256×256 par défaut. Une seule entrée de la mauvaise taille, en bout de chaîne, suffisait donc à tout réduire sans aucune erreur. Chaque maillon a maintenant une taille explicite, et le script `tailles_setup.py` affiche toute la chaîne d'un coup d'œil.

**Prouver une boucle avant de la corriger.** Les générations qui s'empilaient venaient de la caméra, qui filmait la projection : chaque changement projeté comptait comme du mouvement. Avant d'écrire un correctif, un test d'une minute a tranché : objectif du projecteur couvert, la végétation se calmait. Le masque logiciel (`boucle_setup.py`) ignore le mouvement là où la projection vient de changer. Pour l'installation au sol, la solution robuste reste matérielle : une caméra infrarouge derrière un filtre passe-infrarouge, comme dans la référence.

D'autres décisions du même genre sont documentées au fil du projet dans [ROADMAP.md](../ROADMAP.md) et [04_Documentation/Lecons-apprises.md](Lecons-apprises.md).

## Installation

Le projet TouchDesigner se trouve dans [`03_Developpement/touchdesigner/reflet.toe`](../03_Developpement/touchdesigner/reflet.toe). Après l'avoir ouvert, il faut pointer les dossiers d'installation de StreamDiffusionTD (onglet Install) vers ceux de la machine, puis lancer dans le Textport, dans cet ordre, `energie_setup.py`, `revele_setup.py`, `organique_setup.py`, `invitation_setup.py`, `entree_setup.py`, `apparition_setup.py`, `affichage_setup.py`, `fondu_setup.py`, `halo_setup.py`, `son_setup.py` (qui reconstruit aussi les spores), `alignement_setup.py`, `tailles_setup.py`, `vitesse_setup.py` et `demarrage_setup.py`. Ces scripts posent les derniers réglages, même si le `.toe` versionné est un peu plus ancien. Les valeurs validées au mur et leur raison sont dans [04_Documentation/Reglages-valides.md](Reglages-valides.md), et l'étiquette Git `mur-21-oct-soir` retrouve exactement la version de référence. Chaque ligne collée dans le Textport doit commencer directement par `exec`, sans espace devant, sinon Python répond `IndentationError`.

### Installer le projet sur une nouvelle machine

1. Cloner le dépôt : `git clone https://github.com/Philver05/Projet-Reflet.git`, puis régler l'identité Git du dossier (`git config user.name` et `user.email`, sans l'option `--global` sur un poste partagé).
2. Installer StreamDiffusionTD avec son installeur intégré, en suivant [le guide d'installation](../03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md).
3. Lancer `outils\Debut de seance.bat` pour ouvrir `reflet.toe`, sans cliquer sur Start Stream tout de suite.
4. Sur cette machine, remettre dans l'onglet Install de StreamDiffusionTD les quatre dossiers d'installation, choisir la résolution adaptée à la mémoire de la carte graphique (512×512 pour 6 Go, 1024×832 possible avec 12 Go), puis sélectionner la bonne webcam dans le node `camera_1` : ces réglages voyagent avec le fichier `.toe` mais dépendent de la machine.
5. Relancer dans le Textport les scripts du dossier `touchdesigner/`, dans l'ordre indiqué plus haut. Le dernier démarre le stream.

### Séances de travail sur plusieurs machines

Le projet se travaille sur deux postes (laptop personnel et PC de l'école), synchronisés par ce dépôt GitHub. Deux lanceurs dans [`outils/`](../outils/) encadrent chaque séance :

- **`Debut de seance.bat`** récupère la dernière version depuis GitHub, note l'heure de début et ouvre `reflet.toe` dans TouchDesigner.
- **`Fin de seance.bat`** rappelle de sauvegarder TouchDesigner, calcule la durée de la séance, l'ajoute avec la machine et un résumé dans [`04_Documentation/suivi-heures.csv`](suivi-heures.csv), puis committe, réunit l'historique avec celui de GitHub (`git pull --rebase`) et pousse.

Voir [SETUP.md](../SETUP.md) pour le pipeline diffusers (solution de secours), et [03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md](../03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md) pour StreamDiffusionTD (pipeline de production), avec un script d'installation semi-automatisé qui détecte la VRAM disponible et choisit la bonne configuration.

## Captures

Installation de StreamDiffusionTD, une série de correctifs de dépendances documentés au fil de l'eau plutôt qu'une installation propre du premier coup :

<p>
  <img src="erreurs-installation-streamdiffusiontd/01-erreur-onnxruntime-gpu-installateur-officiel.jpg" width="420" alt="Erreur onnxruntime-gpu dans l'installateur officiel">
  <img src="erreurs-installation-streamdiffusiontd/02-etape3-pyyaml-python-osc-ok.jpg" width="420" alt="Dépendances manquantes comblées manuellement">
</p>

## Workflow avec Claude Code

Ce projet est suivi avec [Claude Code](https://claude.com/claude-code) comme assistant de développement, avec une discipline précise : un [`CLAUDE.md`](../.claude/CLAUDE.md) qui pointe vers un contexte de projet tenu à jour, et un historique de commits qui explique le *pourquoi* des décisions techniques plutôt qu'un simple journal de fichiers modifiés.

Quelques exemples concrets tirés de l'historique réel :

1. **Diagnostic d'un pipeline qui tourne mais ne produit rien.** StreamDiffusionTD affichait un flux actif (FPS mesuré, aucune erreur visible) mais la sortie restait noire dans TouchDesigner. En remontant la chaîne interne du composant nœud par nœud jusqu'au DAT responsable du transfert mémoire partagée, l'erreur exacte (`td.tdError: The first argument must be a NumPy array`) a été localisée à la ligne précise du callback fautif, plutôt que de conclure hâtivement à un problème de configuration général.

2. **Distinguer un vrai bug d'un faux positif auto-infligé.** Une commande de diagnostic censée lister les processus Python actifs semblait révéler une boucle de relance infinie (nouveaux PID à chaque vérification). Le vrai coupable : la commande de recherche elle-même contenait le texte recherché dans sa propre ligne de commande, et se détectait donc elle-même. Corrigé en filtrant explicitement par nom de processus (`python.exe`) plutôt que par simple correspondance de texte.

3. **Remonter à la cause plutôt que traiter le symptôme.** Un moteur TensorRT refusait de se charger avec `Invalid Engine`. Plutôt que de relancer la compilation en espérant que ça passe, le dossier du moteur a été inspecté directement : un build précédent, interrompu en plein milieu par une coupure de session, avait laissé un fichier `.engine` partiel sur le disque, jamais revérifié par l'outil au lancement suivant. Suppression ciblée du dossier concerné pour forcer une reconstruction propre.

4. **Une erreur qui ment sur sa cause.** Après un passage de 1024×832 à 512×512, le stream échouait en huit secondes sur ce même `Invalid Engine`, alors qu'aucun moteur n'avait encore été construit. En relançant le serveur hors de TouchDesigner pour lire le journal complet, puis en inspectant les dimensions des entrées du fichier ONNX, la vraie cause est apparue : avec la cohérence temporelle V2V, la taille des caches d'attention est figée à la résolution d'export, et l'outil réutilisait l'ONNX de l'ancienne résolution parce que le nom du dossier ne la contient pas.

5. **« Ce n'est pas un tableau NumPy » à propos d'un tableau NumPy.** Sur le laptop, les scripts de transfert d'images rejetaient même un simple `numpy.zeros(...)`. En comparant les versions installées, le Python interne de TouchDesigner (compilé pour NumPy 2) s'est révélé rétrogradé en NumPy 1.26 par l'installation d'un outil abandonné une semaine plus tôt. Réinstaller la version d'origine a suffi.

## Licence

MIT — voir [LICENSE](../LICENSE).
