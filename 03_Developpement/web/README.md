# La fenêtre, version en ligne

La même fenêtre que l'installation, jouable dans un navigateur : https://philver05.github.io/Projet-Reflet/

À la souris ou au doigt, la main remplace le corps : elle perce les bulles et déplace le point de vue. Avec « Jouer avec mon corps », la webcam remplace la Kinect : la silhouette devient la sculpture de lignes, la tête déplace la perspective, et les gestes percent les bulles (un corps immobile ne perce rien). L'image de la caméra est traitée dans le navigateur et n'est envoyée nulle part.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `index.html`, `style.css` | La page, l'écran d'entrée, les trois outils |
| `js/shader.js` | Le shader de l'aquarium, porté de TouchDesigner (`fe_finale`) vers WebGL 2 |
| `js/jeu.js` | Les règles : bulles, série, bulle dorée, six décors, accueil, relances, supernova. Mêmes réglages que `fe_bulles_meneur` |
| `js/son.js` | Les sons (Web Audio) : une ambiance par décor, les notes de la série |
| `js/corps.js` | La webcam : détourage par MediaPipe, chargé seulement à la demande |
| `js/main.js` | La boucle d'affichage, la main, l'œil, la résolution qui s'adapte à la machine |
| `sons/` | Les sons de l'installation, convertis en AAC |

## Différences avec le mur

- Une webcam ne mesure pas la profondeur. Le relief de la sculpture vient de la forme de la silhouette, et la tête ne déplace l'œil que de gauche à droite et de haut en bas.
- Le clap est remplacé par la barre d'espace.
- La lave à plusieurs personnes n'y est pas.

## L'essayer sur son ordinateur

```bash
python3 -m http.server 8792
```

Puis ouvrir http://localhost:8792 dans le navigateur. Aucune installation, aucune étape de construction.

La mise en ligne se fait toute seule à chaque envoi sur `master` (`.github/workflows/pages.yml`).
