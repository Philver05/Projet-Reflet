# Projet Reflet — Explication du pipeline (version simple)

Auteur : Philippe Verlain Ondo Effoua  
Cégep de Matane · 2026

---

## C'est quoi le projet en une phrase ?

Une caméra filme les gens qui bougent. Une IA transforme ce mouvement en végétation des 4 saisons projetée au sol.

---

## Le pipeline complet

```
Webcam
  ↓
TouchDesigner  →  extrait le mouvement + crée une traînée
  ↓
Python (SD-Turbo)  →  transforme la traînée en végétation IA
  ↓
TouchDesigner  →  reçoit l'image IA
  ↓
Projecteur
```

---

## Ce que fait TouchDesigner (étape par étape)

### 1. Capturer le mouvement

**Nodes impliqués :** `camera_1` → `cache1` → `cacheselect1` → `sub1`

- `camera_1` : capte l'image de la webcam en direct
- `cache1` : garde en mémoire les dernières images
- `cacheselect1` : reprend l'image d'il y a 6 frames (un instant dans le passé)
- `sub1` (Subtract) : soustrait l'image passée de l'image actuelle  
  → **Résultat : seul ce qui a bougé reste visible. Tout ce qui est immobile disparaît.**

### 2. Amplifier et lisser le mouvement

**Nodes impliqués :** `level1` → `blur1`

- `level1` (Brightness × 3) : rend le mouvement plus lumineux et visible
- `blur1` : adoucit les contours pour un rendu plus organique

### 3. Créer la traînée lumineuse (feedback loop)

**Nodes impliqués :** `comp1` → `feedback1` → `levelfade1` → retour vers `comp1`

C'est la partie la plus importante. Elle fonctionne comme un miroir qui se souvient.

- `comp1` (Add) : additionne le mouvement actuel + la traînée de l'image précédente
- `feedback1` : garde le résultat de `comp1` pendant 1 frame (introduit le délai)
- `levelfade1` (Brightness × 0.85) : réduit la traînée à 85% de sa luminosité → elle s'efface progressivement

**En termes simples :** chaque frame, la traînée passée est un peu plus sombre. Si tu arrêtes de bouger, la traînée disparaît en quelques secondes.

### 4. Envoyer le signal vers Python

**Nodes impliqués :** `null1` → `MotionMask` (Syphon/Spout Out)

- `null1` : point de sortie propre du patch TD
- `MotionMask` : envoie l'image vers Python via **Spout** (partage de texture GPU, sans perte de qualité, sans délai)

---

## Ce que fait Python

### Recevoir, transformer, renvoyer

Le script `main.py` fait trois choses :

1. **Reçoit** l'image "MotionMask" depuis TouchDesigner via Spout
2. **Passe** cette image dans SD-Turbo avec un prompt de saison  
   → L'IA transforme les traînées de mouvement en végétation (feuilles, fleurs, neige...)
3. **Renvoie** l'image générée vers TouchDesigner via Spout

### Les prompts de saisons

8 prompts en rotation automatique (toutes les 2-3 minutes) :

| Moment | Prompt |
|--------|--------|
| Hiver | `snow on bare branches, frozen ground, white landscape` |
| Hiver → Printemps | `first buds, melting snow, pale green shoots` |
| Printemps | `fresh green leaves, flowers blooming, soft light` |
| Printemps → Été | `lush vegetation, dense foliage, warm colors` |
| Été | `jungle leaves, tropical plants, deep green` |
| Été → Automne | `leaves turning orange, golden light, first fall` |
| Automne | `red and orange leaves, fallen leaves on ground` |
| Automne → Hiver | `bare branches, last leaves, cold gray sky` |

### L'intensité du mouvement

Plus les gens bougent beaucoup → le paramètre `strength` de SD-Turbo augmente → l'IA transforme davantage l'image.  
Peu de mouvement → `strength` faible → l'image reste proche de l'entrée.

---

## Ce que fait TouchDesigner (partie sortie)

TouchDesigner reçoit l'image générée par Python (via Spout In) et l'envoie au projecteur.

---

## Vocabulaire technique simplifié

| Terme | Explication simple |
|-------|-------------------|
| Spout | Système qui partage une image entre deux logiciels sur le même PC, via la carte graphique, sans délai |
| SD-Turbo | Modèle d'intelligence artificielle qui transforme une image en une autre selon une description textuelle |
| Feedback loop | Boucle où la sortie d'un nœud revient en entrée du même nœud — crée l'effet de traînée |
| TOP | Type de nœud dans TouchDesigner qui traite des images (Texture OPerator) |
| Strength (0 à 1) | Paramètre SD-Turbo : 0 = image identique, 1 = image complètement réinventée |

---

## État d'avancement

| Étape | Statut |
|-------|--------|
| Extraction du mouvement (TD) | ✅ Fait |
| Traînée feedback (TD) | ✅ Fait |
| Envoi vers Python via Spout | ✅ Fait |
| Script Python main.py | 🔲 À faire |
| Réception retour dans TD | 🔲 À faire |
| Connexion projecteur | 🔲 À faire |
| Prompts 4 saisons | 🔲 À faire |

---

*Ce document est mis à jour au fur et à mesure du développement.*
