# Recherche 2 : l'IA générative dans les installations publiques (2023 à 2026)

Limites : la recherche web (outil américain, résumés automatiques) a donné peu de pièces documentées. Aucune installation de SOL avec StreamDiffusion + caméra de dessus n'a été trouvée. Les cadences réelles sont rarement publiées. Tout ce qui vient de mes connaissances générales et non d'une page lue est marqué [NON VÉRIFIÉ].

## 1. Exemples trouvés (liens ouverts et lus, sauf mention)

### Epsilon, miroir de carnaval IA, MAD//Fest 2025
https://solarflarestudio.co.uk/work/epsilon-real-time-ai-carnival-booth-mad-fest-2025
- Visiteur : se place devant un miroir et se voit transformé en direct.
- IA : StreamDiffusion + TouchDesigner, sur GPU local, sans nuage.
- Cadence : non publiée ("assez proche du temps réel"). Résolution non publiée.
- Pourquoi ça marche : concept familier (miroir déformant de foire), la déformation est le sujet, donc l'imperfection est acceptée. Fonctionné 2 jours sans panne. Le visiteur repart avec une image générée de lui-même (souvenir partagé). Une file d'attente s'est formée.
- Leçon : la latence est la contrainte principale, le matériel local est préférable.

### Neuron Mirror (truetrue.studio), ETH Zurich, University:Future Festival 2025
https://truetrue.studio/project/ai-mirror
- Visiteur : des danseurs bougent devant un Kinect2, ils peuvent aussi changer le prompt et le style par une interface.
- IA : StreamDiffusion transforme le mouvement en visuels abstraits colorés sur un grand écran face à la piste.
- Cadence annoncée : "jusqu'à 50 images par seconde" (chiffre du studio, non vérifié, probablement sur une carte puissante et en basse résolution).
- Pourquoi ça marche : sortie abstraite (pas de forme précise à respecter), mouvement qui pilote le style, et un "écran explicatif" qui montre le réseau au travail, ce qui donne du sens à l'IA.

### Transformirror (Daito Manabe et Kyle McDonald) [lien cité par la recherche, page Medium en 403, contenu NON VÉRIFIÉ]
https://kcimc.medium.com/realtime-diffusion-in-the-cloud-f497e66d4f92
- Selon le résumé de recherche : SDXL Turbo en 1024×1024 accéléré par stable-fast, miroir en temps réel, programmé au festival KIKK (Belgique). Date du festival [NON VÉRIFIÉ].

### Learning to See (Memo Akten, 2017, version temps réel)
https://digitalartarchive.siggraph.org/?p=28442
- Visiteur : déplace des objets du quotidien sur une table, une caméra les filme.
- IA : des réseaux de neurones réinterprètent l'image en paysages (eau, feu, fleurs, images Hubble). Le réseau change toutes les 30 secondes.
- Montré à Barbican, Ars Electronica Center, collection M+ (selon les pages SIGGRAPH et Onassis).
- Pourquoi ça marche : la métaphore est lisible (le visiteur voit que "sa table devient un paysage") et le réseau change lentement. Pré-diffusion, mais la logique de design reste la référence.

### Sorolla, a new dimension (2023), cabine photo en galerie
https://carlesanton.github.io/projects/sorolla
- Visiteur : se fait photographier, reçoit un portrait peint dans le style du peintre.
- IA : diffusion entraînée sur le style de l'artiste, résultat sur grand écran de la galerie.
- Souvenir : lien numérique instantané par code QR.
- Cadence : image par image (pas de temps réel). Cela montre que le souvenir à emporter ne demande aucune fluidité.

### PHI AI Photobooth (DPT)
https://dpt.co/en/projects/phi-ai-photobooth
- Cabine construite pour une exposition, portrait transformé selon le thème, souvenir qui fait circuler l'identité de l'expo. Chiffres d'achalandage donnés par le fournisseur, [NON VÉRIFIÉ] de façon indépendante.

### I & AI: Mirror (Inspace, Édimbourg, oct. 2025)
https://inspace.ed.ac.uk/i-and-ai-mirror/
- Prototype en pop-up, public et IA s'observent et se façonnent. Pas de détail technique lu.

### The Theater Machine (ACM, 2025)
https://dl.acm.org/doi/10.1145/3757374.3771519 (403, seulement le résumé de recherche : suivi du mouvement dans un foyer de théâtre, image miroir générée, poste de travail local). Détails [NON VÉRIFIÉ].

### Outils de la filière
- StreamDiffusionTD (DotSimulate), entrées audio, capteur, caméra, pilotage par Python, MIDI, OSC : https://blog.daydream.live/real-time-generative-art-a-guide-to-streamdiffusion-and-touchdesigner/ (apparu dans la recherche, la page n'a pas pu être relue : 404 ensuite).
- Tutoriel officiel Derivative "Magic Mirror Effect" : https://derivative.ca/community-post/tutorial/magic-mirror-effect-working-streamdiffusion-touchdesigner/71161
- Session ITP Camp 2024 "Generative AI for (real-time) Interactive Installations" : https://itp.nyu.edu/camp/2024/session/158
- Daydream Scope (nov. 2025) : modèles vidéo autorégressifs (StreamDiffusionV2, LongLive, Krea Realtime 14B), API pour TouchDesigner : https://www.businesswire.com/news/home/20251106860538/en . Ces modèles demandent beaucoup plus de VRAM que 12 Go [NON VÉRIFIÉ pour Krea 14B en local].
- Sougwen Chung (Spectral, Davos 2025 ; D.O.U.G.) : le dispositif est une collaboration "en direct" robot + IA, l'IA décide d'un trait, un bras physique l'exécute. https://www.technologyreview.com/2025/02/17/1111387/ai-sougwen-chung-art-robots-collaboration/ . Aucune cadence publiée.
- Refik Anadol (Large Nature Model) : sorties pré-générées en projection grand format, aucune pièce interactive documentée trouvée. Il s'agit surtout de contenu pré-calculé joué en boucle.
- Non trouvé : Moment Factory, teamLab, onformative, Klingemann, Herndon, Superblue, Dimension Studio (aucune pièce temps réel diffusion documentée par la recherche). Aucune installation au SOL avec diffusion en temps réel n'a été trouvée. Phantom Floor (app grand public) fait "pousser des fleurs" sous les pas mais sans modèle de diffusion déclaré : https://ximfinity.itch.io/phantom-floor-interactive-projector-floor-app
- Aucun projet d'étudiant viral précis n'a pu être confirmé.

### Constat transversal
Les installations qui marchent ont presque toutes : (a) un miroir ou un portrait (la forme du visiteur est le contenu), (b) une sortie volontairement abstraite ou stylisée, qui masque l'instabilité, (c) un lien de cause à effet évident, (d) du GPU local. Aucune ne demande à l'IA de "dessiner de la végétation cohérente image par image sous des pas", ce qui confirme votre échec initial.

## 2. Réponses

### Q1. Rôles de l'IA qui tolèrent 2 à 8 i/s
1. Image fixe révélée lentement : la simulation à 60 i/s fait apparaître une texture (masque, magma qui avance), l'IA ne produit qu'une image toutes les 0,5 à 2 s, fondue en douceur.
2. Texture de fond lente (cycle de 10 à 60 s) : les changements lents cachent la cadence.
3. Portrait ou souvenir à emporter : une image par visiteur, aucune contrainte de fluidité (Sorolla, Epsilon).
4. Transformation d'une silhouette en style : acceptable en 2 à 8 i/s si le style est abstrait ou pictural (Neuron Mirror).
5. "Rêve" de l'espace quand personne n'est là : mode d'attente, l'IA dérive lentement.
6. Réponse à un mot ou à une voix : l'attente de 1 à 3 s est attendue par le public. [NON VÉRIFIÉ] comme succès documenté, mais logique.
7. Changement de palette ou d'ambiance toutes les 30 s (Learning to See).

### Q2. Astuces de fluidité (techniques courantes, [NON VÉRIFIÉ] sauf mention)
- Interpolation : fondu enchaîné ou flux optique entre deux sorties IA, rendu à 60 i/s dans TouchDesigner (Cross TOP, Optical Flow TOP, Lag).
- Mélange avec la simulation : multiplier ou masquer la sortie IA par un masque de mouvement classique (c'est déjà fait dans le projet avec `comp2`).
- Génération par zones puis gel : l'IA génère une tuile, on la fige, la simulation la révèle (vous avez déjà `gel_setup.py`).
- Déformation par flux optique : déplacer la dernière image IA selon le mouvement mesuré (warp) en attendant la suivante.
- Graine fixe : réduit le scintillement (vérifier que le paramètre de graine est bien constant).
- Mémoire V2V et nombre d'étapes bas (t_index) : plus de cohérence, moins de variété.
- LoRA de style : cohérence stylistique entre images, rend l'abstrait reconnaissable.
- ControlNet : contrôle de la forme, mais coût de cadence. Vérifier qu'il est réellement actif (déjà noté dans le primer).
- Résolution : 512×512 à 8 i/s (ou moins) puis agrandissement, plutôt que 1024×832 à 2,5 i/s.

### Q3. Caméra de dessus (têtes, épaules)
- Flux de mouvement et masque de présence : tout reste utilisable (aucun visage requis).
- La silhouette vue de dessus (blob) en entrée d'image-vers-image, avec un style abstrait ou "carte topographique".
- Compter les gens et leur vitesse : la densité pilote le prompt ou la palette.
- Traces et trajectoires persistantes (chemins) comme squelette de l'image.
- Photo de groupe vue du ciel : souvenir "vue de dessus" (têtes et épaules, anonyme, sans enjeu de visage).
- Couleur des vêtements ou ombre : l'ombre est un bon masque pour l'IA.
- Limite : un modèle image-vers-image lit mal une vue de dessus (têtes). Prévoir un blob de la silhouette plutôt que l'image brute.

### Q4. Souvenir emporté ou partagé
- Photo finale du sol après la visite, image du "passage" du groupe, avec code QR (Sorolla, Epsilon).
- Carte imprimée ou affiche du jour : composition de tous les passages (impression thermique). [NON VÉRIFIÉ] en exemple documenté.
- Mur des passages : une grille des dernières images projetées sur un mur à côté du sol.
- Portrait IA de la silhouette vue de dessus, avec un mot choisi au clavier.
- Vidéo accélérée (timelapse) de la journée envoyée par lien.
- Attention vie privée (Québec, loi 25) : vue de dessus plus anonyme, mais demander un consentement pour toute image conservée ou partagée.

## 3. Huit idées, de la plus sûre à la plus risquée

1. Simulation 60 i/s (magma qui avance, océan qui recule) + texture de fond IA lente (cycle 20 à 60 s). Risque : l'IA devient décorative et passe inaperçue.
2. Souvenir : photo finale du sol avec traces, rendu IA stylisé (Magma et Océan), code QR. Risque : consentement et logistique (impression, réseau).
3. Mode attente "rêve" : sans passant, l'IA dérive lentement et évoque la rencontre lave/mer. Risque : réglages de cohérence, consommation GPU en continu.
4. Révélation lente d'une image fixe : la simulation expose, l'IA fournit seulement la texture haute définition de la zone touchée. Risque : raccords visibles entre tuiles.
5. Réaction globale à la foule : densité et vitesse changent le style ou la palette (lent). Risque : lien de cause à effet peu lisible.
6. LoRA de style propre au projet pour toutes les sorties. Risque : temps d'entraînement et de test avant le 28 nov.
7. Mur des passages en temps différé avec cartes imprimées. Risque : complexité matérielle et temps.
8. Image-vers-image sur la silhouette vue de dessus à 5 à 8 i/s, tout en abstrait, avec fondu et masque de simulation. Risque : formes incohérentes, c'est votre premier échec refait.
