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
- [ ] Window COMP branché sur un vrai projecteur
- [ ] Calibration : aligner la zone projetée avec la zone captée par la caméra

## Phase 3 — Matériel physique

- [ ] **Test sur mur avec le projecteur disponible** — en cours, vérifier si la boucle caméra/projecteur se manifeste avant d'investir dans l'IR
- [ ] Éclairage infrarouge + filtre passe-IR 850nm sur la caméra (si le test sur mur montre que c'est nécessaire, ou en prévision du passage au sol)
- [ ] Positionnement physique caméra/projecteur (hauteur, angle) pour l'installation finale au sol
- [ ] Test avec plusieurs personnes en mouvement réel

## Phase 4 — Finition

- [ ] Stabilité longue durée (heures sans crash)
- [ ] Documentation finale + procédure de lancement le jour J
- [ ] Plan B si un composant plante en live

---

## Journal des étapes

- **2026-09-22** — Pipeline Python de bout en bout validé sur PC de l'école (~2,3-2,4 FPS). Git initialisé, 4 commits. Masquage, bruit procédural, style cohérent tous validés visuellement.
