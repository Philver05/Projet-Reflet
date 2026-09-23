# Projet Reflet — Suivi d'avancement

Mis à jour automatiquement à chaque étape complétée. Référence visuelle cible : [Reference-Video.md](04_Documentation/Reference-Video.md) (installation Market Hall, The Media Workshop).

---

## Phase 1 — Pipeline IA

- [x] Extraction de mouvement (webcam → diff → traînée avec feedback)
- [x] Génération IA (SD-Turbo) avec prompts de saisons
- [x] Masquage : la génération reste confinée à la trace du mouvement
- [x] Bruit procédural pour la texture/netteté
- [x] Style cohérent (ancrage "painterly organic texture")
- [x] StreamDiffusion + TensorRT installés et le moteur compilé avec succès via TouchDiffusion (olegchomp, gratuit) sur le laptop, dans `C:\TD-AI\TouchDiffusion\`. Moteur sd-turbo 512x512 prêt, **13 FPS attendus** (vs ~2,3 FPS avec le pipeline diffusers actuel).
- [x] `TouchDiffusion.tox` intégré dans `reflet.12.toe`, entrée connectée à la traînée de mouvement, image confirmée présente (512x512, contenu réel visible dans le composant).
- [ ] **BLOQUÉ** : "Load engine" échoue systématiquement avec `tdError: dataType must be numpy.uint8, numpy.uint16, numpy.float32` sur `top.cudaMemory()`, malgré résolution et format de pixel corrects confirmés. Persiste même après redémarrage complet de TD. Probablement un bug de compatibilité entre le driver GPU très récent (617.14) et TensorRT 9.0.1/TouchDiffusion (projet vieux de ~2 ans, "early testing phase"). Voir `tasks/lessons.md` pour le détail du diagnostic. À reprendre plus tard, éventuellement avec un driver différent ou une version plus récente du projet.

## Phase 2 — Sortie TouchDesigner

- [x] Réception Spout fonctionnelle
- [x] Réseau nettoyé (nœud dupliqué supprimé)
- [x] Window COMP branché sur un vrai projecteur (testé sur mur, écran étendu, Display=1)
- [ ] Calibration : aligner la zone projetée avec la zone captée par la caméra

## Phase 3 — Matériel physique

- [x] **Test sur mur avec le projecteur** — pas de boucle caméra/projecteur observée, image stable au repos.
- [x] **Test caméra pointée directement vers la zone projetée** (simulation approximative du cas sol) — bougé devant, puis arrêté : l'image redevient noire/stable, pas de boucle qui s'emballe. Hypothèse : notre FPS bas (~2) et le masquage (confine à noir hors mouvement) limitent le risque, contrairement au setup plus rapide de la référence.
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
