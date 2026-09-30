# Reflet

**Une webcam transforme le mouvement des passants en végétation générée par IA, projetée en temps réel au sol.**

![Python](https://img.shields.io/badge/Python-3.11%2F3.12-blue)
![TouchDesigner](https://img.shields.io/badge/TouchDesigner-2025-orange)
![Status](https://img.shields.io/badge/status-en%20d%C3%A9veloppement-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

TP de spécialisation multimédia, Cégep de Matane, dû décembre 2026. Une installation de projection interactive : là où une personne marche, des feuilles et des fleurs poussent sous ses pas, générées image par image par un modèle de diffusion, à partir de la trace laissée par son mouvement.

## Pipeline

```
Webcam
  │
  ▼
Extraction de mouvement (OpenCV, diff d'images + traînée avec feedback)
  │
  ▼
Génération IA (modèle de diffusion, prompts de saison)
  │
  ▼
TouchDesigner (composition, sortie)
  │
  ▼
Projecteur
```

Deux pipelines de génération coexistent dans ce projet :

| | Pipeline diffusers | Pipeline StreamDiffusionTD |
|---|---|---|
| Statut | Stable, solution de secours | **Retenu comme pipeline de production** |
| Vitesse | ~2,3-2,7 FPS | ~14,8 FPS |
| Intégration | Python autonome + Spout vers TouchDesigner | Natif dans TouchDesigner (TensorRT) |
| Modèle | SD-Turbo | SD-Turbo |

SDXL-Turbo a d'abord été testé pour StreamDiffusionTD (qualité visuelle jugée supérieure en comparaison directe), mais saturait toute la VRAM disponible (12 Go) pour un gain de vitesse presque nul par rapport au pipeline diffusers. Le cas d'usage réel (des motifs de feuilles générés sur une traînée de mouvement déjà bien définie par le masque) ne nécessitait pas la capacité de représentation complète d'un modèle XL. Le passage à SD-Turbo a donné un gain de vitesse marqué (~6x) avec une qualité jugée équivalente sur les prompts du projet, et une marge de VRAM confortable pour la stabilité longue durée visée en fin de projet.

## Fonctionnalités

- Extraction de mouvement en temps réel avec traînée à mémoire (feedback loop en numpy)
- Masquage : la génération IA reste confinée à la zone réellement parcourue, pas appliquée à l'image entière
- Bruit procédural composé sur la traînée avant diffusion, pour une texture plus détaillée
- Ancrage de style ("painterly organic texture") pour une cohérence visuelle d'une génération à l'autre
- Rotation de prompts par saison
- Sortie projecteur via TouchDesigner (Window COMP, écran étendu)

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

D'autres décisions du même genre sont documentées au fil du projet dans [ROADMAP.md](ROADMAP.md) et [tasks/lessons.md](../tasks/lessons.md).

## Installation

Voir [SETUP.md](SETUP.md) pour le pipeline diffusers (solution de secours), et [03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md](03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md) pour StreamDiffusionTD (pipeline de production), avec un script d'installation semi-automatisé qui détecte la VRAM disponible et choisit la bonne configuration.

## Captures

Installation de StreamDiffusionTD, une série de correctifs de dépendances documentés au fil de l'eau plutôt qu'une installation propre du premier coup :

<p>
  <img src="04_Documentation/erreurs-installation-streamdiffusiontd/01-erreur-onnxruntime-gpu-installateur-officiel.jpg" width="420" alt="Erreur onnxruntime-gpu dans l'installateur officiel">
  <img src="04_Documentation/erreurs-installation-streamdiffusiontd/02-etape3-pyyaml-python-osc-ok.jpg" width="420" alt="Dépendances manquantes comblées manuellement">
</p>

## Workflow avec Claude Code

Ce projet est suivi avec [Claude Code](https://claude.com/claude-code) comme assistant de développement, avec une discipline précise : un [`CLAUDE.md`](.claude/CLAUDE.md) qui pointe vers un contexte de projet tenu à jour, et un historique de commits qui explique le *pourquoi* des décisions techniques plutôt qu'un simple journal de fichiers modifiés.

Trois exemples concrets tirés de l'historique réel :

1. **Diagnostic d'un pipeline qui tourne mais ne produit rien.** StreamDiffusionTD affichait un flux actif (FPS mesuré, aucune erreur visible) mais la sortie restait noire dans TouchDesigner. En remontant la chaîne interne du composant nœud par nœud jusqu'au DAT responsable du transfert mémoire partagée, l'erreur exacte (`td.tdError: The first argument must be a NumPy array`) a été localisée à la ligne précise du callback fautif, plutôt que de conclure hâtivement à un problème de configuration général.

2. **Distinguer un vrai bug d'un faux positif auto-infligé.** Une commande de diagnostic censée lister les processus Python actifs semblait révéler une boucle de relance infinie (nouveaux PID à chaque vérification). Le vrai coupable : la commande de recherche elle-même contenait le texte recherché dans sa propre ligne de commande, et se détectait donc elle-même. Corrigé en filtrant explicitement par nom de processus (`python.exe`) plutôt que par simple correspondance de texte.

3. **Remonter à la cause plutôt que traiter le symptôme.** Un moteur TensorRT refusait de se charger avec `Invalid Engine`. Plutôt que de relancer la compilation en espérant que ça passe, le dossier du moteur a été inspecté directement : un build précédent, interrompu en plein milieu par une coupure de session, avait laissé un fichier `.engine` partiel sur le disque, jamais revérifié par l'outil au lancement suivant. Suppression ciblée du dossier concerné pour forcer une reconstruction propre.

## Licence

MIT — voir [LICENSE](LICENSE).
