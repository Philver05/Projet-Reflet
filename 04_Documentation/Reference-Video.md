# Référence — The Media Workshop, installation "Market Hall"

Source : Instagram [@themediaworkshopltd](https://www.instagram.com/p/DY7ZWd3IOhh/), avec tristan.albon.
Studio pro, projection au sol interactive pour le lieu Market Hall (UK).
C'est la référence de résultat visé pour Projet Reflet — même catégorie exacte d'installation.

Images sauvegardées dans `04_Documentation/reference-video/`.

---

## Leur pipeline (transcript complet de la vidéo)

1. **Extraction de mouvement dans TouchDesigner** : dupliquer le flux caméra, décaler une version de quelques frames, soustraire les deux images → ne reste que ce qui bouge. **Identique à notre réseau** (`camera_1 → cache1 → cacheselect1 → sub1`).
2. **Traînée** : ajouter du feedback par-dessus pour créer une traînée qui persiste. **Identique à notre** `comp1 + feedback1 + levelfade1`.
3. **Pipeline d'effets custom** : flou, netteté, composition de bruit procédural par-dessus → transforme le mouvement simple en formes organiques.
4. **Génération IA** : ces formes nourrissent **StreamDiffusion à l'intérieur de TouchDesigner** (pas Python externe — eux utilisent l'intégration StreamDiffusion directement dans TD), avec des prompts pigés dans une table : "jungle leaves, granite textures, evolving ecosystems".
5. **Système de changement de prompts automatique** : indexage automatisé, contrôles OSC, changements de style aléatoires. Concept très proche de notre cycle de saisons (`SEASON_PROMPTS`, rotation toutes les 150s).
6. **Problème rencontré et solution — le plus important pour nous** : la caméra de capture de mouvement voyait les visuels projetés au sol, ce qui créait une boucle de feedback infinie (la caméra capte sa propre projection comme "mouvement"). Solution : éclairer l'espace en **infrarouge** et mettre un **filtre passe-IR 850 nanomètres** sur la caméra, qui élimine toute lumière visible (donc la projection) de ce que la caméra capte. La caméra ne voit alors que les personnes (réfléchissant l'IR), jamais l'image projetée.
7. Pas de lidar, pas de tracking humain — juste extraction de mouvement + éclairage infrarouge + diffusion + beaucoup d'expérimentation.

---

## ⚠️ Implication directe pour Projet Reflet

**On n'a pas encore ce problème parce qu'on teste sur PC avec juste une webcam et un écran/aperçu.** Mais dès qu'on passera à la vraie installation (webcam + projecteur pointant sur le même sol), **la caméra va voir la végétation IA projetée au sol et va la traiter comme du "mouvement"** → boucle infinie, image qui explose visuellement.

**À prévoir avant l'installation finale (pas urgent tant qu'on est sur PC de test) :**
- Éclairage infrarouge de la zone (lampes IR, ex. 850nm)
- Filtre passe-IR sur l'objectif de la webcam (élimine la lumière visible, donc la projection, du champ de vision de la caméra)
- Sans ça, il faudra une autre solution (ex. positionner la caméra pour qu'elle ne voie jamais la zone de projection, ce qui est plus limitant pour le placement du kiosque)

---

## Résultat visuel observé (captures dans `reference-video/`)

- Traînées de feuillage vert vif qui suivent les pas des gens au sol
- Fleurs bleues/jaunes qui poussent le long du mouvement
- Rendu "jungle leaves + granite" : mélange organique vert/bleu, texture presque cristalline
- Installation finale : motif floral coloré et peint (style impressionniste) projeté au sol dans un lieu industriel (briques, structure métallique)
- Le style est très saturé, coloré, organique — pas photoréaliste, plutôt peint/stylisé

C'est le niveau de qualité/style à viser une fois le pipeline stabilisé.
