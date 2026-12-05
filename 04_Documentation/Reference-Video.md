# Référence — The Media Workshop, installation "Market Hall"

Source : Instagram [@themediaworkshopltd](https://www.instagram.com/p/DY7ZWd3IOhh/), avec tristan.albon.
Studio pro, projection au sol interactive pour le lieu Market Hall (UK).
C'est la référence de résultat visé pour Projet Reflet — même catégorie exacte d'installation.

Les captures de cette vidéo restent hors du dépôt public, par respect des droits de ses auteurs.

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

## Résultat visuel observé

- Traînées de feuillage vert vif qui suivent les pas des gens au sol
- Fleurs bleues/jaunes qui poussent le long du mouvement
- Rendu "jungle leaves + granite" : mélange organique vert/bleu, texture presque cristalline
- Installation finale : motif floral coloré et peint (style impressionniste) projeté au sol dans un lieu industriel (briques, structure métallique)
- Le style est très saturé, coloré, organique — pas photoréaliste, plutôt peint/stylisé

C'est le niveau de qualité/style à viser une fois le pipeline stabilisé.

---

## Captures techniques complémentaires (revisionné le 30 sept 2026)

En plus des captures de résultat visuel ci-dessus, ces frames montrent directement leur réseau TouchDesigner et leur matériel :

- `06-reseau-td-extraction-mouvement.jpg` — le réseau complet : `lfo1 → circle1 → cache1/cacheselect1 → sub1 → null1 → feedback1 → level1 → comp1 → out1`. Confirme le pattern qu'on utilise nous-mêmes.
- `07-composition-bruit-td.jpg` — ils utilisent un TOP `Noise` natif de TouchDesigner pour le bruit procédural, alors qu'on génère le nôtre à la main en numpy (multi-octaves, sans dépendance). Les deux approches sont valables ; la nôtre reste pertinente puisque notre extraction de mouvement est déjà en Python.
- `08-table-prompts-rotation.jpg` — leur table de prompts (Dartmoor, abstract, vibrant, etc.) pilotée par indexation automatisée + OSC. StreamDiffusionTD expose justement des contrôles OSC (confirmé dans nos propres logs de session), une piste pour remplacer notre rotation de saisons codée en dur par un système piloté depuis TD si on veut aller plus loin.
- `09-filtre-ir-850nm-physique.jpg` — le filtre passe-IR 850nm concret, un petit accessoire clipsé sur l'objectif de la caméra. Confirme que ce n'est pas un gros montage, juste un filtre optique à installer avant la projection finale.
- `10-pas-de-lidar-vision-mouvement.jpg` — confirmation visuelle qu'ils n'utilisent aucun capteur de profondeur ni tracking, juste la vision par ordinateur basique (soustraction d'image). Notre approche minimaliste est donc la bonne direction, pas une simplification excessive.
- `11-resultat-final-installation.jpg` — vue d'ensemble du lieu avec le rendu final projeté au sol, pour le niveau d'ambition global de l'installation.

---

## Revisionnage en haute résolution (30 sept 2026, soir) : ce qui est réutilisable chez nous

Vidéo revue en 1024 px de large pour lire les noms de nodes et le texte affiché à l'écran.

- `12-chaine-effets-formes-organiques-bruit.jpg` — leur chaîne d'effets juste avant StreamDiffusion : `level10 → blur3 → blur3 → level12`. Ils floutent la traînée puis remontent le contraste avec un Level, ce qui transforme une silhouette découpée en blobs blancs arrondis aux bords nets (« organic shapes »). Ensuite, un `noise1` (Noise TOP) est composité dans ce blob (`comp2`) : StreamDiffusion reçoit une forme organique remplie d'un bruit multicolore, pas une silhouette blanche plate. **Écart avec notre pipeline TD** : `MotionMask` entre brut dans StreamDiffusionTD. Le bruit procédural de notre pipeline Python (`procedural_noise`) n'a jamais été reproduit côté TD.
- `13-table-prompts-texte.jpg` — leur table de prompts lisible dans un éditeur. Prompts longs et descriptifs, tous axés prairies de fleurs sauvages britanniques, avec des termes récurrents : vue du dessus (« top-down perspective / camera angle »), couverture organique continue, pétales très détaillés, lumière douce et uniforme, espacement clair entre les grappes, douceur picturale sur base photoréaliste. Plusieurs dépassent la limite de 77 tokens de CLIP et sont donc tronqués par le modèle : la fin de ces prompts n'a pas d'effet.
- `14-generation-sur-fond-noir.jpg` — leur sortie brute : des grappes de fleurs isolées sur fond noir, avec tiges, qui suivent la forme du blob. Même logique que notre fond noir + masquage.
- `15-timer-count-streamdeck-osc.jpg` — leur changement de prompt : des `Timer CHOP` (états ready/running/done) qui incrémentent des `Count CHOP` servant d'index dans la table, plus un Stream Deck (Elgato) qui déclenche des changements de style en direct via OSC. Équivalent sans matériel : un `Keyboard In CHOP`.
