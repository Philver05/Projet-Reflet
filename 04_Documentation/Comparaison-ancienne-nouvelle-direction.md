# Ancienne et nouvelle direction : ce que chacune demande à la machine

Note du 11 novembre 2026.

Ce document compare les deux directions artistiques du projet Reflet du point de vue des ressources. Il sépare trois sortes de chiffres : ceux qui ont été **mesurés**, ceux qui sont **estimés**, et ceux qui restent **à mesurer** une fois le nouveau rendu porté dans TouchDesigner. La conclusion ne sera complète qu'avec ces dernières mesures.

## Les deux directions en une phrase

- **Ancienne direction (septembre à octobre).** Une IA génère en continu de la végétation qui pousse sous les pas. Chaque image projetée sort du modèle de diffusion.
- **Nouvelle direction (depuis le 11 novembre).** Une simulation dessine des lignes de lumière, de l'eau, de la lave et des animaux. L'IA ne génère plus que des fleurs, en images fixes, une seule fois.

## Ce qui a été mesuré

### Ancienne direction

| Mesure | Valeur | Où et quand |
|---|---|---|
| Cadence de l'IA en 1024×832 | 4,3 images par seconde | PC de l'école, 21 octobre |
| Cadence de l'IA en 512×512 | 8,2 images par seconde | Laptop, 1er octobre |
| Cadence de TouchDesigner pendant la génération | 16,9 images par seconde | PC de l'école, 21 octobre |
| Mémoire graphique occupée, IA chargée en 768×640 | 9,7 Go sur 12 | PC de l'école, 11 novembre (`verif_setup.py`) |
| Mémoire graphique en 512×512 | 5,5 Go en moyenne, 5,7 Go au maximum, sur 6 | Laptop, 1 h de test |
| Contraste de l'image au sol | 0,015 | PC de l'école, 30 octobre |
| Taille du réseau TouchDesigner | environ 130 nœuds dans `/project1` | Fichier `reflet.toe` du 10 novembre |

La cadence de 16,9 images par seconde venait en partie de nœuds de mesure laissés en place, et pas seulement de l'IA.

### Nouvelle direction

| Mesure | Valeur | Où et quand |
|---|---|---|
| Cadence de la maquette `lignes.html` | 59,5 images par seconde | MacBook Air, dans le navigateur, 11 novembre |

Cette mesure porte sur la maquette de navigateur, pas sur TouchDesigner. Elle montre que le rendu complet (fluide, 70 000 grains, animaux, finition) tient sur un ordinateur portable sans carte graphique dédiée.

## Ce qui est estimé

| Élément du nouveau rendu | Images en mémoire | Estimation |
|---|---|---|
| Courant ou fluide (512×288, 16 bits) | environ 25 | 30 Mo |
| Grains (320×220, 32 bits) | 4 | 5 Mo |
| Lignes, animaux, fleurs, finition (1280×720, 16 bits) | environ 12 | 90 Mo |
| Banque de fleurs de l'IA (16 images de 256×256) | 16 | 5 Mo |
| **Total** | | **moins de 0,5 Go** |

Cette estimation ne compte que les images. Elle ne compte ni TouchDesigner lui-même, ni Windows. Elle reste à confirmer par une mesure.

## Ce qui reste à mesurer

Le script `03_Developpement/touchdesigner/mesure_setup.py` écrit chaque relevé dans `mesures.csv` : la mémoire graphique utilisée, la charge de la carte, sa puissance en watts et la cadence de TouchDesigner. Il faut faire un relevé dans chacune de ces situations, en attendant dix secondes avant chaque relevé.

| Situation | Quand la mesurer |
|---|---|
| Ancien rendu, IA en marche | Dès maintenant |
| Ancien rendu, IA arrêtée | Dès maintenant |
| Nouveau rendu (lignes seules), IA arrêtée | Mardi 17 ou mercredi 18 novembre |
| Nouveau rendu complet, IA arrêtée | Mardi 24 novembre |
| Nouveau rendu complet, pendant la génération des fleurs | Lundi 23 novembre |

Le tableau ci-dessous sera rempli avec ces relevés.

| | Ancienne direction | Nouvelle direction |
|---|---|---|
| Mémoire graphique pendant l'exposition | 9,7 Go | à mesurer |
| Cadence de ce que voit le public | 4,3 à 8,2 images par seconde | à mesurer (visée : 60) |
| Charge de la carte graphique | à mesurer | à mesurer |
| Puissance consommée par la carte | à mesurer | à mesurer |

## Pourquoi la différence est si grande

Dans l'ancienne direction, **chaque image projetée était une image générée**. Le modèle de diffusion devait donc tourner sans arrêt, à la limite de la carte graphique, et il plafonnait à quelques images par seconde.

Dans la nouvelle direction, **le mouvement vient de calculs simples** : déplacer des grains dans un courant, tracer leur trajectoire, dessiner des formes. Une carte graphique fait cela des dizaines de fois par seconde sans effort. L'IA n'intervient plus qu'au moment où elle apporte quelque chose : fabriquer des fleurs que personne n'a dessinées. Elle travaille une fois, puis elle s'arrête.

## Ce que le projet y gagne

- **La fluidité.** Le public voit une image qui réagit tout de suite, au lieu d'une image qui change quatre fois par seconde.
- **La cohérence.** Une ligne ou un animal garde sa forme d'une image à l'autre, ce que la génération en continu ne garantissait pas.
- **La robustesse.** Si l'IA tombe en panne, l'installation continue de fonctionner avec une fleur de secours.
- **La sobriété.** L'IA n'est sollicitée que quelques minutes pour produire la banque de fleurs, et non pendant toute l'exposition.
- **La portabilité.** La maquette tourne sur un ordinateur portable ordinaire.

## Ce que le projet y perd

Il faut le dire aussi, pour que la comparaison soit juste.

- **L'IA est moins visible.** Dans l'ancienne direction, tout ce qu'on voyait venait d'elle. Dans la nouvelle, elle ne signe que les fleurs.
- **Le rendu est moins photographique.** Les lignes et les animaux sont graphiques, pas réalistes.
- **Le nombre de fleurs différentes est limité** à la taille de la banque, tant que la génération en direct n'est pas activée.
- **Le suivi des personnes devient indispensable**, alors que l'ancienne direction se contentait d'un masque de mouvement.

## La leçon du projet

L'IA générative n'est pas un moteur d'animation. Elle est très bonne pour produire une image que personne n'aurait dessinée, et mauvaise pour tenir un mouvement. Le projet a commencé par lui demander le mouvement. Il lui demande maintenant la seule chose qu'elle fait mieux que le reste, et il confie tout le reste à des outils faits pour ça.
