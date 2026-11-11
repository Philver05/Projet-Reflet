# Nouvelle direction : Magma et Océan

Note du 10 novembre 2026. Remise du projet le 28 novembre.

> **Mise à jour du 10 novembre au soir.** L'histoire de l'île (la roche née de la rencontre entre la lave et la mer) a été testée en maquette et écartée : Philippe n'aime pas le rendu. Le Magma et l'Océan restent les deux univers préférés, mais séparés (`simulations/deux-mondes.html`). **Depuis le 11 novembre, la direction retenue est celle de `simulations/lignes.html`**, inspirée de teamLab (voir `Analyse-video-teamLab.md`) : des lignes de lumière qui contournent les gens, l'eau par défaut qui vire à la lave quand il y a du monde, des animaux faits de points qui gardent leurs distances, et une fleur là où l'on s'arrête, que l'IA générera en image fixe. Les sections « L'histoire » et « Le partage du travail » ci-dessous ne sont donc plus à jour.

## Pourquoi on change

La pousse de fleurs générée par l'IA n'est pas cohérente. Le modèle redessine tout à chaque image, à 5 ou 6 images par seconde. Il ne peut donc pas produire un mouvement fluide ni se souvenir de l'image précédente. On lui demandait la seule chose qu'il fait mal.

## Ce qui est décidé

Après avoir essayé une trentaine de maquettes (dossier `simulations/`), deux éléments sont retenus : le **Magma** et l'**Océan**. Les autres sont abandonnés (lac, rivière, glace, désert, orage, et toutes les directions graphiques).

Les maquettes de référence sont dans `simulations/elements.html`, onglets Magma et Océan. Il faut ouvrir le fichier dans Chrome.

La maquette de l'histoire complète est `simulations/rencontre.html` : l'océan, la lave sous les pas, et la roche qui reste. La case « Montrer la zone donnée à l'IA » affiche le masque qui serait envoyé à StreamDiffusionTD.

## L'histoire

La lave et la mer se rencontrent sous les pas des visiteurs. De leur rencontre naît une terre que personne n'a dessinée d'avance.

- L'océan est là par défaut : eau noire, plancton qui s'allume quand l'eau bouge, banc de poissons.
- Chaque pas ouvre une fissure de magma. Des bulles de lave gonflent et éclatent.
- Là où la lave touche l'eau, elle refroidit et devient une roche qui reste.
- Plus le public marche, plus l'île grandit. Quand tout le monde part, la mer la reprend lentement.

## Le partage du travail entre la simulation et l'IA

| Qui | Fait quoi | Pourquoi |
|---|---|---|
| Simulation (TouchDesigner, 60 images par seconde) | Tout ce qui bouge : lave, eau, plancton, poissons, bulles | Fluide, cohérent, ne plante pas |
| IA (StreamDiffusionTD) | Seulement ce qui ne bouge pas : la surface de la roche refroidie | Sur une image fixe, on ne voit ni sa lenteur ni ses incohérences |

Fonctionnement prévu pour l'IA :

1. La simulation fournit la forme de la roche (un masque).
2. L'IA génère une seule fois la surface de cette roche, puis l'image est figée. Le principe est déjà validé avec `gel_setup.py`.
3. Si la roche dure, l'IA la fait évoluer par étapes fixes : basalte fumant, pierre mouillée, premiers lichens, petites flaques.

Ce que l'IA apporte et que le dessin ne peut pas apporter : chaque île est unique, la matière est presque photographique, et le public ne sait pas à quoi sa terre va ressembler. Sa lenteur devient un effet voulu : la roche se révèle en deux ou trois secondes.

Si l'IA plante, il reste la roche de la simulation. L'installation continue de fonctionner.

## À tester au prochain cours de spécialisation

1. Ouvrir `simulations/rencontre.html` sur le PC de l'école et le montrer au professeur.
2. Noter la version de TouchDesigner et celle de StreamDiffusionTD installées.
3. Test d'une demi-heure : donner à StreamDiffusionTD une forme de roche fixe (un masque blanc sur noir), générer une image avec un prompt de basalte, la figer avec le mécanisme de `gel_setup.py`. Vérifier que l'image reste stable et que le reste du sol n'est pas touché.
4. Sauvegarder le vrai projet de l'école (`reflet.45.toe`) quelque part : il n'est toujours pas sur GitHub, car les fichiers numérotés sont ignorés par git.

## Ce qui reste à faire ensuite

- Portage dans TouchDesigner : le fluide, le plancton, puis les habitants.
- Vérifier la boucle caméra et projection avec ces images sombres, qui devraient moins la provoquer que les fonds clairs.

## Questions ouvertes

- Faut-il que l'IA reste visible et annoncée dans le projet pour l'évaluation ?
- Quelle résolution de génération garder à l'école (512 donne environ 8 images par seconde, 1024×832 en donne environ 2,5) ? Comme l'IA ne fait plus que des images fixes, la grande résolution redevient possible.
