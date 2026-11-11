# Plan de portage de « lignes.html » vers TouchDesigner

Ce plan a été établi le mercredi 11 novembre 2026, pour une remise le samedi 28 novembre 2026. Il s'appuie sur `04_Documentation/simulations/lignes.html`, sur `PLAN.md`, sur `.claude/primer-local.md`, sur `04_Documentation/Lecons-apprises.md` et sur les scripts de `03_Developpement/touchdesigner/`.

## Ce qu'on sait déjà du projet de l'école

Ces informations viennent du fichier `03_Developpement/touchdesigner/reflet.toe` présent sur GitHub (enregistré le 10 novembre à 14 h 43), ouvert sur le Mac avec `toeexpand`. Le vrai fichier de travail, `reflet.45.toe`, n'est pas sur GitHub : il peut contenir des changements des 2 et 4 novembre que cette lecture ne voit pas.

- **TouchDesigner** : build 2025.33230, sous Windows 10.
- **StreamDiffusionTD** : le paramètre `Txversion` indique 0.3.1. Le modèle est `stabilityai/sd-turbo`, en 768×640, avec TensorRT, et le ControlNet est désactivé.
- **Caméra** : une Logitech C505 HD (`camera_1`).
- **Chaîne de détection** : `camera_1` va dans `aligne` (redressement), puis `sub1` soustrait l'image précédente (`cacheselect1`), puis `level1`, `blur1`, `comp1`, `null1` et enfin `MotionMask`. C'est bien une différence d'images : une personne immobile en disparaît.
- **Chaîne de sortie** : `gel` et `revele_affiche` vont dans `comp2`, puis `halo`. `sortie` additionne `halo` et `pol_eclat` en 1280×720. `window1` affiche `sortie` sur l'écran numéro 1.

Conséquence pour le portage : le nouveau réseau se branche après `aligne` pour la détection, et il suffit de changer le paramètre `winop` de `window1` pour basculer de l'ancien rendu au nouveau, puis revenir en arrière.

## Ce que `verif_setup.py` a confirmé à l'école le 11 novembre

Le script a tourné sans erreur sur le PC de l'école. Ces résultats remplacent les points marqués [À VÉRIFIER] plus bas.

- **Le fichier de travail est `reflet.46.toe`**, et non plus le 45. Une copie identique (513 Ko) est dans `03_Developpement/touchdesigner/sauvegardes/`.
- **Logiciels** : TouchDesigner 2025.33230, Python 3.11.15, NumPy 2.1.2, **OpenCV 4.11.0 disponible** (`import cv2` fonctionne). La cadence du projet est de 60.
- **Carte graphique** : RTX 3060 de 12 Go, dont **9,7 Go déjà occupés** au moment du test. Il reste donc environ 2,5 Go pour le nouveau rendu tant que StreamDiffusionTD est chargé.
- **Écrans** : deux écrans en 1920×1080. Le projecteur est en 16:9, donc la sortie se fait en 1280×720.
- **Opérateurs** : `blobtrackTOP`, `glslTOP`, `feedbackTOP`, `scriptCHOP`, `choptoTOP`, `renderTOP`, `constantMAT` et `glslMAT` sont tous présents.
- **Caméra : à vérifier.** `camera_1`, `aligne` et `sub1` sortaient en 128×128 pendant le test. C'est la taille d'une entrée vidéo qui ne reçoit pas d'image. Soit la caméra n'était pas branchée, soit elle était prise par un autre logiciel.

Noms de paramètres confirmés, à utiliser tels quels dans les scripts :

| Opérateur | Paramètres |
|---|---|
| GLSL TOP, format | `format`, avec les valeurs `rgba16float` et `rgba32float` |
| GLSL TOP, uniformes | `vec0name`, `vec0valuex`, `vec0valuey`, `vec0valuez`, `vec0valuew`, et `const0name`, `const0value` |
| GLSL TOP, entrées et taille | `inputfiltertype`, `inputextenduv`, `inputextendw`, `filtertype`, `outputresolution`, `resolutionw`, `resolutionh`, `outputaspect` |
| Feedback TOP | `top`, `reset`, `resetpulse` |
| Constant MAT, mélange | `blending`, `srcblend`, `destblend`, `blendop`, `depthtest`, `depthwriting` |
| Script CHOP | `callbacks`, `timeslice`, `modoutsidecook` |

## 0. Les six décisions qui structurent le plan

1. **Le nouveau réseau vit dans un conteneur à part** (`/project1/lignes`), à l'intérieur du projet `reflet.45.toe`. On réutilise la caméra (`camera_1`), le redressement (`aligne`), la sortie (`window1`) et `StreamDiffusionTD`. L'ancien réseau reste intact, et un seul paramètre de `window1` permet de revenir en arrière.
2. **La version présentable arrive avant le vrai fluide.** Un « courant calculé » remplace d'abord la simulation : la dérive de gauche à droite, plus un écoulement qui contourne chaque personne, le tout dans un seul GLSL TOP sans mémoire. Les lignes s'écartent ainsi devant les gens dès la deuxième séance. Le fluide de la maquette (18 itérations de pression) vient ensuite, en option, avec un interrupteur pour comparer.
3. **Les lignes ont seulement besoin d'un masque, pas d'identités.** Seuls la fleur et la faune ont besoin de positions individuelles. Si le suivi des personnes échoue, les lignes, la chaleur et la finition fonctionnent quand même.
4. **La logique va en Python, l'image en GLSL.** Le suivi, les fleurs et la faune sont écrits en Python dans des Script CHOP. Les images sont produites par des GLSL TOP. Les données passent de l'un à l'autre par de petites textures flottantes (CHOP to TOP), comme le projet le fait déjà avec `pol_temps` et `org_energie`.
5. **La faune et les fleurs sont dessinées dans un GLSL TOP plein écran qui parcourt une liste.** On ne dessine pas de « points géants » comme dans la maquette. Chaque pixel teste d'abord sa distance à chaque animal et ne calcule la forme complète que s'il est assez proche. Il n'y a donc ni géométrie, ni GLSL MAT, ni taille maximale de point.
6. **La fleur de l'IA existe à deux niveaux.** Au niveau 1, une banque d'images fixes est générée par StreamDiffusionTD à l'école, puis tirée au hasard. Au niveau 2, une génération en direct est figée par le principe de `gel_setup.py`. La fleur dessinée par shader reste toujours dessous, et c'est elle qui s'affiche si l'IA manque.

## 1. Le temps réellement disponible

- Les séances qui restent sont le lundi 16 (15 h 20 à 18 h), le mardi 17 (14 h 25 à 17 h 05), le mercredi 18 (12 h 35 à 15 h 15), le lundi 23, le mardi 24 et le mercredi 25 novembre. **Cela fait 6 séances certaines, soit environ 16 heures, et environ 13 h 30 utiles** une fois retirés le lancement et la fin de séance (20 à 25 minutes chacune).
- La séance d'aujourd'hui, mercredi 11 de 12 h 35 à 15 h 15, compte en plus si elle n'a pas encore eu lieu. Elle sert alors aux vérifications de la section 6. Sinon, ces vérifications prennent la première heure du lundi 16.
- Le mercredi 25 est réservé à la répétition et au tournage. **Il reste donc 5 séances de construction.**
- La marge vient de trois sources : une place « au choix » le mardi 24 qu'on peut sacrifier, la demande d'un accès au local hors cours (jeudi 19 ou vendredi 20, à demander aujourd'hui), et les scripts préparés à distance entre les séances.
- Le laptop Windows qui a servi en octobre (RTX 3060, StreamDiffusionTD en 512×512) pourrait servir de deuxième banc d'essai s'il est toujours disponible. [À VÉRIFIER avec Philippe]

## 2. Tableau de correspondance

La sortie fait 1280×720 si le projecteur est en 16:9, ou 1280×800 s'il est en 16:10. Elle est lue dans `monitors` comme le fait `pollen_setup.py`, et la licence Non-Commercial plafonne toute image à 1280 pixels de côté.

| Bloc de la maquette | Ce qu'il fait | Réalisation dans TouchDesigner | Résolution et format |
|---|---|---|---|
| Visiteurs (`souris`, `marcheurs`) | Ils donnent la position et la vitesse des personnes. | `aligne` passe dans un Resolution TOP, puis dans un GLSL TOP qui floute et seuille (`suivi_masque`). Un Script CHOP `suivi` découpe ensuite le masque en personnes avec `cv2.connectedComponentsWithStats` ou le Blob Track TOP, les apparie d'une image à l'autre, lisse leur vitesse et garde la mémoire des immobiles. Un CHOP to TOP produit enfin `visiteurs`. Une option `SIMULATION` reprend les deux marcheurs de la maquette. | Le masque fait 160×90 en 8 bits. `visiteurs` fait 8×2 en rgba32float (ligne 0 : x, y, vx, vy ; ligne 1 : présent, immobile, durée, identifiant). |
| Courant calculé (nouveau, pour le jalon) | Il remplace le fluide au début : dérive, contournement de chaque personne, bruit tournant lent. | Un seul GLSL TOP `courant` lit `visiteurs` avec `texelFetch` dans une boucle de 8. | 512×288 en rgba16float. |
| Fluide (`eau.avancer`) | Il calcule l'advection, le rotationnel, le confinement de vorticité, la divergence, la pression et le gradient. | Une chaîne de GLSL TOP avec deux Feedback TOP, l'un pour la vitesse, l'autre pour la pression qui repart de l'image précédente. Les 18 itérations de pression deviennent 18 nœuds créés par une boucle Python. Un Switch TOP `vitesse_choix` bascule entre `courant` et `fluide`. | 512×288 en rgba16float. Les vitesses sont bornées pour éviter les valeurs infinies. |
| Obstacles (`ecrireObstacles`, `ecrireCourants`) | Chaque visiteur pousse l'eau, et trois courants invisibles la brassent. | Ils sont calculés dans le premier shader du fluide (`fl_obstacles`), qui lit `visiteurs` et calcule les trois courants à partir du temps. | 512×288 en rgba16float. |
| Grains (`plancton`) | Ils déplacent 70 000 positions avec le fluide. | Le GLSL TOP `grains_etat` passe par un Feedback TOP et lit son état avec `texelFetch`. Un pixel dont l'alpha vaut 0 est réensemencé, ce qui remplace `uDepart`. Le GLSL TOP `grains_teinte` donne la couleur et la taille de chaque grain. | `grains_etat` fait 320×220 en **rgba32float** (70 400 grains). `grains_teinte` fait 320×220 en rgba16float. |
| Lignes (`lignes.tracer`) | Elles dessinent les grains dans une image qui s'efface de 5 % par image. | Un Geometry COMP instancie un Rectangle SOP 70 400 fois. Les positions viennent du TOP `grains_etat` (canaux r et g) et la couleur de `grains_teinte`. Une Constant MAT additive porte une petite tache douce (Ramp TOP radial). Une Camera COMP orthographique et un Render TOP complètent la chaîne. Le GLSL TOP `traine` calcule ensuite « ancienne image × 0,95 + rendu » avec un Feedback TOP. | Le rendu et la traîne font 1280×720 en rgba16float. Le 8 bits laisserait un résidu figé, comme on l'a vu le 30 octobre. |
| Encre et relief (`eau.rendre`, `uEncre`) | Ils transportent la couleur des pétales et ajoutent un relief éclairé. | **Ce bloc est coupé d'office.** Il ne reste qu'un fond uni teinté dans `finale`. La fleur qui se défait est déplacée par le champ de vitesse dans son propre shader. | Aucune (1024×640 économisés). |
| Chaleur | Elle fait passer de l'eau à la lave selon le nombre de personnes. | Le calcul `chaleur += (cible - chaleur) × 0,004` se fait dans le Script CHOP `suivi`. Le résultat est écrit dans la texture `etat`, avec le temps, le nombre de personnes et les deux présences de faune. Les shaders mélangent les deux palettes. | `etat` fait 4×1 en rgba32float. |
| Faune | Elle fait vivre les animaux : distance de confort, cercle autour d'une personne immobile, évitement mutuel, banc derrière un meneur, corps qui suit le chemin de la tête. | Le Script CHOP `faune` est un portage Python de `vivre`, `reagirAuxVisiteurs`, `eviterLesAutres`, `suivreLeGroupe` et `capIlYA`, avec une mémoire de 300 caps par animal. Un CHOP to TOP produit `faune_donnees`. Le GLSL TOP plein écran `faune_rendu` porte les fonctions `habiller`, `assouplir`, `membre` et les corps des espèces. Le codage en base 60 disparaît : chaque réglage a son propre canal. | `faune_donnees` fait N×3 en rgba32float. `faune_rendu` fait 1280×720 en rgba16float. |
| Fleur (`jardin`) | Elle éclot quand une personne s'arrête et se défait quand elle repart. | La logique (attente, ouverture, défaite) va dans le Script CHOP `suivi`, avec **4 places au lieu de 12**, et produit la texture `fleurs_donnees`. Le GLSL TOP `fleurs_rendu` utilise l'atlas de l'IA quand il existe, sinon le portage de `progFleur`. | `fleurs_donnees` fait 4×2 en rgba32float. L'atlas fait 1024×512 (8 fleurs de 256×256 par monde). |
| Fleur de l'IA | Elle produit une image fixe par fleur. | Niveau 1 : une graine (la fleur shader sur fond noir) passe dans `StreamDiffusionTD`, puis `TOP.save()` écrit 16 PNG dans `fleurs/`. Des Movie File In TOP les relisent, et un Layout TOP en fait un atlas. Niveau 2 : un accueil en disque reprend `gel_setup.py`, puis l'image est figée. | La sortie de l'IA reste en 768×640 et l'atlas est réduit. |
| Finition (`finir`) | Elle ajoute le halo par flou séparable, la courbe de tons, la vignette, les disques sombres sous les gens et un léger grain. | Deux Blur TOP au quart de la résolution, ou le `halo_setup.py` existant. Le GLSL TOP `finale` applique `1 - exp(-c × 1,15)`, la vignette et les disques noirs (lus dans `visiteurs`), puis envoie l'image à `window1`. | Le halo fait 320×180 et `finale` 1280×720, tous deux en rgba16float. |

### Différences entre WebGL 2 et les shaders de TouchDesigner

1. **L'en-tête change.** On retire `#version 300 es` et les lignes `precision`, parce que TouchDesigner ajoute sa propre version de GLSL (4.60 selon le build). [À VÉRIFIER] Les `#define` restent en tête du Text DAT, comme dans `gel_setup.py`.
2. **Les entrées changent de nom.** `uniform sampler2D uVitesse` devient `sTD2DInputs[i]`, dans l'ordre de branchement. Un GLSL TOP neuf n'expose que **trois connecteurs pendant un script** (leçon du 7 octobre). On regroupe donc les données (visiteurs et état dans une même texture, les fleurs dans un atlas), et chaque script affiche l'ordre réel de ses entrées.
3. **Les variables de sortie changent.** `in vec2 uv` devient `vUV.st`, et `out vec4 couleur` devient `out vec4 fragColor`, écrit avec `TDOutputSwizzle(...)`.
4. **Les uniformes passent par des images.** Le projet passe déjà le temps et l'énergie par de petites images en 32 bits, et le plan garde cette méthode. La page Vectors du GLSL TOP existe aussi, mais les noms de ses paramètres par script (`vec0name`, `vec0valuex`) ne sont pas confirmés. [À VÉRIFIER] Les entiers (`uNombre`, `uDepart`) deviennent des flottants.
5. **Le format des pixels doit être imposé partout.** Un TOP est en 8 bits par défaut. Il faut imposer `rgba16float` ou `rgba32float` sur chaque GLSL TOP, chaque Feedback TOP (paramètre `format`, déjà utilisé dans `gel_setup.py`) et le Render TOP. Les positions des grains exigent le 32 bits, parce qu'un pas de 1/512 se perd en 16 bits près de 1.
6. **La résolution doit être imposée aussi.** Un GLSL TOP créé par script sort en 256×256 (leçon du 21 octobre). L'option `useinput` prend la taille de l'entrée 0, ce qui donnerait 8×2 si l'entrée 0 est une texture de données. Les nouveaux scripts imposent donc `custom` avec la taille voulue.
7. **Le double tampon devient un Feedback TOP.** Le Feedback TOP vise le nœud qu'il doit relire, et son entrée sert d'état initial et d'état après remise à zéro. Le nom de l'impulsion de remise à zéro (`resetpulse`) reste à confirmer. [À VÉRIFIER]
8. **La vraie contrainte porte sur les passes, pas sur la longueur des boucles.** Les boucles à borne constante (5 octaves de bruit, 12 pas de `epine`, 8 visiteurs, 34 animaux) passent sans problème. Ce qui ne passe pas dans un seul shader, c'est une itération de Jacobi qui a besoin des voisins déjà mis à jour. Chaque itération est donc un nœud. Le mode compute du GLSL TOP pourrait l'éviter, mais il est trop technique pour ce délai.
9. **`gl_VertexID` et `gl_PointSize` ne sont pas disponibles.** Le GLSL TOP n'a ni l'un ni l'autre, et on n'utilise pas de points. Les grains deviennent des quadrilatères instanciés (`TDInstanceID()` existe dans un GLSL MAT si l'on en a besoin, comme plan B). Les animaux et les fleurs sont calculés en coordonnées locales dans le shader plein écran, ce qui supprime aussi la limite `ALIASED_POINT_SIZE_RANGE` de la maquette.
10. **Le mélange additif se règle dans le matériau.** `blendFunc(ONE, ONE)` correspond aux réglages de mélange de la Constant MAT. [À VÉRIFIER les noms des paramètres par script] Le Composite TOP en mode Add peut le remplacer.
11. **Le filtrage et les bords se règlent sur le GLSL TOP.** Le fluide a besoin d'une lecture linéaire et de bords bloqués (« hold »), sinon les grains passent d'un bord à l'autre. Il faut régler le filtre d'entrée et le mode d'extension du GLSL TOP. [À VÉRIFIER les noms et les valeurs par défaut] Les états se lisent avec `texelFetch`, qui ignore le filtre.
12. **L'orientation des axes doit se vérifier à l'œil.** `vUV` part du coin inférieur gauche, comme en WebGL, mais la maquette inverse l'axe y des visiteurs. Une personne debout en haut à gauche doit voir son cercle en haut à gauche. On le vérifie à l'œil dès l'étape 1.
13. **Le temps dépend de la cadence.** La maquette avance d'un pas par image, à environ 60 images par seconde. TouchDesigner doit donc tourner à 60 (`project.cookRate`), sinon tout ralentit. Le temps passé aux fonctions de hasard est pris modulo 3600, comme `pol_temps`, pour garder la précision.
14. **Les proportions se calculent.** `ASPECT = 1.6` vient du rapport réel de la sortie (1,78 en 16:9).
15. **Les lectures vers le processeur coûtent cher.** Chaque `numpyArray()` ou TOP to CHOP ralentit TouchDesigner (leçon du 21 octobre). Le seul retour prévu est le masque de 160×90 du suivi.
16. **La cuisson à chaque image reste à prouver.** Le Script CHOP doit recalculer à chaque image, même sans changement en entrée. [À VÉRIFIER] Chaque Script CHOP sort donc un canal `image` qui doit augmenter à chaque image. Si ce n'est pas le cas, un Execute DAT `onFrameStart` force la cuisson.

## 3. L'ordre de portage

L'ordre suit le risque, avec une contrainte : une version présentable doit exister le 18 novembre. Les risques qui bloquent tout passent en premier (suivi, grains). Les éléments risqués mais facultatifs (vrai fluide, IA en direct, faune) passent après le jalon, chacun derrière un interrupteur.

Tous les scripts gardent la méthode actuelle : les fonctions `obtenir` et `regler`, la liste `manquants` affichée à la fin, la recréation des GLSL TOP à chaque lancement, l'affichage de la taille et des erreurs de chaque shader, une ligne pour revenir en arrière, et une ligne `exec(open(...).read())` collée sans espace devant.

### Étape 0. Vérifications et sauvegarde (`verif_setup.py`)
- **But** : connaître les versions, protéger `reflet.45.toe` et mesurer le contraste et la boucle avant d'écrire du code (détail à la section 6).
- **Test** : Philippe lance le script, puis projette `lignes.html` en plein écran au sol.
- **Critère** : le Textport affiche toutes les versions, une copie datée du `.toe` existe à deux endroits, et une photo du sol avec les lignes est prise.
- **Durée** : 45 minutes.
- **Plan B** : si le projecteur n'est pas au sol, le test se fait au mur, et le local se demande tout de suite à l'enseignant.

### Étape 1. Suivi des personnes (`suivi_setup.py`), le premier risque
- **But** : obtenir pour chaque personne une position dans l'espace du projecteur, une vitesse lissée, un état « immobile » et le nombre total.
- **Ce que fait le script** :
  - il crée `suivi_masque` depuis `aligne`, avec un flou à l'échelle d'un corps, ce qui efface les lignes fines projetées mais garde une silhouette ;
  - il crée le Script CHOP `suivi` et la texture `visiteurs` ;
  - il crée une vue de contrôle `suivi_vue`, avec un cercle coloré par personne sur l'image de la caméra ;
  - il propose deux sources de masque à comparer, `SOURCE = 'mouvement'` (la différence d'images existante) et `SOURCE = 'fond'` (l'écart à une image du sol vide, prise par `capturer_fond()`) ;
  - il garde en mémoire une personne qui disparaît du masque de mouvement loin des bords, et la classe immobile jusqu'à 20 secondes, puisqu'une personne arrêtée ne produit presque plus de différence d'images ;
  - il offre l'option `SIMULATION = True` avec deux marcheurs.
- **Test** :
  - le sol vide reste sous projection des lignes pendant 60 secondes ;
  - Philippe traverse, puis s'arrête 5 secondes, puis repart ;
  - un sac posé au sol remplace une deuxième personne immobile ;
  - en fin de séance, si possible, deux camarades marchent avec lui.
- **Critère** :
  - aucun cercle n'apparaît sur le sol vide en 60 secondes ;
  - le cercle reste à moins de 30 cm de la personne ;
  - le cercle tient et passe en « immobile » à l'arrêt ;
  - le compteur est juste sur 9 relevés sur 10.
- **Durée** : une séance.
- **Plan B** :
  - **B1** : les lignes et la chaleur utilisent directement le masque (obstacle = masque, nombre = aire du masque divisée par l'aire d'une personne), et la fleur naît là où le masque reste stable 2 secondes ;
  - **B2** : une caméra de profondeur (Kinect ou RealSense) règle à la fois la boucle et les immobiles, si l'école en prête une. TouchDesigner a des opérateurs Kinect, mais la disponibilité du matériel est inconnue ;
  - **B3** : si `cv2` est absent du Python de TouchDesigner, on utilise le Blob Track TOP, et s'il manque aussi, on s'en tient au plan B1. On n'installe rien dans le Python de TouchDesigner (leçon du 1er octobre sur NumPy).

### Étape 2. Socle et courant calculé (`socle_setup.py`, `courant_setup.py`)
- **But** : créer `/project1/lignes`, la texture `etat`, la résolution lue dans `monitors`, un Switch TOP `sortie_choix` (ancien ou nouveau) branché à `window1`, et le GLSL TOP `courant`.
- **Test** : `SIMULATION = True`, puis Philippe regarde `courant` en vue de nœud. Les couleurs (direction du courant) doivent contourner les deux marcheurs.
- **Critère** : les shaders compilent sans erreur, les tailles affichées sont correctes, et le Perform CHOP montre au moins 55 images par seconde.
- **Durée** : 40 minutes.
- **Plan B** : ce n'est pas nécessaire, l'étape est simple. En cas d'erreur, le Textport affiche la ligne fautive.

### Étape 3. Grains et traînée (`grains_setup.py`), le deuxième risque
- **But** : obtenir 70 400 grains transportés par `courant` et tracés dans `traine`.
- **Test** : en simulation, puis sur le projecteur au sol, lumière éteinte.
- **Critère** : des fils de lumière coulent de gauche à droite, s'écartent devant les marcheurs et se referment derrière, à au moins 50 images par seconde.
- **Durée** : une séance.
- **Plan B** :
  - **B1** : passer à 20 000 grains de taille fixe ;
  - **B2** : remplacer l'instanciation par un GLSL MAT qui lit `grains_etat` avec `TDInstanceID()` ;
  - **B3** : tracer des « lignes de courant » par convolution le long du champ (LIC) dans un seul GLSL TOP, sans géométrie. Le rendu est plus figé, mais il reste filaire.

### Étape 4. Finition et bascule (`finition_setup.py`), qui donne le **jalon de la version présentable**
- **But** : brancher le halo, la courbe de tons, la vignette, les disques noirs sous chaque personne (ils réduisent aussi la lumière projetée sur les corps, donc la boucle) et la sortie vers `window1`.
- **Test** : Philippe marche sur le sol, salle sombre, devant un camarade qui ne connaît pas le projet.
- **Critère** : le témoin dit en moins de 10 secondes que « l'eau l'évite ». Une vidéo de secours est enregistrée avec un Movie File Out TOP.
- **Durée** : 45 minutes.
- **Plan B** : remplacer le halo par un seul Blur TOP.

### Étape 5. Chaleur, de l'eau à la lave (`chaleur_setup.py`)
- **But** : faire changer les palettes des grains, du fond et des fleurs avec le nombre de personnes. `FOULE_POUR_LA_LAVE` vaut 4 par défaut, parce que 5 personnes remplissent un sol de 3 m sur 2 m.
- **Test** : en simulation avec `EN_PLUS = 4` visiteurs fictifs.
- **Critère** : le sol vire au rouge en environ 10 secondes, puis revient au bleu, sans clignoter.
- **Durée** : 30 minutes.
- **Plan B** : calculer la chaleur à partir de l'aire du masque.

### Étape 6. Fleur de secours dessinée par shader (`fleur_setup.py`)
- **But** : faire éclore une fleur quand une personne s'arrête (environ 1 seconde d'arrêt, à régler) et la faire se défaire, emportée par le courant, quand elle repart. Le disque noir couvre le centre, la corolle entoure les pieds.
- **Test** : Philippe s'arrête 2 secondes, puis repart.
- **Critère** : la fleur est centrée sous lui à moins de 20 cm, elle s'ouvre en environ 2 secondes et se défait en environ 1 seconde.
- **Durée** : 1 heure.
- **Plan B** : déclencher la fleur sur un masque stable (plan B1 de l'étape 1).

### Étape 7. Fleur de l'IA, niveau 1 : la banque (`fleur_ia_setup.py`)
- **But** :
  - générer 8 fleurs « eau » et 8 fleurs « lave » sur fond noir, avec la graine shader en entrée de `StreamDiffusionTD` et les PNG écrits dans `fleurs/` par `generer_banque()` ;
  - faire tirer une image au hasard à chaque éclosion ;
  - garder le shader comme secours automatique si un fichier manque.
- **Test** : Philippe lance la génération (quelques minutes de stream), ouvre le dossier, puis s'arrête sur le sol.
- **Critère** : 16 images utilisables existent sur fond noir, et une fleur de l'IA apparaît en moins de 1,5 seconde. Le stream de l'IA est arrêté pendant l'exposition, donc la cadence ne baisse pas.
- **Durée** : 1 h 15.
- **Plan B** : la fleur shader reste affichée. Si le stream refuse de démarrer, on relit `Lecons-apprises.md` (moteur TensorRT, NumPy) avant de s'acharner.
- **Niveau 2, facultatif** (`fleur_ia_direct_setup.py`) : une génération est déclenchée à chaque arrêt et figée par le principe de `gel_setup.py` (accueil ouvert 1,5 seconde dans le disque de la fleur, puis gel). Ce niveau ne se fait que si TouchDesigner garde au moins 40 images par seconde pendant que le stream tourne. On en a mesuré 16,9 le 21 octobre, ce qui fait douter.

### Étape 8. Vrai fluide (`fluide_setup.py`), facultatif
- **But** : faire naître des tourbillons derrière les gens. Le Switch TOP `vitesse_choix` compare `courant` et `fluide`, et un bouton remet le fluide à zéro.
- **Test** : une comparaison en simulation, puis 10 minutes de fonctionnement.
- **Critère** : on voit des tourbillons, la cadence reste d'au moins 45 images par seconde, et rien n'explose en 10 minutes.
- **Durée** : 1 h 30.
- **Plan B** : garder `courant`, ou réduire à 10 itérations en 256×144.

### Étape 9. Faune réduite (`faune_setup.py`), facultatif
- **But** : faire vivre **une espèce par monde** : la baleine dans l'eau et le phénix dans la lave, parce qu'ils sont grands et lisibles de côté. La liste `ESPECES` permet d'ajouter les raies, puis les poissons, si le temps reste.
- **Test** : en simulation, puis avec Philippe sur le sol.
- **Critère** : la baleine s'écarte de celui qui marche et tourne autour de celui qui s'arrête, on la reconnaît à 3 m, et la cadence reste d'au moins 50 images par seconde.
- **Durée** : 1 h 30.
- **Plan B** : un corps rigide qui ondule, sans mémoire des caps. Si le Python est trop lent, la faune se calcule à 30 Hz.

### Étape 10. Lancement en un clic et chien de garde (`lancement_setup.py`)
- **But** : adapter `demarrage_setup.py`. Au démarrage, le script ouvre `window1` sur le projecteur, coupe les nœuds de mesure et ne démarre pas le stream de l'IA. Un chien de garde remet les Feedback TOP à zéro si la cadence tombe sous 30 pendant 10 secondes ou si l'image devient vide ou invalide.
- **Test** : Philippe ferme TouchDesigner, rouvre le `.toe`, puis laisse tourner 1 heure en simulation pendant qu'il fait autre chose.
- **Critère** : la projection démarre seule en moins de 30 secondes et tient 1 heure sans intervention, avec un journal de la cadence et de la mémoire vidéo.
- **Durée** : 1 heure, dont le test qui tourne en fond.
- **Plan B** : une procédure écrite de cinq clics.

## 4. Calendrier séance par séance

| Date | Travail | Résultat attendu |
|---|---|---|
| Mer. 11 nov. (si encore possible) | Étape 0, projection de `lignes.html` au sol, questions à l'enseignant | Les versions sont connues, le `.toe` est sauvegardé, le contraste et la boucle sont mesurés. |
| Jeu. 12 au dim. 15 | Claude écrit `verif_setup.py`, `suivi_setup.py`, `socle_setup.py`, `courant_setup.py` et `grains_setup.py`. | Les scripts sont prêts, et les shaders sont relus pour la syntaxe de TouchDesigner. |
| Lun. 16 | L'étape 0 si elle n'est pas faite (45 min), puis l'étape 1 | Le suivi est validé, ou le plan B1 est choisi avant de partir. |
| Mar. 17 | Étapes 2 et 3 | Les lignes coulent et contournent les marcheurs simulés au sol. |
| Mer. 18 | Étape 4, test à plusieurs, vidéo de secours, puis l'étape 6 s'il reste du temps | **JALON : version présentable** (lignes, personnes contournées, finition, au sol). Étiquette git `presentable-18-nov`. |
| Jeu. 19 au dim. 22 | Claude prépare les étapes 5 à 10. Philippe met à jour Notion et les heures et demande un accès hors cours. | Les scripts sont prêts. Une décision est prise entre le fluide et la faune au vu de la vidéo du 18. |
| Lun. 23 | Étape 5 (30 min), étape 6 si elle n'est pas faite, étape 7 (banque de l'IA) | Les fleurs de l'IA éclosent sous les gens, et l'eau vire à la lave. |
| Mar. 24 | Étape 10 et test d'une heure en fond, puis **une seule** des étapes 8 ou 9 | **Gel des fonctionnalités à 17 h 05** : on n'ajoute plus rien après cette heure. |
| Mer. 25 | Répétition chronométrée, tournage de dessus et de côté, corrections de bogues seulement, sauvegarde finale | La procédure est écrite et la vidéo est tournée. |
| Jeu. 26 au sam. 28 | Montage de la vidéo et documentation sur le Mac, remise | Le dossier est remis le samedi 28. |

La marge fonctionne ainsi : si l'étape 1 déborde sur le mardi 17, tout glisse d'une séance et la place « au choix » du mardi 24 disparaît. Si deux séances sont perdues, on s'arrête à la version présentable, plus la fleur shader et la banque de l'IA.

## 5. Ce qu'on coupe en premier si le temps manque

Les éléments sont listés dans l'ordre où on les retire.

1. La fleur de l'IA en direct (niveau 2). On garde la banque.
2. Les espèces au-delà d'une par monde (raies, poissons, salamandres, serpent, papillons).
3. Le vrai fluide. On garde le courant calculé.
4. La faune entière.
5. La transition vers la lave. Le sol reste de l'eau, mais la chaleur peut encore teinter les fleurs.
6. Le halo en plusieurs passes, remplacé par un seul Blur TOP.

Ce qui est coupé d'office : la couche d'encre avec son relief éclairé, les sillages des grands animaux et le codage de la posture en base 60.

Ce qu'on ne coupe jamais : les lignes qui contournent les gens, les disques noirs sous les personnes, la fleur à l'arrêt (shader au minimum), la banque de l'IA tant que `StreamDiffusionTD` démarre, le lancement en un clic et la vidéo de secours.

## 6. Les vérifications de la toute première séance

1. **Sauvegarde.** Lancer `Debut de seance.bat`, ouvrir `reflet.45.toe` et l'enregistrer. Le copier ensuite sur une clé USB et sous un nom que git n'ignore pas, par exemple `03_Developpement/touchdesigner/sauvegardes/avant-lignes-reflet45.toe`. Le motif `reflet.*.toe` ignorerait un nom qui commence par `reflet.`. Poser l'étiquette git `avant-lignes` et vérifier par empreinte que la copie est identique.
2. **Versions, avec `verif_setup.py`.** Le script affiche :
   - la version et le build de TouchDesigner (`app.version`, `app.build`) ;
   - le Python de TouchDesigner, avec NumPy attendu en 2.1.2 ;
   - si `import cv2` fonctionne ;
   - si `blobtrackTOP` existe ;
   - les formats offerts par le GLSL TOP ;
   - la cadence du projet ;
   - les moniteurs et la résolution du projecteur ;
   - la carte graphique et sa mémoire, lues par `nvidia-smi` ;
   - la version de StreamDiffusionTD, lue dans les paramètres ou le nom du `.tox`. [À VÉRIFIER : l'endroit où elle s'affiche]
3. **Installation.** Vérifier que le projecteur est fixé au-dessus du sol, que la caméra couvre les 3 m sur 2 m et que la rallonge USB fonctionne. Relancer le calibrage par mires avec `op('/project1/aligne_calibrage').module.lancer()`.
4. **Contraste.** Éteindre la lumière et projeter `lignes.html` en plein écran depuis Chrome. Mesurer le contraste comme le 30 octobre et prendre une photo au téléphone. Le critère est que les lignes se voient debout, à 3 m, sans plisser les yeux. Si ce n'est pas le cas, la salle sombre devient la priorité absolue, avant tout code.
5. **Boucle sur un sol vide.** Garder `lignes.html` projeté, avec les marcheurs fictifs, et regarder le masque de mouvement existant pendant 60 secondes. S'il s'allume partout, le flou à l'échelle du corps et le masque de `boucle_setup.py` deviennent obligatoires à l'étape 1.
6. **Personne immobile.** Philippe s'arrête 10 secondes. On note s'il disparaît du masque, ce qui est attendu avec la différence d'images, et au bout de combien de temps.
7. **Cadence.** Lire le Perform CHOP avec le stream de l'IA arrêté, puis avec le stream en marche. Le résultat décide entre la banque seule et l'IA en direct.
8. **Questions à l'enseignant, dès aujourd'hui.**
   - L'école a-t-elle une caméra de profondeur ou infrarouge ?
   - Peut-on réserver une salle sombre du 23 au 25 ?
   - Peut-on accéder au local hors des cours ?
   - Le 28 est-il une date d'envoi ou de présentation ?
   - La part de l'IA suffit-elle si elle se limite aux fleurs en image fixe ?

## 7. Les risques principaux, classés

| Rang | Risque | Comment on le voit | Parade |
|---|---|---|---|
| 1 | La projection perturbe la détection, parce que des lignes qui bougent partout ressemblent à du mouvement partout. | Des cercles fantômes apparaissent sur le sol vide (vérification 5). | Flou à l'échelle du corps puis seuil, disques noirs sous les gens, masque `boucle_setup.py`, caméra infrarouge ou de profondeur, plan B1 sans identités. |
| 2 | Les personnes immobiles disparaissent d'un masque de mouvement, alors que tout le concept de la fleur repose sur l'arrêt. | Le cercle s'éteint au bout de 1 à 2 secondes (vérification 6). | Mémoire des pistes perdues loin des bords, soustraction d'une image du sol vide, caméra de profondeur. |
| 3 | Le calendrier ne compte que 5 séances de construction pour un débutant. | Une étape déborde sur la séance suivante. | Jalon le 18, gel le 24 à 17 h 05, scripts préparés à distance, liste des coupes appliquée sans débat. |
| 4 | Le contraste reste trop faible au sol (0,015 le 30 octobre). | Les lignes fines sont invisibles. | Salle sombre, grains plus gros, gain plus fort dans `finale`. Ce point passe avant tout le reste. |
| 5 | On perd le `.toe` ou on rouvre une mauvaise version. Il n'existe que sur le PC de l'école, et les fichiers numérotés sont ignorés par git. | Le projet rouvert a perdu des nœuds ou des réglages. | Copie datée à deux endroits à chaque séance, étiquettes git, scripts relançables qui reconstruisent tout. |
| 6 | Les versions inconnues privent d'un outil (Blob Track TOP, `cv2`, noms de paramètres). | La liste `manquants` n'est pas vide, ou une importation échoue. | Vérification 2, puis chaque script prévoit sa solution de repli. |
| 7 | Le stream de l'IA fait chuter la cadence. | Les lignes saccadent pendant la génération. | Banque générée une fois, stream arrêté pendant l'exposition. |
| 8 | Le fluide devient instable. | L'image devient blanche, noire ou explose. | Vitesses bornées, bouton de remise à zéro, chien de garde, courant calculé en secours. |
| 9 | Le Python à chaque image coûte trop cher (suivi, faune). | La cadence chute quand le Script CHOP est actif. | Masque réduit à 160×90, faune à 30 Hz, pas d'autre lecture vers le processeur. |
| 10 | Le matériel manque le jour J. | Le PC, le projecteur ou la salle ne sont pas disponibles. | Vidéo de secours enregistrée le 18 puis le 25, procédure écrite, dépôt à jour. |

## 8. Les fichiers à relire avant d'écrire les scripts

- `04_Documentation/simulations/lignes.html`
- `03_Developpement/touchdesigner/gel_setup.py`
- `03_Developpement/touchdesigner/boucle_setup.py`
- `03_Developpement/touchdesigner/pollen_setup.py`
- `03_Developpement/touchdesigner/alignement_setup.py`
- `03_Developpement/touchdesigner/demarrage_setup.py`
- `04_Documentation/Lecons-apprises.md`
