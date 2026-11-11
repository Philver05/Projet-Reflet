# Analyse de la vidéo envoyée par le professeur

Note du 11 novembre 2026.

Vidéo : « teamLab Borderless Highlight Video », chaîne officielle de teamLab, 2 min 15, publiée le 5 février 2024.
Lien : https://www.youtube.com/watch?v=Xy6Vz3rkd1w

C'est la bande-annonce du musée teamLab Borderless de Tokyo (Azabudai Hills). Elle n'a pas de voix, seulement de la musique et cinq phrases à l'écran. Je l'ai regardée sur 40 images réparties sur toute la durée.

## Ce qu'on y voit

| Moment | Œuvre ou effet | Ce qui se passe |
|---|---|---|
| 0:03 à 0:10, puis 1:38 | Cascade de lignes d'eau | Des milliers de fils de lumière bleue coulent des murs jusqu'au sol et contournent les personnes comme des rochers |
| 0:00 à 0:10 | Pétales | Des pétales rouges et roses tombent et traversent la salle |
| 0:14 à 0:24 | Sphères et lampes | Objets lumineux physiques dans une salle de miroirs (hors de portée du projet) |
| 0:27 | Calligraphie de lumière | De grands traits de pinceau blancs et verts suivent des oiseaux en vol |
| 0:37 à 0:44 | Fleurs | Murs et sol couverts de fleurs très colorées |
| 0:51 à 0:58 | Vagues | Une mer dessinée en lignes bleues, comme une estampe |
| 1:11 | Mur réactif | Une personne touche un mur gris, des motifs en naissent |
| 1:14 à 1:25 | Salle rouge | Une seule couleur, une silhouette noire devant |
| 1:28 à 1:35 | Fleurs géantes, glycines | Des fleurs éclosent au-dessus des gens |
| 1:42 à 1:58 | Banc de poissons | Des poissons bleus et jaunes nagent sur le sol et les murs, autour des visiteurs |

Les cinq phrases de la vidéo : les œuvres sortent des salles, elles se répondent entre elles, elles se relient aux gens, elles vivent dans le même temps que les gens, elles s'influencent et se mêlent.

## Ce qui fait ce style

1. **Du noir partout, et de la lumière très saturée.** Aucun fond clair.
2. **Des lignes plutôt que des taches.** La matière est faite de milliers de traits fins, qui sont les trajectoires de particules. C'est la signature la plus reconnaissable.
3. **Les gens sont des silhouettes noires dans l'image.** Ils font partie du tableau.
4. **Des motifs de la nature** : eau, fleurs, poissons, oiseaux, vagues.
5. **Rien ne tourne en boucle.** teamLab écrit que ses œuvres ne sont pas des images enregistrées : un programme les calcule en direct, et un état passé ne revient jamais.

## Comment c'est fait

teamLab n'utilise pas d'IA générative pour ces œuvres. D'après ses propres pages :

- Pour la cascade, l'eau est simulée par des particules. Le programme calcule leurs trajectoires et trace des lignes le long de leur mouvement. Une personne debout sur le rocher devient elle-même un rocher qui dévie l'eau.
- Pour les fleurs, un programme les fait naître, éclore et se disperser en continu, selon la présence des gens.

Les pages ne détaillent pas le rendu ni le matériel.

## Ce qui est bon à prendre pour Reflet

- **Les lignes d'eau qui contournent les gens.** C'est faisable avec ce qu'on a déjà : la maquette de la rivière fait couler un courant autour des visiteurs, et la variante « Soie » traçait les trajectoires de 262 000 grains. Il faut combiner les deux.
- **Le noir et une seule couleur forte à la fois.** C'est le registre du Magma et de l'Océan que Philippe aime. Les mêmes lignes peuvent être bleues ou rouges.
- **Les fleurs qui naissent près d'une personne immobile.** La recherche sur le public avait déjà fait ressortir l'immobilité comme mécanique forte.
- **Le banc de poissons au sol.** Il existe déjà dans la maquette de l'Océan.

## Ce qui ne sert pas

- Les sphères, les lampes et les salles de miroirs : ce sont des objets physiques.
- Les salles entières couvertes de fleurs : il faut des dizaines de projecteurs.
- L'idée que les œuvres passent d'une salle à l'autre : le projet n'a qu'un sol.

## Où l'IA a sa place

teamLab s'en passe, donc l'IA peut être ce qui distingue le projet. La proposition : **les lignes et l'eau sont calculées par la simulation, et les fleurs sont générées par l'IA.**

- Quand quelqu'un s'arrête, une fleur éclot à ses pieds. L'IA la génère une seule fois, en deux ou trois secondes, puis l'image est figée. Le mécanisme existe déjà (`gel_setup.py`).
- Quand la personne repart, la fleur se défait en pétales, et ce sont des particules de la simulation qui les emportent dans le courant.
- Chaque fleur est unique. Personne ne voit deux fois la même.

Cette répartition respecte la leçon du premier essai : l'IA ne fait aucun mouvement, elle ne fait que des images fixes. Elle réutilise aussi le travail déjà fait sur les fleurs.

## D'autres œuvres dans le même registre

| Œuvre | Auteur | Rapport avec le projet | Lien |
|---|---|---|---|
| Universe of Water Particles on a Rock where People Gather | teamLab | Les lignes d'eau qui contournent les corps | https://www.teamlab.art/ew/waterparticles-rock-azabudai/tokyo/ |
| Flowers and People, Cannot be Controlled but Live Together | teamLab | Les fleurs qui vivent et meurent selon les gens | https://www.teamlab.art/ew/flowersandpeople-azabudai/ |
| WAVE et Arte Museum | d'strict (Corée) | Vagues et nature en très grand format, mais sans interaction avec le corps | https://www.designboom.com/art/dstricts-perpetual-digital-wave-installation-kicks-off-abu-dhabis-public-art-initiative-05-25-2023/ |
| Magic Carpets | Miguel Chevalier | Un tapis de lumière interactif au sol, proche du format du projet | https://www.designweek.co.uk/inspiration/magic-carpets-miguel-chevalier/ |
| Unsupervised | Refik Anadol, MoMA, 2022 | L'exemple le plus connu d'IA dans une œuvre immersive. Le modèle est entraîné sur 138 151 images de la collection, et l'image réagit à la lumière, au mouvement et au son du hall | https://blogs.nvidia.com/blog/moma-ai-art/ |

Pour TouchDesigner, aucun tutoriel ne reproduit exactement ce style. Les briques existent : suivi du corps, particules sur le processeur graphique avec des traînées, et flux optique. Tutoriel de Derivative sur les particules qui suivent le corps : https://derivative.ca/community-post/tutorial/nvidia-body-track-chop-touchdesigner/68875

## Limites de cette analyse

- La vidéo n'a pas été vue en continu, seulement sur 40 images.
- Les noms des œuvres dans le tableau du début sont déduits des images, sauf la cascade et les fleurs, confirmées sur le site de teamLab.
- Les sites officiels de d'strict et de Miguel Chevalier n'ont pas été ouverts : les liens sont des articles de presse.
- La phrase exacte « ni enregistré ni en boucle » n'a pas été retrouvée mot pour mot sur le site de teamLab.
