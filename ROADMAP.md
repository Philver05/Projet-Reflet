# Projet Reflet — Suivi d'avancement

Mis à jour automatiquement à chaque étape complétée. Référence visuelle cible : [Reference-Video.md](04_Documentation/Reference-Video.md) (installation Market Hall, The Media Workshop).

---

## Phase 1 — Pipeline IA

- [x] Extraction de mouvement (webcam → diff → traînée avec feedback)
- [x] Génération IA (SD-Turbo) avec prompts de saisons
- [x] Masquage : la génération reste confinée à la trace du mouvement
- [x] Bruit procédural pour la texture/netteté
- [x] Style cohérent (ancrage "painterly organic texture")
- [x] **Tentative 1 (abandonnée)** : StreamDiffusion + TensorRT via TouchDiffusion (olegchomp, outil communautaire gratuit) sur le laptop. Moteur compilé avec succès (13 FPS attendus), mais bloqué à la toute dernière étape : `top.cudaMemory()` refusait systématiquement de charger le moteur (`tdError: dataType must be numpy.uint8, numpy.uint16, numpy.float32`), malgré un diagnostic complet (résolution, format pixel, contenu réel de l'image, redémarrage complet de TD). Suspect : incompatibilité entre le driver GPU récent et TensorRT 9.0.1 sur un projet vieux de ~2 ans, jamais résolu. Abandon au profit de l'outil payant ci-dessous.
- [x] **Tentative 2 (réussie)** : StreamDiffusionTD (DotSimulate, Patreon), architecture équivalente mais activement maintenue (CUDA 12.8, TensorRT 10.x). Installation combinant l'installeur intégré à TD et une série de correctifs manuels pour des dépendances que cet installeur ne pose pas (voir `tasks/lessons.md` pour le détail : modules manquants, version `onnxruntime-gpu` inexistante sur PyPI, bug d'affichage bloquant le téléchargement du modèle, téléchargement de modèle interrompu laissant un fichier de config manquant, taille de lot GPU non exposée dans l'interface).
- [x] **Streaming confirmé avec image réellement générée** sur deux machines :
  - Laptop (RTX 3060 Laptop, 6 Go de VRAM) : nécessite le modèle allégé `sd-turbo` et une réduction du paramètre `max_batch_size` (4→1, modifié directement dans le code source, non exposé dans l'UI de TD), sinon la VRAM sature à 6.0/6.0 Go et le serveur s'arrête après quelques secondes.
  - PC de l'école (RTX 3060 desktop, 12 Go de VRAM) : garde le modèle complet `sdxl-turbo` sans modification, streaming stable à ~2,5-8 FPS (le FPS monte progressivement en warmup), largement au-dessus des ~2,3-2,7 FPS du pipeline diffusers actuel.
  - Guide d'installation reproductible écrit : [`03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md`](03_Developpement/GUIDE-Installation-StreamDiffusionTD-PC-Ecole.md).
- [x] **Pipeline complet validé sur le PC de l'école** : `MotionMask` rebranché en entrée de StreamDiffusionTD, prompt de saison réel appliqué (remplace le "default fancy banana" de test). Webcam bloquée côté TouchDesigner malgré un fonctionnement normal dans l'app Caméra Windows : cause identifiée, le réglage Windows "Autoriser les applications de bureau à accéder à la caméra" était désactivé (TouchDesigner est une application de bureau classique, contrairement à l'app Caméra qui est une app Store/UWP avec ses propres permissions). Une fois corrigé, génération confirmée en réaction directe au mouvement réel (silhouette visible dans la traînée), streaming stable ~2,1-2,3 FPS.
- [x] **Décision initiale (révisée depuis) : StreamDiffusionTD retenu comme pipeline de production.** Comparaison visuelle directe des deux pipelines sur le PC de l'école : qualité supérieure avec StreamDiffusionTD (SDXL-Turbo, 2,6 milliards de paramètres) contre le pipeline diffusers (SD-Turbo, moins d'1 milliard), malgré un FPS légèrement inférieur (~2,1-2,3 contre ~2,3-2,7). Le pipeline diffusers reste documenté et fonctionnel en solution de secours, pas supprimé.
- [x] **Décision finale : StreamDiffusionTD avec `sd-turbo` (pas `sdxl-turbo`).** Remise en question du choix ci-dessus : le cas d'usage (motifs de feuilles sur une traînée déjà bien définie par le masque) ne nécessite pas la capacité de représentation complète de SDXL, et `sdxl-turbo` saturait toute la VRAM (12.0/12.0 Go) pour un FPS à peine meilleur que le pipeline diffusers. Avec `sd-turbo` : **14,8 FPS** (contre ~2,1-2,5 avec `sdxl-turbo`), VRAM à ~1,6/12 Go (marge de sécurité importante pour la stabilité longue durée visée en Phase 4), qualité visuelle jugée équivalente par Philippe sur les prompts de feuilles. Moteur compilé et validé sur le PC de l'école ; à reproduire sur le laptop si besoin (déjà la config utilisée là-bas pour raison de VRAM, donc déjà alignée).

## Phase 2 — Sortie TouchDesigner

- [x] Réception Spout fonctionnelle
- [x] Réseau nettoyé (nœud dupliqué supprimé)
- [x] Window COMP branché sur un vrai projecteur (testé sur mur, écran étendu, Display=1)
- [x] **Nouveau Window COMP dédié (`window1`) créé directement dans `project1`, connecté à la sortie de StreamDiffusionTD** (`StreamDiffusionTD/out1`), plutôt que de réutiliser `perform1` (au niveau racine, plus risqué à éditer — voir leçon ci-dessous). Projection murale réelle confirmée fonctionnelle avec ce pipeline.
- [x] Calibration : caméra et projecteur côte à côte, même angle → pas de vraie correction de perspective nécessaire, juste un cadrage. Considérée suffisante pour la phase de test actuelle ; l'ajustement fin (bordures de fenêtre, plein écran pixel-perfect) reporté à la finition (Phase 4).

## Phase 3 — Matériel physique

- [x] **Test sur mur avec le projecteur** — pas de boucle caméra/projecteur observée, image stable au repos.
- [x] **Test caméra pointée directement vers la zone projetée** (simulation approximative du cas sol) — bougé devant, puis arrêté : l'image redevient noire/stable, pas de boucle qui s'emballe. Hypothèse initiale : notre FPS bas (~2) et le masquage (confine à noir hors mouvement) limitent le risque, contrairement au setup plus rapide de la référence.
- [x] **Retest avec le pipeline StreamDiffusionTD (14,8 FPS, 6x plus rapide)** : caméra fixée directement sur la zone projetée sur le mur, résultat **toujours stable, pas de boucle**. L'hypothèse initiale ("FPS bas limite le risque") ne tenait plus avec un pipeline aussi rapide, mais la vraie protection semble être le masquage : une image projetée qui ne change pas d'une frame à l'autre ne produit pas de signal de mouvement par soustraction, donc pas de rétroaction, indépendamment de la vitesse du pipeline. Bon signe pour se passer du filtre IR, mais toujours pas une garantie en configuration sol réelle (angle/distance/luminosité différents).
- [ ] **Test définitif en vraie configuration sol** (caméra en surplomb réel, plafond, distance/angle/luminosité ambiante de l'installation finale) — le test actuel est encourageant mais approximatif, pas encore une garantie.
- [ ] Éclairage infrarouge + filtre passe-IR 850nm sur la caméra — semble moins urgent vu les 2 tests positifs, à garder en solution de secours si le test définitif au sol montre un problème
- [ ] Positionnement physique caméra/projecteur (hauteur, angle) pour l'installation finale au sol
- [ ] Test avec plusieurs personnes en mouvement réel

## Phase 4 — Finition

- [ ] Stabilité longue durée (heures sans crash)
- [ ] Documentation finale + procédure de lancement le jour J
- [ ] Plan B si un composant plante en live

---

## Journal des étapes

- **2026-09-22** — Pipeline Python de bout en bout validé sur PC de l'école (~2,3-2,4 FPS). Git initialisé, 4 commits. Masquage, bruit procédural, style cohérent tous validés visuellement.
- **2026-09-22** — Premier test avec vrai projecteur, projection sur mur. Window COMP fonctionnel. Pas de boucle caméra/projecteur observée — à retester en configuration sol avant de conclure qu'on n'a pas besoin d'IR.
- **2026-09-22** — Caméra pointée directement vers la zone projetée + mouvement réel testé : pas de boucle, image redevient stable au repos. Résultat encourageant pour se passer du filtre IR, mais pas encore testé en vraie config sol (angle/distance/luminosité réels).
- **2026-09-22** — StreamDiffusion + TensorRT installés (TouchDiffusion, gratuit) sur le laptop après plusieurs bugs de compatibilité (driver GPU rétrogradé par erreur puis réparé, numpy, polygraphy manquant puis incompatible, un patch de code appliqué). Moteur compilé avec succès : 13 FPS attendus pour sd-turbo 512x512.
- **2026-09-23/24** — Abandon de TouchDiffusion (bloqué sur `cudaMemory()`, non résolu). Passage à StreamDiffusionTD (DotSimulate, payant). Longue série de dépendances manquantes comblées une à une (pyyaml, python-osc, le paquet streamdiffusion lui-même, diffusers via un fork Git, transformers, diffusers-ipadapter). Version `onnxruntime-gpu==1.24.3` demandée par le projet introuvable sur PyPI, remplacée par `1.24.4`. Bug tqdm corrigé (barres de progression désactivées, car elles font planter le processus quand TD le lance en sous-processus). Un téléchargement de modèle interrompu par une coupure de session a laissé un fichier de config manquant, récupéré ensuite. **Premier streaming réussi avec image réellement générée** sur le laptop après avoir réduit `max_batch_size` à 1 et basculé sur `sd-turbo` (6 Go de VRAM insuffisants pour `sdxl-turbo` même optimisé).
- **2026-09-24** — Installation reproduite sur le PC de l'école (RTX 3060 desktop, 12 Go de VRAM) en suivant un guide écrit à partir de tous les correctifs du laptop. L'installeur intégré à TD a lui-même buté sur le pin de version `onnxruntime-gpu` cassé, contourné avec le même correctif manuel. Grâce à la VRAM plus généreuse, `sdxl-turbo` tourne sans modification du code, streaming stable confirmé.
- **2026-09-30** — Pipeline complet validé (mouvement réel → génération) sur le PC de l'école. Comparaison directe `sdxl-turbo` vs `sd-turbo` dans StreamDiffusionTD : `sd-turbo` retenu comme config finale (14,8 FPS contre 2,1-2,5, VRAM libérée, qualité jugée équivalente sur les prompts de feuilles). Premier branchement réel sur le projecteur physique avec ce pipeline (nouveau `window1` dans `project1`, plus simple à maintenir que `perform1` au niveau racine). Retest du risque de boucle caméra/projecteur avec ce pipeline 6x plus rapide : toujours stable, confirme que c'est le masquage (pas le FPS) qui protège contre la boucle.
- **2026-09-28** — Pipeline StreamDiffusionTD complet validé de bout en bout sur le PC de l'école : traînée de mouvement rebranchée, prompt de saison appliqué, webcam débloquée côté TouchDesigner (permission Windows "applications de bureau" désactivée). Génération confirmée en réaction au mouvement réel, streaming stable ~2,1-2,3 FPS.
- **2026-09-28** — **Décision de pipeline de production : StreamDiffusionTD.** Comparaison visuelle directe des deux pipelines sur le PC de l'école : qualité supérieure avec StreamDiffusionTD (SDXL-Turbo, 2,6 milliards de paramètres) par rapport au pipeline diffusers (SD-Turbo, moins d'1 milliard), malgré un FPS légèrement inférieur (~2,1-2,3 contre ~2,3-2,7). Le pipeline diffusers reste en solution de secours documentée, pas supprimé.
