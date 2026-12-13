# La fenêtre, version en ligne

La même fenêtre que l'installation, jouable dans un navigateur : https://philver05.github.io/Projet-Reflet/

À la souris ou au doigt, la main remplace le corps : elle perce les bulles et déplace le point de vue. Avec « Jouer avec mes mains », la webcam suit les deux mains (21 points chacune) : elles deviennent des sculptures de lignes, percent les bulles qu'elles touchent, déplacent la perspective, et frapper dans ses mains lance l'onde de choc. Pincer attrape une bulle, qu'on déplace et qu'on lance en la lâchant ; un poing qui s'ouvre souffle les bulles autour. Une vignette montre où sont les mains dans le champ de la caméra, en traits, sans image. L'image de la caméra est traitée dans le navigateur et n'est envoyée nulle part.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `index.html`, `style.css` | La page, l'écran d'entrée, les trois outils |
| `js/shader.js` | Le shader de l'aquarium, porté de TouchDesigner (`fe_finale`) vers WebGL 2 |
| `js/jeu.js` | Les règles : bulles, série, bulle dorée, six décors, accueil, relances, supernova. Mêmes réglages que `fe_bulles_meneur` |
| `js/son.js` | Les sons (Web Audio) : une ambiance par décor, les notes de la série |
| `js/mains.js` | La webcam : suivi des mains par MediaPipe, chargé seulement à la demande |
| `js/main.js` | La boucle d'affichage, la main, l'œil, la résolution qui s'adapte à la machine |
| `sons/` | Les sons de l'installation, convertis en AAC |

## Différences avec le mur

- Devant un ordinateur on est assis : la webcam suit les mains, pas le corps entier. Elle ne mesure pas la profondeur, le relief des mains vient de leur forme.
- Le clap se fait en frappant dans ses mains devant la caméra, ou avec la barre d'espace.
- La lave à plusieurs personnes n'y est pas.

## L'essayer sur son ordinateur

```bash
python3 -m http.server 8792
```

Puis ouvrir http://localhost:8792 dans le navigateur. Aucune installation, aucune étape de construction.

La mise en ligne se fait toute seule à chaque envoi sur `master` (`.github/workflows/pages.yml`).

Le lien « Voir l'installation au mur » ouvre la vidéo dans la page (`js/mur.js`, `videos/installation-au-mur.mp4`), sans quitter l'aquarium.
