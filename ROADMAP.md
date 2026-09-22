# Projet Reflet — Suivi d'avancement

Mis à jour automatiquement à chaque étape complétée. Référence visuelle cible : [Reference-Video.md](04_Documentation/Reference-Video.md) (installation Market Hall, The Media Workshop).

---

## Phase 1 — Pipeline IA

- [x] Extraction de mouvement (webcam → diff → traînée avec feedback)
- [x] Génération IA (SD-Turbo) avec prompts de saisons
- [x] Masquage : la génération reste confinée à la trace du mouvement
- [x] Bruit procédural pour la texture/netteté
- [x] Style cohérent (ancrage "painterly organic texture")
- [ ] StreamDiffusion (cohérence entre frames, moins de scintillement) — après solidification de la base
- [ ] TensorRT (vitesse) — optionnel, après StreamDiffusion

## Phase 2 — Sortie TouchDesigner

- [x] Réception Spout fonctionnelle
- [x] Réseau nettoyé (nœud dupliqué supprimé)
- [x] Window COMP branché sur un vrai projecteur (testé sur mur, écran étendu, Display=1)
- [ ] Calibration : aligner la zone projetée avec la zone captée par la caméra

## Phase 3 — Matériel physique

- [x] **Test sur mur avec le projecteur** — pas de boucle caméra/projecteur observée, image stable au repos. Mais probablement parce que la caméra n'est pas orientée directement vers le mur (angle différent du cône de projection). Ne valide PAS encore le cas du sol.
- [ ] **Retester spécifiquement en configuration sol** (caméra en surplomb, plafond, pointant droit vers le bas sur la même zone que le projecteur) — c'est cette configuration précise qui pose problème dans la référence, pas le mur.
- [ ] Éclairage infrarouge + filtre passe-IR 850nm sur la caméra (à réévaluer selon le résultat du test au sol)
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
