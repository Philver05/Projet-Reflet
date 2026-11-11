# Mécaniques d'interaction pour une projection au sol vue de dessus

Date : 10 nov. 2026. Données disponibles : position et vitesse de chaque personne (pas de squelette, pas de mains). Difficulté estimée pour CE jeu de données.
Limite de la recherche : les moteurs de recherche ont donné des descriptions, pas de vidéos regardées. Tout ce qui n'est pas cité d'une page est marqué [NON VÉRIFIÉ].

## Sources vérifiées (pages ouvertes dans les résultats)
- Boundary Functions : https://www.snibbe.com/art/boundaryfunctions
- Funky Forest / Connected Worlds : https://www.polymorphart.net/art-projects/funky-forest-singapore-art-museum , https://www.vice.com/en/article/the-environment-is-your-playground-in-an-interactive-3d-ecosystem , https://www.creativeapplications.net/project/connected-worlds-interactive-ecosystem-for-nysci-by-design-io/
- The Pool : https://mymodernmet.com/jen-lewin-studio-the-pool , https://www.smithsonianmag.com/arts-culture/dive-into-jen-lewins-interactive-light-pool-180947763
- teamLab Crows : https://www.teamlab.art/w/crows/
- teamLab Flowers Bloom on People : https://www.teamlab.art/w/flowersbloom-on-people/pacelondon/
- teamLab Continuous Life and Death : https://www.teamlab.art/w/continuouslife-death/
- teamLab Nemophila (stillness fait briller) : https://www.teamlab.art/ew/floating_in_the_dark_nemophila_botanical/botanicalgarden/
- Daily tous les jours (21 Balançoires, Walk Walk Dance) : https://www.dailytouslesjours.com/en/work/walk-walk-dance , https://www.dailytouslesjours.com/en/work/musical-swings-touring
- Lumo Play : https://fatherly.com/gear/lumo-interactive-projector-turns-floors-into-game-boards
- EyeClick BEAM : https://eyeclick.com/projectors/beam-interactive-projector
- flOw : https://en.wikipedia.org/wiki/Flow_(video_game) ; Flower : https://en.wikipedia.org/wiki/Flower_(video_game)
- Journey (compagnon anonyme, un seul "chirp") : https://gamedeveloper.com/design/a-personal-journey-jenova-chen-s-goals-for-games
- TouchDesigner sol : https://dmaerzendorfer.github.io/projects/kinectParticles/ , https://lecture2-3d3.pages.dev/en/docs/touchdesigner/optical-flow-particles/ , https://derivative.ca/community-post/tutorial/mastering-blob-tracking-touchdesigner/71454 , https://interactiveimmersive.io/blog/touchdesigner-resources/blob-tracking-tricks-in-touchdesigner/ , https://forum.derivative.ca/t/hardware-for-td-interactive-projections/292259
- Moment Factory : aucune installation de sol précise confirmée. [NON VÉRIFIÉ]
- Body Movies (Lozano-Hemmer, ombres) : https://www.lozano-hemmer.com , détails techniques [NON VÉRIFIÉ]
- Lumo Play : les titres de jeux précis sont partiels (air hockey, pêche, lave, sous-marin), catalogue complet non confirmé.

---
## FAMILLE A. Relation entre deux personnes

### A1. Frontière entre les gens (Voronoi)
- Exemple : Boundary Functions, Scott Snibbe, 1998. Un seul visiteur, rien ne se passe. À deux, une ligne se trace entre eux. À plus, le sol se divise en cellules (tout le espace plus proche d'une personne que des autres). Lien ci-dessus.
- Pourquoi ça marche : le dispositif révèle l'espace invisible entre les gens, il n'existe qu'à plusieurs. Les gens testent en se rapprochant et en s'éloignant.
- Difficulté : FACILE. Voronoi en GLSL ou par distance au plus proche point, à partir des positions.
- Transposition : la ligne est une rivière de lave d'un côté, d'eau de l'autre. Le front entre les deux se déplace quand on avance. Là où deux cellules se touchent, de la vapeur, des étincelles ou du plancton qui s'allume.

### A2. Lien (fil, pont, ligne tendue) entre deux visiteurs
- Exemple : variante classique de Boundary Functions et des lignes entre blobs. Pas de source dédiée vérifiée. [NON VÉRIFIÉ]
- Pourquoi : on voit tout de suite qu'on est "relié" à un inconnu. La tension (élastique, qui casse) donne envie d'en jouer.
- Difficulté : FACILE.
- Transposition : un filament lumineux se tend entre deux visiteurs proches. Au-delà d'une distance, il casse et libère des particules.

### A3. Fusion de mondes quand deux personnes se rejoignent
- Exemple : Journey, deux inconnus, un seul geste de communication (un chant qui émet un pulse de lumière et recharge l'écharpe de l'autre). https://gamedeveloper.com/design/a-personal-journey-jenova-chen-s-goals-for-games
- Pourquoi : la coopération passe par la mécanique, pas par la parole. Une action minuscule suffit.
- Difficulté : FACILE à MOYEN (distance entre deux personnes, durée de proximité).
- Transposition : deux personnes proches 3 secondes font éclore un phénomène que ni l'une ni l'autre ne peut déclencher seule (eau qui devient lave en fusionnant, par exemple).

## FAMILLE B. Immobilité récompensée

### B1. Rester immobile fait pousser quelque chose
- Exemple : teamLab, Flowers Bloom on People : immobile, des fleurs naissent sur les visiteurs puis sur le sol, et se fanent quand on bouge. Lien ci-dessus. Aussi Continuous Life and Death et Nemophila (immobile, les fleurs brillent et émettent un son).
- Pourquoi : inverse l'habitude (on s'attend à ce que bouger déclenche). Donne un moment calme et photogénique, et un secret à raconter ("si tu ne bouges pas...").
- Difficulté : FACILE. La vitesse est donnée. Il suffit d'un compteur de temps d'immobilité par personne.
- Transposition : le visiteur immobile 5 s, le plancton lumineux s'allume autour de ses pieds. 15 s : une créature s'approche. Bouger la fait fuir (comme le banc de poissons).

### B2. Lenteur récompensée (trop de vitesse effraie)
- Exemple : Sprossen, How Slow Can You Grow (projet étudiant, Lumo Play). https://ixd-exhibit.uqcloud.net/archive/2023/teams/sprossen/
- Pourquoi : transforme la marche en geste attentif.
- Difficulté : FACILE.
- Transposition : en marchant doucement, la lave refroidit en croûte. En courant, elle gicle.

## FAMILLE C. Objectif collectif

### C1. Eau partagée à répartir
- Exemple : Funky Forest (2007) et Connected Worlds (NYSCI) : les enfants créent des arbres avec leur corps, détournent l'eau avec des bûches. Un arbre non arrosé meurt, la santé de la forêt détermine les créatures. https://www.polymorphart.net/art-projects/funky-forest-singapore-art-museum
- Pourquoi : ressource limitée et visible, conséquences lisibles, négociation spontanée entre inconnus.
- Difficulté : MOYEN (simulation de flux + obstacles = les personnes). Les bûches physiques ne sont pas nécessaires : les corps font barrage.
- Transposition : de l'eau coule dans l'image. Les gens sont des rochers qui la détournent vers des zones sombres à "réveiller" (plancton).

### C2. Remplir une jauge ensemble
- Exemple : jeux de remplissage collectifs de type Lumo Play. Détails [NON VÉRIFIÉ].
- Pourquoi : objectif compréhensible en 2 secondes.
- Difficulté : FACILE.
- Transposition : le sol est une mer sombre. L'énergie cumulée de toutes les personnes charge un "cœur" de lave au centre. À 100 %, éruption générale (cycle).

### C3. Protéger quelque chose de fragile
- Exemple : jeux "Protect Your Planet" (BEAM). https://eyeclick.com/projectors/beam-interactive-projector
- Difficulté : MOYEN.
- Transposition : un œuf ou une braise au centre. Les visiteurs forment un cercle pour le garder au chaud contre une marée qui monte.

## FAMILLE D. Créature qui a un comportement envers toi

### D1. Banc qui fuit ou suit (déjà maîtrisé par l'étudiant)
- Exemple : flOw (créature qui évolue en mangeant, difficulté ajustée par les choix du joueur) ; Flower (les pétales suivent le pétale principal, plus il y en a, plus ils vont vite). Wikipedia ci-dessus.
- Pourquoi : un comportement lisible provoque de l'empathie sans texte.
- Difficulté : FACILE (boids avec attraction ou répulsion aux positions).
- Transposition : comportement qui dépend de la personne : calme = poissons curieux, vitesse = fuite, immobile = ils se posent sur toi.

### D2. Créature qui s'attache à une personne
- Exemple : teamLab Crows : des corbeaux se chassent, ceux qui frappent un visiteur ou se heurtent se transforment en fleurs. https://www.teamlab.art/w/crows/
- Pourquoi : mort et renaissance ludique, jamais punitif.
- Difficulté : MOYEN (assignation créature-personne, suivi avec identités stables).
- Transposition : une lucioles s'attache à la première personne qui s'arrête. Elle la suit. Si deux personnes sont proches, elle peut changer d'hôte. [Identités stables entre deux frames : à tester.]

### D3. Créature qui joue, pas qui fuit
- Exemple : Lumo Play (poissons, lave) et flOw. [NON VÉRIFIÉ pour les détails]
- Transposition : un banc qui "taquine" : s'approche, tourne autour, fuit si on le touche, revient. Une règle de timide/curieux.

## FAMILLE E. Rythme et son

### E1. Lignes ou zones qui déclenchent des notes
- Exemple : Daily tous les jours, Walk Walk Dance : on marche, saute ou danse sur des lignes pour déclencher la musique. https://www.dailytouslesjours.com/en/work/walk-walk-dance ; 21 Balançoires : la musique n'est harmonieuse que quand les inconnus coopèrent. https://www.dailytouslesjours.com/en/work/musical-swings-touring
- Pourquoi : le son récompense instantanément, la coopération donne l'harmonie.
- Difficulté : MOYEN (zones + synthèse sonore OSC/Audio, haut-parleurs requis).
- Transposition : chaque cellule de Voronoi a une note. Quand deux visiteurs s'approchent, l'accord est consonant. Eloignés, dissonant.

### E2. Pulse et onde
- Exemple : The Pool, Jen Lewin : chaque pas déclenche des ondes de lumière qui se combinent. https://mymodernmet.com/jen-lewin-studio-the-pool
- Difficulté : FACILE (équation d'onde 2D en GLSL avec feedback).
- Transposition : chaque arrêt brusque émet une onde dans l'eau qui fait vibrer le plancton.

## FAMILLE F. Ombre et empreinte

### F1. Ombre qui révèle
- Exemple : Body Movies (Lozano-Hemmer) : les ombres des passants dévoilent des portraits projetés. Détails techniques [NON VÉRIFIÉ].
- Difficulté : MOYEN (une silhouette est possible avec la détection de forme, mais pas de squelette).
- Transposition : une ombre projetée par une "lumière" fictive qui se déplace, et qui révèle ce qui est caché dans le sol. [Détail de l'étudiant : ombre en blob, pas de membres.]

### F2. Empreinte durable (déjà fait : "une trace me suit")
- À dépasser : l'empreinte n'est qu'une base. Voir famille K.

## FAMILLE G. Secret à découvrir

### G1. Zone cachée qui n'apparaît qu'en combinaison
- Exemple : Nemophila (teamLab) : l'immobilité proche déclenche une lumière et un son qui se propagent. Lien ci-dessus. Principe de "chasse au secret" sans source dédiée. [NON VÉRIFIÉ]
- Pourquoi : les gens parlent d'un secret ("tu as vu quand on s'est mis à trois ?").
- Difficulté : FACILE (condition sur nombre de personnes, durée, formes).
- Transposition : trois personnes alignées 4 s ouvrent une fissure de lave. Quatre personnes immobiles en carré font émerger un monstre marin. Aucune indication à l'écran.

## FAMILLE H. Transformation du monde par accumulation

### H1. L'écosystème évolue avec le temps total passé
- Exemple : Funky Forest : la santé de la forêt détermine les créatures. Connected Worlds : paysages qui changent selon l'eau reçue.
- Difficulté : MOYEN (variables globales, simulation lente).
- Transposition : le sol commence en lave nue. Plus il y a eu de passage, plus l'océan monte, plus de plancton, puis poissons.

## FAMILLE I. Cycle, compte à rebours

### I1. Marée / jour-nuit en boucle de 3 minutes
- Exemple : Connected Worlds (cycle de l'eau). The Pool est inspirée de pools de marée (anecdote de l'artiste).
- Pourquoi : donne une structure (début, pic, fin) et une raison de rester pour voir "la suite".
- Difficulté : FACILE (variable temps).
- Transposition : toutes les 3 min la marée monte et efface tout, ou la lave prend le sol, puis tout recommence en nouvelles couleurs.

## FAMILLE J. Règles émergentes

### J1. Ressources limitées et conséquences
- Exemple : flOw (pas de mort, mais descente de plan), Flower (impossible de perdre). Les deux évitent l'échec punitif.
- À retenir : pas de score. Seulement des réactions.

## FAMILLE K. Souvenir laissé pour le visiteur suivant

### K1. Le monde garde la mémoire des passages précédents
- Exemple : Funky Forest et Connected Worlds. Principe de persistance partagé. Pas d'exemple dédié vérifié pour une "mémoire lente". [NON VÉRIFIÉ]
- Difficulté : MOYEN (texture de feedback à décroissance lente + sauvegarde périodique).
- Transposition : les chemins marchés par les visiteurs précédents deviennent des rivières ou des fissures. Le visiteur suivant les "réveille" en marchant.

---
## Contraintes TouchDesigner utiles (sources)
- Blob Track TOP + instancing pour sol interactif (Derivative) : https://derivative.ca/community-post/tutorial/mastering-blob-tracking-touchdesigner/71454
- Réduire et flouter l'entrée avant le blob tracking : https://interactiveimmersive.io/blog/touchdesigner-resources/blob-tracking-tricks-in-touchdesigner/
- Particules GPU + optical flow, variante sol : https://lecture2-3d3.pages.dev/en/docs/touchdesigner/optical-flow-particles/
- Projet Kinect-Particles (sol, blob + particules) : https://dmaerzendorfer.github.io/projects/kinectParticles/
- Attention : la boucle caméra-projecteur (déjà connue du projet) exige un filtre IR ou un masque, sinon l'image projetée est vue comme du mouvement.

---
## 10 COMBINAISONS, de la plus simple à la plus ambitieuse

1. **La frontière vivante (A1 + I1)** : sol moitié lave moitié eau, séparé par la ligne Voronoi entre les gens. Cycle de 3 min. Simple, 2 à 3 jours. Effet visible dès deux personnes.

2. **Le calme qui éclot (B1 + E2)** : rester immobile fait s'allumer du plancton, un arrêt brusque émet une onde. Bouger fait éteindre. Très peu de logique, très photogénique. 2 jours.

3. **Le fil entre nous (A2 + E1)** : fil lumineux entre deux visiteurs, sa tension joue une note. Si on s'éloigne trop, il casse en étincelles. 3 jours.

4. **Le banc timide (D1/D3 + B1)** : le banc de poissons devient curieux si tu es immobile, fuit si tu bouges. Ça demande de réutiliser ce qu'il a déjà. 3 jours.

5. **La braise à garder (C3 + I1)** : une braise au centre, la marée monte et l'éteint, il faut former un cercle pour la protéger. Objectif collectif lisible. 4 jours.

6. **Le secret à trois (G1 + A3)** : trois personnes immobiles en triangle ouvrent une faille cachée. Rien n'est écrit à l'écran. Bouche-à-oreille. 4 jours.

7. **Le cœur de lave (C2 + H1)** : l'énergie de tous charge un volcan qui monte pendant le cycle, puis éruption collective et le monde est transformé jusqu'à la prochaine fois. 5 jours.

8. **La luciole adoptée (D2 + A3 + K1)** : une luciole s'attache à la première personne immobile, change d'hôte si deux personnes se rapprochent, laisse une trace durable pour le suivant. Demande des identités stables. 6 jours.

9. **La rivière partagée (C1 + K1 + E1)** : de l'eau coule, les corps détournent le courant vers des zones sombres à réveiller, l'harmonie sonore grimpe quand tout est irrigué. Inspiré de Funky Forest. 7 jours.

10. **Le monde qui se souvient (H1 + K1 + I1 + G1 + D1)** : un cycle complet (lave, marée, vie), une mémoire lente des chemins, un banc, un secret caché. La plus ambitieuse, 10 jours. À garder comme version cible avec les combos 1 et 2 en filet de sécurité.

Plan de repli recommandé : livrer 1 et 2 en premier (4 à 5 jours), puis ajouter 4 ou 7 selon le temps. Chaque étape reste complète seule.

## Ce qui est incertain
- Les mécaniques exactes de Moment Factory et de Body Movies [NON VÉRIFIÉ].
- La stabilité de l'identité d'une personne d'une image à l'autre (nécessaire pour D2, A2, 8). À tester avant de s'y engager.
- Les temps de réalisation sont des estimations, pas des mesures.
