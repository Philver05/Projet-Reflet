# Recherche de directions visuelles (10 novembre 2026)

Ce document réunit quatre recherches web faites le 10 novembre 2026, après le constat que la végétation générée par diffusion est jolie mais ni spectaculaire ni cohérente dans le temps. Il sert à choisir une direction pour la présentation publique du 28 novembre.

**Comment lire ce document.** Un lien marqué « ouvert » a été réellement lu. Un point marqué [UNCLEAR] vient d'un résumé de moteur de recherche, d'une page tronquée ou de connaissances générales. Les durées de travail sont des estimations, pas des mesures. Aucune piste n'a encore été testée sur le PC de l'école.

## 1. Le constat de départ

SD-Turbo génère chaque image presque indépendamment. Il ne sait pas qu'une fleur existait à l'image précédente. Le mélange de trois prompts (feuilles, bourgeons, fleurs) donne un changement de style, pas une plante qui grandit. La cohérence doit donc venir d'un système qui garde son état d'une image à l'autre : une simulation, ou une entrée qui accumule. L'IA, si elle reste, ne fait que la matière.

Le montage impose quatre contraintes à toute piste :

- La caméra voit les gens du dessus. Elle capte des taches en mouvement, pas des gestes ni des visages.
- Le visiteur marche dans l'image. La réaction doit apparaître sous ses pieds, tout de suite.
- La projection au sol perd du contraste en lumière ambiante. Il faut un fond très sombre et des couleurs saturées et lumineuses.
- La boucle caméra/projection existe déjà. Chaque piste doit rester compatible avec le masque de boucle ou un filtre infrarouge.

## 2. Ce que l'IA permet réellement

### StreamDiffusionTD récent

Source ouverte : la page « What's new » de DotSimulate (https://dotsimulate.com/docs/streamdiffusiontd/whats-new).

Depuis la version 0.4.0, ControlNet, IP Adapter, StreamV2V et LoRA tournent ensemble sous TensorRT. Les limites de 2024 sont périmées.

| Fonction | Ce qu'elle apporte | Paramètres cités |
|---|---|---|
| Feature Injection (StreamV2V) | Cohérence d'une image à l'autre | `Fienable`, `Fistrength`, `Fithreshold` |
| ControlNet | L'IA suit la structure de l'entrée au lieu de l'inventer | `Cncachedecay` (0 à 1) |
| IP Adapter | Une image de référence verrouille la palette et la matière | `Ipadapterscale` |
| LoRA | Un style réglable en direct | poids |
| Feedback Loop FX | Retour de la sortie vers l'entrée, tout fait | `inject_radius`, `noise_amount` |

[UNCLEAR] La version installée sur le PC de l'école n'est pas connue. Si c'est une 0.2.x, ces options n'y sont pas toutes. La VRAM est déjà à 9,8 Go sur 12 sans ControlNet : il faut ajouter un seul élément à la fois, en 512×512, et mesurer.

### Modèles plus récents : exclus

Daydream Scope (LongLive, Krea Realtime, StreamDiffusionV2) demande 24 Go de VRAM au minimum (README ouvert : https://huggingface.co/daydreamlive/scope/blob/main/README.md). StreamDiffusionV2 a été testé sur 24 Go et plus (https://arxiv.org/html/2511.07399v2). Aucun n'est réaliste sur 12 Go en trois semaines. Le nuage (RunPod) dépend du réseau et n'est pas conseillé pour une présentation publique.

### Recettes de stabilité

Ces recettes ne sont pas sourcées par des réglages d'artistes publiés. Ce sont des points de test.

1. Faire accumuler l'entrée dans une mémoire lente (Feedback TOP, décroissance 0,98 à 0,995), pour que l'IA reçoive presque la même image d'une fois à l'autre.
2. Garder un seed fixe et un bruit d'entrée ancré au sol.
3. Mélanger la sortie dans le temps avant la projection.
4. Alimenter un ControlNet avec la simulation, avec un poids bas (0,4 à 0,6).
5. Verrouiller le style avec IP Adapter et la planche bioluminescente validée (échelle 0,6 à 0,8).

### IA sans temps réel

Des matières, des sprites ou des boucles vidéo générés à l'avance en haute qualité, puis révélés et animés par le mouvement. C'est fiable et net le jour J, mais ce n'est plus de l'IA en temps réel. Aucune installation publique documentée de ce type n'a été trouvée.

## 3. Techniques TouchDesigner

Faits vérifiés sur la documentation Derivative :

- Le build officiel courant est 2025.33230. Les POPs (particules GPU) demandent la série 2025. [UNCLEAR] La version du PC de l'école est à confirmer.
- L'Optical Flow TOP donne la vitesse réelle des personnes (canaux R et G). Il demande Windows et une carte NVIDIA de série 3000 ou plus (https://derivative.ca/UserGuide/Optical_Flow_TOP).
- Le NVIDIA Flow TOP existe toujours, mais il est volumétrique, lourd, et pensé pour une caméra en perspective. Un fluide vu du dessus se fait plus sûrement en GLSL 2D.
- MediaPipe est entraîné sur des personnes vues de face. Il est peu fiable en vue zénithale. Le masque de mouvement reste le signal principal.

### Classement par effet obtenu pour le temps investi

| Rang | Technique | Ce que voit le public | État persistant | Séances | Point de départ |
|---|---|---|---|---|---|
| 1 | Fluide ou encre 2D | Tourbillons colorés sous les pas | Oui | 1 à 2 | https://github.com/kamindustries/touchFluid (MIT) |
| 2 | Physarum | Réseaux de veines lumineuses qui se tissent et suivent les gens | Oui | 1 à 2 | https://derivative.ca/community-post/asset/physarum-transport-network-clean-tox/65070 |
| 3 | Réaction-diffusion | Taches, coraux, labyrinthes qui poussent et restent | Oui | 1 | https://derivative.ca/community-post/tutorial/reaction-diffusion-touchdesigner-tutorial-19/71701 |
| 4 | Ondes d'eau | Rides circulaires à chaque pas | Oui | 1 | À écrire en GLSL |
| 5 | Bancs de poissons (boids) | Des créatures qui fuient les pieds ou les suivent | Oui | 2 | https://github.com/DBraun/TouchDesigner_Shared (dossier `Starters/boids`, GPL-3.0) |
| 6 | Particules GPU | Des millions de points emportés par le mouvement | Oui | 2 | POPs, ou `Starters/optical_flow_particles_compute` du même dépôt |
| 7 | Voronoï et fissures | Le sol se découpe ou se craquelle | Non | 1 | https://derivative.ca/community-post/tutorial/glsl-snippets-voronoi-effect-touchdesigner/71447 |
| 8 | Sol déformé | Le sol se creuse, les étoiles se courbent | Non | 1 | À écrire en GLSL |

Autres ressources ouvertes : une seconde implémentation du physarum (`Starters/Physarum` du dépôt DBraun), une version WebGL lisible (https://github.com/amandaghassaei/gpu-io/tree/main/examples/physarum), un tutoriel de peinture liquide (https://derivative.ca/community-post/tutorial/generative-liquid-paintings-touchdesigner/68643) et un tutoriel POPs (https://derivative.ca/community-post/tutorial/wavy-particle-systems-touchdesigner-using-pops/73315).

À écarter dans le délai : la croissance différentielle et la colonisation d'espace (aucun composant prêt trouvé), Lenia (difficile à régler, instable), le ray marching (coûteux, peu utile vu du dessus).

### Combinaisons qui se renforcent

- Fluide, particules et halo : les particules flottent dans le courant.
- Physarum et réaction-diffusion : un réseau de veines qui nourrit des taches. C'est la suite naturelle du lichen et du mycélium.
- Poissons et physarum : les poissons laissent des traînées lumineuses.
- Ondes, Voronoï et palette : un décor graphique, avec des créatures par-dessus.

### Finition

Ces conseils viennent de connaissances générales, sans source ouverte. [UNCLEAR]

- Halo à plusieurs échelles, palette en dégradé avec dérive lente de teinte, grain léger.
- Couleurs qui portent au sol : cyan, orange, magenta, jaune. Les bleus profonds et les rouges sombres s'effacent.
- Les détails de moins de 5 à 10 cm sont illisibles pour un passant.
- Un éclat immédiat sous le pied, puis l'effet lent derrière. Au-delà d'environ 100 ms, la réaction semble décalée.

## 4. Références d'installations

### Créatures et écosystèmes

| Référence | Ce que fait le visiteur | Idée à reprendre |
|---|---|---|
| Epilog, Schnellebuntebilder, Dresde ([Wired](https://wirednews.pages.dev/2014/07/a-trippy-light-show-that-lets-you-dance-with-light-and-shadows)) | Il marche et fait fuir des bancs de poissons projetés au sol | Aucune consigne, et les gens finissent par danser |
| Living Image, Arcstream, Science Museum ([SlashGear](https://www.slashgear.com/arcstream-living-image-interactive-floor-at-the-science-museum-3011417/)) | Un bassin projeté ondule, les poissons réagissent aux pas | Combiner l'ondulation de l'eau et la fuite des poissons |
| Koi pond, teamLab ([Colossal](https://www.thisiscolossal.com/?p=70444)) | Les carpes éclatent en fleurs au contact | La collision avec le visiteur devient un petit événement |
| Connected Worlds, Design I/O ([Creative Applications](https://www.creativeapplications.net/project/connected-worlds-interactive-ecosystem-for-nysci-by-design-io/)) | Les visiteurs détournent une eau en quantité limitée | Une ressource partagée qui force la coopération |

### Silhouette, ombre et texte

| Référence | Ce que fait le visiteur | Idée à reprendre |
|---|---|---|
| Body Movies, Rafael Lozano-Hemmer ([site](https://www.lozano-hemmer.com/body_movies.php)) | Des portraits apparaissent seulement dans son ombre | Le corps révèle une image cachée |
| The Treachery of Sanctuary, Chris Milk ([Vice](https://www.vice.com/en/article/how-it-works-chris-milks-ithe-treachery-of-sanctuaryi)) | Son ombre se dissout en oiseaux, puis reçoit des ailes | Un récit en trois actes |
| Text Rain, Utterback et Achituv ([SIGGRAPH](https://history.siggraph.org/?p=15580)) | Des lettres tombent et se posent sur lui | Une règle physique comprise en deux secondes |
| Interstitial Fragment Processor, Golan Levin ([Flong](https://flong.com/archive/projects/ifp/index.html)) | Les vides entre les corps deviennent des masses qui tombent | L'espace entre les gens devient la matière |
| In Order to Control, NOTA BENE Visual ([My Modern Met](https://mymodernmet.com/nota-bene-visual-in-order-to-control/)) | Un texte défile au sol, son ombre le renvoie au mur | Les gens se placent côte à côte pour tout lire |

### Géométrie, son, jeu, fluides

| Référence | Ce que fait le visiteur | Idée à reprendre |
|---|---|---|
| Boundary Functions, Scott Snibbe ([site](http://www.snibbe.com/projections/boundaryfunctions)) | Des lignes de Voronoï se tracent entre les personnes | Même montage que Reflet. Rien n'apparaît pour une personne seule |
| Magic Carpets, Miguel Chevalier ([Vice](https://www.vice.com/en_us/article/gvwekj/chevalier-magic-carpet-in-england)) | Des motifs kaléidoscopiques changent sous ses pieds | Des motifs de tapis qui se transforment au passage |
| Footfalls, Levin et Lieberman ([Flong](https://flong.com/archive/projects/footfalls/index.html)) | Plus il frappe fort du pied, plus d'objets tombent | L'intensité du pas pilote la quantité |
| Piano Stairs, Vivid Sydney ([site](https://www.vividsydney.com/event/light/piano-stairs)) | Chaque marche joue une note | Une note par zone du sol |
| Laser Forest, Marshmallow Laser Feast ([memo.tv](https://memo.tv/projects/2013/laser-forest/)) | Il traverse des tiges qui déclenchent lumière et son | Un paysage sonore qui se traverse |
| Wonderground, Moment Factory ([Daily Hive](https://dailyhive.com/vancouver/wonderground-interactive-playground-oakridge-park-vancouver)) | Sept jeux projetés au sol | Un objectif lisible en deux secondes |
| The Vehicle of Nature, Universal Everything ([site](https://www.universaleverything.com/art/the-vehicle-of-nature)) | Il regarde des fluides contourner des obstacles | Fluides turbulents au sol, registre cosmique |
| Rain Room, Random International ([Wikipédia](https://en.wikipedia.org/wiki/Rain_Room)) | La pluie s'arrête autour de lui | Le sol est plein, et le visiteur crée un vide |
| Vlny, Bardejov ([Derivative](https://derivative.ca/community-post/become-part-visual-interactive-touchdesigner-installation/75264)) | Une caméra le transforme en particules | Aucune consigne. C'est un mur, pas un sol |

Non vérifiés, à ne pas citer sans les rouvrir : Funky Forest, Graffiti Nature et Universe of Water Particles (teamLab), Milky Way (vvvv), Lacoste Lighthouse, Living Light. Rien de vérifié sur Refik Anadol, d'strict, Ouchhh, Nonotak ni sur les festivals de lumière.

### Ce qui fait fonctionner un sol auprès du public

- **Aucune consigne.** Epilog, Connected Worlds et Vlny laissent le public découvrir en bougeant.
- **Une règle comprise en deux secondes.** Text Rain et Boundary Functions.
- **Quelque chose de plus à plusieurs.** Boundary Functions ne réagit qu'à deux personnes. Connected Worlds force la coopération.
- **Un seul système central.** Design I/O a limité Connected Worlds à l'eau pour garder le message clair ([Vice](https://www.vice.com/en/article/the-environment-is-your-playground-in-an-interactive-3d-ecosystem)).

[UNCLEAR] Aucune étude n'a été trouvée sur la durée d'attention devant un sol interactif.

## 5. Concepts candidats

| Concept | Ce que voit le public | Technique | Place de l'IA | Risque |
|---|---|---|---|---|
| A. Mycélium lumineux | Des veines de lumière poussent depuis chaque pas et relient les personnes entre elles | Physarum, puis réaction-diffusion | Matière par-dessus, facultative | Tox à adapter au masque, licence non indiquée |
| B. Banc de lumière | Des créatures fuient les pieds, puis reviennent quand on s'arrête | Boids GPU, traînées | Aucune, ou créatures générées à l'avance | Deux séances, starter non lu |
| C. Encre vivante | Chaque pas pousse de l'encre qui tourbillonne et se mélange | Fluide 2D, flux optique | Matière légère par-dessus | L'IA redessine tout si elle est trop forte |
| D. Frontières | Chaque personne reçoit une cellule colorée, les bords dépendent des autres | Voronoï sur les positions | Aucune | Demande de suivre des positions, pas seulement un masque |
| E. Pipeline actuel réparé | La végétation actuelle, plus stable et plus riche | Entrée accumulée, Feature Injection, IP Adapter | Centrale | Dépend de la version installée et de la VRAM |
| F. Champ d'étoiles | Des points de lumière attirés ou repoussés par les corps | Particules, flux optique | Aucune | Référence non vérifiée, POPs à confirmer |
| G. Sol-clavier | Des zones jouent une note quand on s'y tient | Occupation par zone, son | Aucune | Change la nature du projet (sonore) |

## 6. Recommandation

**Le concept A, le mycélium lumineux, avec E comme couche facultative.**

- Il garde l'idée du projet : quelque chose pousse sur ton passage. Le travail déjà fait (masque, énergie, alignement, pollen, gel) reste utile.
- Le physarum fait une vraie croissance cohérente, parce que son état persiste.
- Il a un effet social naturel : ce type de réseau relie les sources de nourriture entre elles. Si chaque personne en est une, des veines se tissent entre les visiteurs. C'est le « plus à plusieurs » que les références signalent comme décisif.
- L'IA peut rester, en matière par-dessus le réseau. Si elle pose problème, l'installation tient sans elle.

Le concept B est le second choix : c'est le plus lisible pour un public, avec deux références vérifiées, mais il abandonne l'idée de pousse.

## 7. Questions à trancher

1. L'IA doit-elle rester visible dans le projet (exigence du cours ou du portfolio) ?
2. Quelle version de TouchDesigner et de StreamDiffusionTD tourne sur le PC de l'école ?
3. La salle sera-t-elle dans le noir, et quelle sera la taille de l'image au sol ?
4. Combien de personnes à la fois dans l'image ?
5. Y aura-t-il du son ?

## 8. Premier test proposé

Une séance, sur une copie du projet, sans rien retirer : charger le `PHYSARUM.tox`, lui injecter le masque de mouvement comme nourriture, et filmer le résultat au sol. Si le réseau suit les pas et relie deux personnes, la direction est validée. Sinon, on passe au concept B ou C avec ce qu'on a appris.
