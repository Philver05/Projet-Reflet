# Découpage de la vidéo de présentation (proposition du 4 déc. 2026)

À valider par Philippe avant tout montage. Rien n'est monté.

## La matière

Prise du 4 déc. à 16 h 28, 130 s, avec le son de l'installation :
`captures/fenetre-version-finale-image-et-son-4-dec.mp4` (image calculée seule) et
`captures/fenetre-version-finale-4-dec.mp4` (cinq vues, muette).

Ce que la prise contient, repéré sur une image toutes les 2,5 s (les temps sont à 1 s près) :

| Temps | Ce qu'on voit | Personnes | Jugement |
|---|---|---|---|
| 0:00 à 0:09 | Aurore, bulle dorée percée vers 0:05, la vitre s'ouvre | 2 | Bon pour montrer le passage au final |
| 0:10 à 1:06 | Nuit étoilée, sculptures dorées, planètes percées | 2 | Beaux gestes vers 0:52 (bras ouverts). Les murs de roche restent visibles |
| 1:07 à 1:17 | Le cœur de lumière grandit, puis la supernova explose à 1:17 | 2 | Le temps fort de la prise |
| 1:18 à 1:24 | Retour à l'aquarium, une personne sort | 2 puis 1 | Transition utilisable |
| 1:25 à 1:30 | Accueil : anneau de bulles puis onde autour du corps | 1 | Net, à garder |
| 1:30 à 1:40 | Aquarium, sculpture de lignes, rayons de lumière | 1 | Le plus propre pour montrer la sculpture |
| 1:40 à 1:51 | Lagon, perles, bulle dorée percée vers 1:50 | 1 | Bon, le changement de décor se voit |
| 1:52 à 1:59 | Abysses, méduses de lumière | 1 | Bon, contraste fort avec le lagon |
| 2:00 à 2:10 | Retour à deux, bulle dorée vers 2:07 | 2 | En réserve |

## Ce qui manque

1. **Banquise et aurore seul, nuit étoilée seul.** Dans cette prise, ces décors ne sont joués qu'à deux, avec les murs de roche de la lave.
2. **Un plan du public devant le mur.** La GoPro filme le mur de loin (un tiers du cadre) avec un objet clair au premier plan. Il faut une caméra rapprochée, à hauteur d'épaule, derrière le joueur.
3. **Le clap.** Aucun clap repéré dans cette prise.
4. **La perspective qui suit la tête.** Elle se voit seulement si le joueur marche d'un bord à l'autre sans percer de bulles pendant cinq secondes.

## Version portfolio (environ 70 s, horizontale, son de l'installation, pas de musique ajoutée)

| N° | Durée | Source | Ce qu'on voit | Pourquoi ici |
|---|---|---|---|---|
| 1 | 3 s | 1:15 à 1:18 | La supernova explose | Ouvrir sur le temps fort |
| 2 | 3 s | 1:31 à 1:34 | Aquarium calme, titre « Reflet : la fenêtre » | Poser le lieu après le choc |
| 3 | 5 s | 1:25 à 1:30 | L'accueil : anneau de bulles, onde | Montrer que l'installation réagit à l'arrivée |
| 4 | 7 s | 1:33 à 1:40 | La sculpture de lignes dans les rayons | Le corps devient le spectacle |
| 5 | 9 s | 1:43 à 1:52 | Perles du lagon, bulle dorée percée, le décor bascule | Le geste et sa conséquence dans le même plan |
| 6 | 6 s | 1:53 à 1:59 | Abysses, méduses | Contraste de couleur |
| 7 | 9 s | 0:02 à 0:11 | À deux : bulle dorée de l'aurore, la vitre s'ouvre sur la nuit | Passage au final |
| 8 | 7 s | 0:50 à 0:57 | Nuit étoilée, bras ouverts, planètes | L'émotion du final |
| 9 | 11 s | 1:07 à 1:18 | Le cœur de lumière grandit jusqu'à l'explosion | Fin de l'histoire, rappel du plan 1 |
| 10 | 6 s | Cinq vues, 1:33 à 1:39 | Ce que voit la Kinect, le masque, l'image calculée | Preuve technique |
| 11 | 4 s | Carton | Nom, outils (TouchDesigner, GLSL, Kinect v2), temps réel | Signature |

Les coupes tombent sur les événements du jeu (bulle percée, onde, éclair), pas sur une grille. Le son de chaque plan est celui de la prise, avec un fondu court.

## Version GitHub (boucle muette de 8 s, moins de 10 Mo)

Plan 5 seul : les perles, la bulle dorée percée, le décor qui bascule. Placée en tête du README.

## Version classe (environ 3 min dans une présentation de 8 à 10 min)

1. La version portfolio (70 s).
2. Les cinq vues en continu, 30 s (1:25 à 1:55) : la Kinect, la profondeur, le masque, le mur, l'image calculée.
3. Le chemin, 40 s : la végétation générée par IA (octobre), les lignes et les animaux (`eau-vers-lave-16-nov.mp4`, `jeu-des-animaux-16-nov.mp4`), puis la fenêtre.
4. Deux essais ratés et leur correction, 30 s : l'aquarium devenu tout blanc, le son « le même partout ».

## Ce que je ne peux pas juger

Je ne vois pas le mouvement en continu et je n'entends pas. Les temps ci-dessus viennent d'images fixes et de mesures du son. Chaque coupe sera vérifiée sur une planche de raccords, et Philippe jugera le rythme et le son.

## Premier jet de la version portfolio (4 déc., 56,6 s)

Fichier : `captures/montage-portfolio-v1-4-dec.mp4` (ignoré par git). Recette : `recherches/video-de-presentation/monter.sh` et `texte.swift` (titre et carton). Planche de raccords : `recherches/video-de-presentation/raccords-portfolio-v1.jpg`.

Les coupes sont calées sur les éclairs mesurés image par image (luminosité moyenne de chaque image), pas sur les temps estimés plus haut.

| N° | Dans le film | Source | Ce qu'on voit | La coupe tombe sur |
|---|---|---|---|---|
| 1 | 0:00 à 0:02,8 | 75,5 à 78,3 | La supernova explose (éclair à 77,13) | Entrée sur la dernière montée, sortie quand l'éclair est retombé |
| 2 | 0:02,8 à 0:13,7 | 84,4 à 95,3 | Aquarium seul, titre de 0,7 à 4,2 s, puis les ondes autour du corps (88,5, 91,5, 94,5) | Entrée quand la deuxième sculpture a fini de s'effacer, sortie après la troisième onde |
| 3 | 0:13,7 à 0:24,2 | 108,0 à 118,5 | Lagon, bulle dorée (109), série (110,2), bulle dorée percée (112,0), abysses | Sortie avant l'entrée de la deuxième personne (119) |
| 4 | 0:24,2 à 0:33,0 | 4,6 à 13,4 | À deux, bulle dorée de l'aurore percée (7,63), la nuit étoilée arrive | Entrée un peu avant la bulle dorée |
| 5 | 0:32,6 à 0:46,6 | 65,6 à 79,6 | Bras ouverts, le cœur grandit, supernova (77,13), retour à l'aquarium | Fondu de 0,4 s depuis le plan 4 (ellipse dans le même décor) |
| 6 | 0:46,6 à 0:52,6 | Cinq vues, 93 à 99 | Kinect, profondeur, masque, mur, image calculée | Coupe franche |
| 7 | 0:52,6 à 0:56,6 | Carton | Titre, nom, outils, cégep | Fondu |

Écarts avec le découpage proposé :
- Le plan « bras ouverts » (0:50 à 0:57 de la prise) est retiré : le même geste ouvre déjà le plan de la montée. Une seule occurrence gardée.
- Lagon et abysses se suivent dans la prise : un seul plan continu, le geste et sa conséquence sans coupe.
- Titre, accueil et sculpture sont un seul plan continu, pour éviter trois coupes dans le même cadre. L'anneau de l'accueil ne se voit pas dans cette prise (la personne n'était pas sortie trois secondes) : on voit les ondes.
- Le film fait 56,6 s au lieu de 70.

À juger par Philippe (non vu en mouvement, non entendu) : le fondu entre les plans 4 et 5 superpose quatre silhouettes pendant 0,4 s ; le son est faible pour le web (-25,5 LUFS, crête -8,3 dBTP), non retouché ; le calage du son sur l'image.

## Boucle GitHub, premier jet (4 déc.)

`captures/boucle-github-v1-4-dec.gif` : 8 s, 560 px de large, 12 images par seconde, 7,1 Mo, muette. Source : 107,6 à 115,6 s de la prise (perles du lagon, série, bulle dorée percée à 112,0, abysses). Pas encore placée dans le README : à valider par Philippe. Le retour de la fin (abysses) au début (lagon) est une coupe franche.

## Version classe, premier jet (4 déc., 2 min 05)

`captures/montage-classe-v1-4-dec.mp4` (ignoré par git). Recette : `recherches/video-de-presentation/classe.sh`.

| N° | Dans le film | Contenu |
|---|---|---|
| 1 | 0:00 à 0:47 | La version portfolio, sans ses cinq vues ni son carton |
| 2 | 0:47 à 1:20 | Carton « Les coulisses », puis les cinq vues en continu (84,4 à 114,4 s de la prise) avec le son |
| 3 | 1:20 à 1:31 | Carton « Octobre », puis `rendu/reflet-test-mur.gif` (8 s, muet) |
| 4 | 1:31 à 1:58 | Carton « Novembre », puis `eau-vers-lave-16-nov.mp4` (3,5 à 17,5 s) et `jeu-des-animaux-16-nov.mp4` (6 à 16 s), muets |
| 5 | 1:58 à 2:05 | Carton « Décembre », carton de signature |

Limites connues : la partie « deux essais ratés et leur correction » n'est pas montée, aucune image n'existe de l'aquarium devenu blanc ni du son d'avant. Les extraits de novembre sont des films à cinq vues, l'image calculée y est petite. L'extrait d'octobre montre une personne de dos devant le mur : accord à vérifier avant toute diffusion hors de la classe. Rien n'est jugé en mouvement ni à l'oreille.

## Version portfolio 2, courte (4 déc., 28,3 s)

Demande de Philippe : un montage dynamique qui accroche tout de suite, fait de moments clés seulement, quitte à être plus court.

Fichier : `captures/montage-portfolio-v2-4-dec.mp4` (ignoré par git). Recette : `recherches/video-de-presentation/monter-v2.sh`. Planche de raccords : `recherches/video-de-presentation/raccords-portfolio-v2.jpg`. La version 1 (56,6 s) est gardée.

| N° | Dans le film | Source | Ce qu'on voit | Ce que le plan fait comprendre | La coupe tombe sur |
|---|---|---|---|---|---|
| 1 | 0:00 à 0:02,2 | 76,2 à 78,4 | La supernova explose | L'accroche : le temps fort d'abord | Sortie quand l'éclair est retombé |
| 2 | 0:02,2 à 0:04,8 | 85,4 à 88,0 | Une personne seule, son corps en sculpture de lignes, titre | Le corps devient le spectacle | Sortie juste avant l'onde |
| 3 | 0:04,8 à 0:07,4 | Cinq vues, 88,0 à 90,6 | La même action en continu : Kinect, masque, mur filmé, image calculée | C'est une vraie personne devant un vrai mur, en temps réel | Raccord dans le geste, sans saut de temps |
| 4 | 0:07,4 à 0:12,4 | 109,6 à 114,6 | Perles du lagon percées, série, bulle dorée percée (112,0), les abysses | Le geste change le décor | Sortie sur les méduses, avant l'entrée de la deuxième personne |
| 5 | 0:12,4 à 0:16,4 | 6,6 à 10,6 | À deux, bulle dorée de l'aurore (7,63), la vitre s'ouvre sur la nuit | On joue à plusieurs, le final se mérite | Entrée une seconde avant la bulle dorée |
| 6 | 0:16,4 à 0:20,0 | 41,8 à 45,4 | Nuit étoilée, bras ouverts, série (44,63) | L'émotion des joueurs | Sortie après l'onde de la série |
| 7 | 0:20,0 à 0:25,4 | 71,8 à 77,2 | Le cœur de lumière grandit jusqu'à l'éclair | La fin de l'histoire | Coupe sur le sommet de l'éclair, fondu de 0,3 s vers le carton |
| 8 | 0:25,1 à 0:28,3 | Carton | Titre, nom, outils, cégep | Signature | Fondu au noir |

Retiré par rapport à la version 1 : les trois ondes de l'aquarium (une seule sculpture suffit), le passage aquarium vers lagon (même geste que lagon vers abysses, une seule occurrence gardée), le retour à l'aquarium après la supernova, les cinq vues en fin de film (remontées au début pour faire comprendre plus tôt).

Limites : non vu en mouvement, non entendu. Le son est celui de la prise, coupé plan par plan : avec des plans de 2 à 5 s, les ambiances changent sèchement d'un décor à l'autre, à juger à l'oreille. L'éclair de la supernova apparaît au début et à la fin (ouverture et rappel). Aucune musique, aucun effet ajouté.

## Version classe 2, courte (11 déc., 59,8 s)

Pour la présentation des projets de spécialisation : le projet, les problèmes rencontrés, les solutions. La version de 2 min 05 était trop longue.

Fichier : `captures/montage-classe-v2-11-dec.mp4` (ignoré par git). Recette : `recherches/video-de-presentation/classe-v2.sh`.

| N° | Dans le film | Ce qu'on voit | Texte à l'écran | Son |
|---|---|---|---|---|
| 1 | 0:00 à 0:25 | La version portfolio 2, sans son carton | Titre | Son de l'installation |
| 2 | 0:25 à 0:33 | Les cinq vues, le décor passe de l'aquarium au lagon | Kinect v2, TouchDesigner, projecteur. Tout est calculé en temps réel. | Muet |
| 3 | 0:33 à 0:43 | Octobre : la végétation générée, puis les lignes et les animaux dessinés par shader | Problème : image incohérente, pas en temps réel. Solution : tout dessiner par shader, sans IA générative. | Muet |
| 4 | 0:43 à 0:52 | Novembre : la projection au sol en classe, puis la silhouette au mur | Problème : manque de matériel, ombre du visiteur au sol. Solution : mon propre matériel, projection au mur. | Muet |
| 5 | 0:52 à 1:00 | La nuit étoilée, puis le carton | Nom, outils, cégep | Son de l'installation |

Les chapitres 2 à 4 ont l'image en haut et le texte dans une bande noire en bas. La ligne « Solution » apparaît avec la deuxième image du chapitre. Les extraits d'octobre et de novembre montrent des personnes : vidéo pour la classe seulement. Non jugée en mouvement ni à l'oreille.

## Version classe 3, très courte (11 déc., 32,4 s)

Demande de Philippe : une minute est encore trop longue, et l'extrait filmé d'octobre est remplacé par une planche d'images générées.

Fichier : `captures/montage-classe-v3-11-dec.mp4` (ignoré par git). Recette : `recherches/video-de-presentation/classe-v3.sh`.

| N° | Dans le film | Ce qu'on voit | Texte à l'écran | Son |
|---|---|---|---|---|
| 1 | 0:00 à 0:12,4 | Le début de la version portfolio : supernova, sculpture et titre, coulisses, lagon vers abysses | Titre | Son de l'installation |
| 2 | 0:12,4 à 0:18,4 | Les plantes générées par IA (planche de variantes), puis les lignes et les animaux dessinés par shader | Problème : image incohérente, pas en temps réel. Solution : tout dessiner par shader. | Muet |
| 3 | 0:18,4 à 0:24,4 | La projection au sol en classe, puis la silhouette au mur | Problème : manque de matériel, ombre au sol. Solution : mon matériel, projection au mur. | Muet |
| 4 | 0:24,4 à 0:32,4 | Le cœur de lumière grandit jusqu'à l'éclair, puis le carton | Nom, outils, cégep | Son de l'installation |

Chaque image de problème ou de solution reste 3 s. Non jugée en mouvement ni à l'oreille.

## Version portfolio 3 (13 déc.) : le carton de fin devient une invitation

Le carton de crédits (titre, nom, outils, cégep) est remplacé par « À vous de jouer. » et un code QR vers la version en ligne, dessiné comme l'aquarium : des bulles sur une vitre claire, une bulle dorée au centre (`recherches/video-de-presentation/carton-qr.swift`). Il dure 6 s au lieu de 3,2 s et reste à l'écran à la fin, sans fondu au noir, pour laisser le temps de viser. Le reste du montage est celui de la version 2 (`monter-v3.sh`). Durée : 31,1 s. Le code est relu par machine sur le carton, sur la vidéo et sur sa version légère.

## Version classe 4 (13 déc.) : le même carton à code QR

La version classe 3 finit maintenant sur le carton « À vous de jouer. » avec le code QR de la version en ligne, 6 s, qui reste à l'écran (`classe-v4.sh`). Durée : 35,8 s. Les six premiers morceaux sont ceux de la version 3, sans nouvelle compression.

## Version classe 5 (14 déc.) : sans la partie des problèmes

Philippe dira les problèmes et leurs solutions à l'oral. La vidéo ne garde que le travail : le début du portfolio (12,4 s), la montée du cœur de lumière jusqu'à la supernova (5,4 s), puis le carton à code QR (6 s). Durée : 23,9 s. Elle est coupée dans la version 4 sur ses images clés (0 à 12,4 s, puis à partir de 24,4 s), sans nouvelle compression.

## Version classe 6 (14 déc.) : bande son publicitaire

Même image que la version 5 (23,9 s), nouvelle bande son. La vidéo est une publicité : le public entendra les vrais sons du projet en y jouant. Recette : `recherches/video-de-presentation/bande-son-classe.py`.

- Musique composée sur les coupes : une mesure dure 2,6 s (92 battements par minute), les coupes de 2,2, 4,8 et 7,4 s et le carton tombent sur un premier temps. Accords : ré, si mineur, sol, si mineur, sol, la, puis ré sur le carton.
- Nappe calculée, notes de kalimba et de célesta, pouls grave et effets (coups, montées, éclats) de la banque d'earshot. Aucun fichier téléchargé, aucun droit à vérifier.
- Temps forts : coup sur l'éclair du début (0,93 s), éclat sur la bulle dorée (9,8 s), montée de 4 s vers la supernova, coup sur l'éclair (17,7 s), quatre notes qui montent sur le carton.
- Le son de la prise reste dessous, bas, pour que les bulles sonnent encore à l'image.
- Mesures : -13 LUFS, crête -1,8 dB, écoute par machine « musique inspirante, pleine d'espoir », 6 repères sur 7 à moins de 40 ms. PAS ÉCOUTÉE par une oreille humaine.

## Version classe 7 (14 déc.) : montage sur une prod

Demande de Philippe : une prod de YouTube, même non libre de droits, et un montage retravaillé pour la présentation. Musique choisie par lui : « Space Coupe », de Prod. Kiwi (https://www.youtube.com/watch?v=fp1_DCBJfBw). Elle n'est pas libre de droits : la vidéo sert en classe seulement, et le fichier de musique reste hors du dépôt. Recette : `recherches/video-de-presentation/monter-prod.sh`. Durée : 27,4 s.

La musique fait 97 battements par minute (mesure de 2,475 s). Le film prend la mesure d'attente, quatre mesures de basse, quatre mesures avec les cymbales, puis la pause de la musique sous le carton. Chaque coupe tombe sur un coup de basse.

| N° | Dans le film | Source | Ce qu'on voit | Dans la musique |
|---|---|---|---|---|
| 1 | 0 à 2,5 | 85,5 à 88,0 | Le corps en sculpture, le titre | La mesure d'attente |
| 2 | 2,5 à 4,9 | Cinq vues, 88,0 à 90,5 | Les coulisses, même geste en continu | La basse entre |
| 3 | 4,9 à 8,4 | 108,6 à 112,0 | Les perles du lagon | Deuxième mesure |
| 4 | 8,4 à 9,9 | 112,0 à 113,5 | La bulle dorée percée, les abysses | Coup de basse |
| 5 | 9,9 à 12,4 | 113,5 à 116,0 | Les méduses | Coup de basse |
| 6 | 12,4 à 14,8 | 6,7 à 9,2 | À deux, l'aurore s'ouvre sur la nuit | Les cymbales entrent |
| 7 | 14,8 à 17,3 | 43,0 à 45,5 | La nuit étoilée, bras ouverts | Coup de basse |
| 8 | 17,3 à 19,8 | 72,3 à 74,7 | Le cœur de lumière grandit | Coup de basse |
| 9 | 19,8 à 22,3 | 74,7 à 77,2, image rapprochée | Jusqu'à l'éclair de la supernova | Coup de basse, puis la basse s'arrête |
| 10 | 22,0 à 27,4 | Carton | « À vous de jouer. », code QR | La mélodie seule, qui s'éteint |

Le son du jeu reste dessous, bas. Mesures : 8 coupes sur 9 à moins de 40 ms d'un coup de basse, code QR relu par machine. PAS vue en mouvement ni écoutée.

## Version classe 8 (14 déc.) : vrai montage sur la prod, bulles en avant

Demande de Philippe : revoir les plans un par un pour qu'ils collent à la prod, mettre le bruit des bulles en avant, et monter comme dans le hub audiovisuel et la pub Nike. Recettes : `recherches/video-de-presentation/monter-prod.sh` (image et mélange) et `bruitages-prod.py` (bruitages). Durée : 27,4 s. Musique sous droits : classe seulement.

Méthode reprise des leçons de montage : dérushage à l'image (les éclats de bulles sont repérés par différence d'images, puis vérifiés en grand, parce que le son de la prise ne suffit pas à les dater), coupes sur les vrais coups de basse et non sur une grille, un geste fort par coup de basse, trois valeurs de plan (large, large avec avance lente, rapproché), planche de raccords à 30 images par seconde pour chaque coupe.

| N° | Dans le film | Source | Valeur | Ce qu'on voit | Ce qui tombe sur la musique |
|---|---|---|---|---|---|
| 1 | 0 à 2,5 | 86,06 à 88,54 | Large, avance lente | Seul dans l'aquarium, deux bulles percées, le titre | L'attente, bulles seules dans le calme |
| 2 | 2,5 à 4,9 | Cinq vues, 88,54 à 91,0 | Cinq vues | Les coulisses, même geste en continu | La basse entre sur la bulle percée |
| 3 | 4,9 à 8,4 | 110,10 à 113,55 | Large, avance lente | Série réussie, bulle dorée, les abysses | La série sur la coupe, la bulle dorée sur le temps (6,8 s) |
| 4 | 8,4 à 9,9 | 114,13 à 115,63 | Rapproché | Les méduses, une bulle percée dans la main | Coup de basse à la coupe |
| 5 | 9,9 à 12,4 | 115,63 à 118,11 | Large | La bulle dorée des abysses, l'éclair | L'éclair sur le coup de basse |
| 6 | 12,4 à 14,8 | 6,69 à 9,16 | Large | À deux, l'aurore percée, la vitre s'ouvre | Les cymbales entrent, l'éclair sur le coup de basse (13,3 s) |
| 7 | 14,8 à 17,3 | 44,09 à 46,58 | Rapproché | La nuit étoilée, bras ouverts, la série | La série sur le coup de basse (15,4 s) |
| 8 | 17,3 à 19,8 | 74,69 à 77,14 | Large | Le cœur de lumière bat | Le battement sur le coup de basse (18,3 s) |
| 9 | 19,8 à 22,3 | 77,14 à 78,39, ralenti de moitié | Large resserré | La supernova éclate | L'éclair sur le dernier coup de basse, puis la basse s'arrête |
| 10 | 22,0 à 27,4 | Carton | | « À vous de jouer. », code QR | La mélodie seule, qui s'éteint |

Son, en quatre pistes : la prod, les souffles dont le sommet tombe sur trois coupes, un coup grave sur la supernova seulement, et les bulles. Chaque bulle percée vue à l'image a son bruit (un « ploc » mouillé et une goutte claire, deux couches au plus), accordé sur la prod (la bémol mineur) et passé dans la même petite salle. Rien sous 120 Hz dans les bruitages, pour laisser la place à la basse. Niveau : crête -1,4 dB.

Vérifié : planche de raccords de chaque coupe (les éclats tombent à moins de trois images des coups de basse), code QR relu par machine. PAS FAIT : la regarder en continu comme un spectateur et l'écouter.

## Version classe 9 (14 déc.) : trois moments mous corrigés

Philippe valide la version 8 et demande d'améliorer encore, à mon jugement. Film regardé image par image (cinq images par seconde, deux planches). Trois moments mous corrigés, sans toucher aux temps forts :

- Les coulisses restaient figées 2,5 s juste après l'entrée de la basse. Au deuxième coup de basse (3,4 s), on se rapproche du mur filmé dans le hall (« Le mur, vu du public »), dans le même geste.
- La fin du plan des abysses était vide (une seconde debout dans le noir). Le plan est joué à 1,25 fois la vitesse (source 115,63 à 118,73) : l'éclair, les ondes et les bulles percées remplissent le plan jusqu'à la coupe.
- La nuit étoilée s'éteignait une seconde avant la coupe. Elle sort sur le temps (16,7 s) et le cœur de lumière a trois secondes pour grandir avant la supernova.

Le reste est celui de la version 8. Vérifié : planche de raccords des coupes touchées, code QR relu par machine. PAS regardée en continu ni écoutée.

## Version classe 10 (14 déc.) : mur net et ralenti recalculé

Philippe demande de peaufiner encore, à mon jugement. Deux défauts techniques corrigés, le découpage et le son ne changent pas :

- Le plan du mur (3,4 à 4,9 s) était un agrandissement de la vignette des cinq vues, donc flou. Il vient maintenant du rush de la caméra (`pont/vues/film-finale-4-dec/mur.mkv`, 1280 × 720, hors dépôt), recadré sur le mur. La recette `monter-prod.sh` prend ce fichier en huitième argument.
- Le ralenti de la supernova mélangeait les images deux à deux (silhouettes dédoublées, vues sur six images consécutives). Les images intermédiaires sont maintenant calculées par compensation de mouvement (`minterpolate`, mode `mci`).

Vérifié : planche de raccords des coupes touchées, six images consécutives du ralenti vues en grand (plus de double contour), code QR relu par machine, crête -1,4 dB. PAS regardée en continu ni écoutée.
