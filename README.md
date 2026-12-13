# Reflet : la fenêtre

**Un mur devient la vitre d'un aquarium. La perspective suit ta tête, ton corps devient une sculpture de lumière, et tu perces des bulles à la main pour traverser six décors.**

![TouchDesigner](https://img.shields.io/badge/TouchDesigner-2025-orange)
![GLSL](https://img.shields.io/badge/GLSL-shaders-blue)
![Python](https://img.shields.io/badge/Python-scripts-blue)
![Kinect v2](https://img.shields.io/badge/capteur-Kinect%20v2-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

<p align="center">
  <img src="04_Documentation/captures/fenetre-sculpture-reelle-1-dec.jpg" width="820" alt="Le corps du visiteur en sculpture de lignes de lumière, derrière la vitre de l'aquarium">
  <br><em>Le visiteur, vu par l'installation : son corps devient une sculpture de lignes derrière la vitre.</em>
</p>

**[Jouer à la version en ligne](https://philver05.github.io/Projet-Reflet/)**, dans un navigateur : à la souris, au doigt, ou avec les mains devant la webcam.

Installation de projection interactive, réalisée pour le cours de spécialisation multimédia du programme Techniques d'intégration multimédia, au Cégep de Matane (automne 2026). Elle tourne en temps réel sur un MacBook Air M5, avec une Kinect v2 et un projecteur.

## Ce que vit le visiteur

1. **L'accueil.** Quand une personne arrive, les bulles forment un anneau qui tourne autour d'elle, puis une onde part de son corps.
2. **La profondeur.** L'image est calculée depuis la position de sa tête. Quand elle se déplace, le fond de l'aquarium glisse comme derrière une vraie vitre.
3. **La sculpture.** Son corps apparaît en lignes de lumière en volume, avec des bulles qui s'en échappent.
4. **Les bulles.** Elle perce les bulles avec les mains. Cinq bulles de suite font une série : les notes montent, les éclats grossissent, la cinquième est récompensée.
5. **Les bulles dorées.** Une bulle dorée change tout le décor : aquarium, lagon, abysses, banquise, aurore. Quatre repères s'allument en haut de la vitre.
6. **Le clap.** Un clap dans la salle lance une onde de choc qui crève les bulles.
7. **Le final.** La bulle dorée de l'aurore ouvre la vitre sur une nuit étoilée. Le corps devient une constellation. Après une minute, le ciel finit en supernova et l'aquarium revient.
8. **La lave.** À trois personnes ou plus, l'eau vire à la lave.

Un visiteur qui ne fait rien est relancé : les bulles dérivent vers lui, puis la bulle dorée vient près de lui, puis une salve monte autour de son corps.

<p align="center">
  <img src="04_Documentation/captures/fenetre-bulles-par-decor-4-dec.jpg" width="380" alt="Cinq décors, chacun avec ses propres bulles à percer">
  <br><em>De haut en bas : lagon, abysses, banquise, aurore, nuit étoilée. Chaque décor a ses bulles : perle, méduse de lumière, flocon, voile d'aurore, planète.</em>
</p>

<p align="center">
  <img src="04_Documentation/captures/fenetre-nuit-etoilee-jouee-4-dec.jpg" width="820" alt="Le décor final, la nuit étoilée, joué par un visiteur">
  <br><em>Le décor final joué en vrai, avec ce que voit la Kinect, le mur filmé et l'image calculée.</em>
</p>

## Comment ça marche

```
Kinect v2 (profondeur 512 × 424, micro)
  │
  ├─► Décor mémorisé, silhouette des personnes debout          kinect_setup.py
  │
  ├─► Position de la tête (ressort amorti, tolère les pertes)   fenetre_essai.py  (fe_suivi)
  │        │
  │        ▼
  │   Perspective décentrée : l'écran est une vitre, l'œil est la tête du visiteur
  │
  ├─► Jeu : bulles, série, bulle dorée, décors, final, relances  fenetre_essai.py  (fe_bulles_meneur)
  │
  ├─► Clap : crête du son contre le bruit de fond               clap_setup.py
  │
  ▼
Un seul shader GLSL dessine tout l'aquarium en 1152 × 720       fenetre_essai.py  (fe_finale)
  │                                                              eau, caustiques, roche, sculpture, bulles, ciel
  ├─► Projecteur (plein écran)                                   projecteur_setup.py
  └─► Son : une ambiance par décor, un son de bulle par décor    son_fenetre_setup.py
```

Tout est construit par des scripts Python qui créent le réseau TouchDesigner. `tout_setup.py` reconstruit l'installation entière.

### Quelques décisions techniques

- **La profondeur plutôt que la couleur.** Dans le noir, la caméra couleur ne voit rien. La profondeur de la Kinect voit la personne, immobile ou non, et ne voit pas la projection.
- **Un décor qui se corrige seul.** Le fond mémorisé se met à jour quand un point se révèle plus loin, pour qu'un objet déplacé ne devienne pas une fausse personne.
- **Le sol noir du hall.** Il absorbe l'infrarouge. Un sol sans mesure est tenu pour un sol lointain (`DECOR_LOIN`).
- **Mesurer la vraie cadence.** L'horloge de TouchDesigner avance même quand des images sont sautées. `pont/cadence.sh` compte les images réellement calculées.
- **Les sons.** Les ambiances sont fabriquées par synthèse (`03_Developpement/son/`) et bouclent sans couture. Les bulles de chaque décor sont accordées sur ré, fa dièse et la.
- **Le clap.** Un son compte comme un clap quand sa crête dépasse un seuil et vaut huit fois le bruit de fond des dernières secondes.

## Le chemin jusqu'ici

Le projet a changé trois fois de direction. Chaque étape est documentée.

| Période | Direction | Pourquoi elle a changé | Document |
|---|---|---|---|
| Septembre et octobre | Une webcam et un modèle de diffusion (StreamDiffusionTD) font pousser de la végétation sous les pas, au sol | La pousse générée n'était pas cohérente d'une image à l'autre | [Première direction](04_Documentation/Premiere-direction-vegetation-IA.md) |
| Novembre | Des lignes de lumière contournent les gens, l'eau vire à la lave selon l'affluence, des animaux de points à attraper | Au sol, l'ombre du visiteur coupait la projection. Au mur, attraper des animaux convenait mal | [Jeu des animaux](04_Documentation/Jeu-des-animaux.md), [Plan de portage](04_Documentation/Plan-de-portage-TouchDesigner.md) |
| Décembre | La fenêtre : le mur est une vitre, le corps est le spectacle | Version actuelle | Ce README |

La version du jeu des animaux, présentée aux enseignants, reste disponible sous l'étiquette git `jeu-des-animaux-18-nov`.

## Matériel

- MacBook Air M5, 16 Go
- Kinect v2 avec son adaptateur, branchée directement sur le Mac (un concentrateur USB fait décrocher la liaison)
- Projecteur 1920 × 1200, au mur
- Kinect posée sous l'écran, face au public, qui joue entre 1 et 6 m

## Lancer l'installation

Il faut TouchDesigner 2025 sur macOS. Le plugin [FreenectTD](https://github.com/stosumarte/FreenectTD) (LGPL-2.1) est fourni dans `03_Developpement/touchdesigner/Plugins/`.

1. Ouvrir `03_Developpement/touchdesigner/reflet_mac.toe`.
2. Dans le Textport, la zone de jeu vide :

```python
MODE = 'mur'; MIROIR = True; DISTANCE_MAX_MM = 6000; DISTANCE_DE_JEU_MIN_MM = 1000
exec(open(project.folder + '/tout_setup.py', encoding='utf-8').read())
```

3. Attendre dix secondes sans personne devant la Kinect : le décor se mémorise.

Le dossier `pont/` contient les outils de mesure et de tournage : cadence réelle, image d'un opérateur, film à plusieurs vues, journal d'un essai.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `01_Concept/` | Intention de départ |
| `02_Recherche/` | Recherche initiale |
| `03_Developpement/touchdesigner/` | Scripts qui construisent le réseau, projet `.toe`, pont de pilotage. Le [guide du dossier](03_Developpement/touchdesigner/README.md) classe les scripts par direction et marque ceux de la version finale |
| `03_Developpement/web/` | La version en ligne : le shader de l'aquarium porté en WebGL 2, le jeu des bulles, les sons. Voir son [guide](03_Developpement/web/README.md) |
| `03_Developpement/son/` | Fabrication des sons et banque de sons de l'installation |
| `04_Documentation/` | Recherches, analyses, maquettes de navigateur, captures |
| `PLAN.md`, `ROADMAP.md`, `SETUP.md` | Documents de la première direction (septembre et octobre), gardés comme trace |

## Travail avec Claude Code

Ce projet a été développé avec Claude Code, ce que le cours permet. Un pont (`pont/td.sh`) laisse l'assistant envoyer du Python à TouchDesigner et relire le résultat : images du mur, relevés du jeu, mesures du son. Les choix de direction, les essais devant l'écran et les jugements à l'œil et à l'oreille sont les miens.

## Licence

Code sous licence MIT, voir [LICENSE](LICENSE). Le plugin FreenectTD garde sa propre licence (LGPL-2.1). Une partie des sons courts vient de la banque d'earshot (MIT). La version en ligne charge MediaPipe (Apache 2.0) quand le visiteur choisit de jouer avec ses mains.
