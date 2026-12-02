# Recherche : un effet de mur qui choque (1er déc. 2026)

Méthode et honnêteté des sources. Les recherches web ont confirmé certains faits (marqués « vérifié »). Beaucoup de références d'œuvres viennent de ma connaissance et je n'ai pas pu ouvrir leurs pages : elles sont marquées « non ouvert ». Les chiffres de coût GPU sont des estimations de raisonnement, pas des mesures sur le M5. Aucun fichier n'a été téléchargé. Rien d'autre que ce rapport n'a été modifié.

## Découverte qui change le plan

L'Optical Flow TOP de TouchDesigner ne tourne QUE sous Windows et exige une carte Nvidia série 3000 ou plus récente (vérifié dans la doc : https://docs.derivative.ca/Optical_Flow_TOP). Il est donc inutilisable sur le MacBook Air M5. Il faut le remplacer par : (1) la différence de profondeur entre deux images (la vitesse de chaque point du corps, déjà proche de ce que fait `sv_petit`), (2) un petit flux optique maison en GLSL (Horn-Schunck simplifié, 2 à 4 itérations sur du 256×212), ou (3) simplement la position et la vitesse des taches suivies. Sur une silhouette de profondeur nette, la différence d'images suffit largement pour pousser un fluide.

## 1. Références (21)

Légende de faisabilité : A = faisable tel quel avec Kinect v2 + TD sur Mac ; B = faisable en version simplifiée ; C = hors de portée (matériel).

| # | Œuvre | Ce que voit le public | Pourquoi ça choque | Faisabilité |
|---|---|---|---|---|
| 1 | Chris Milk, The Treachery of Sanctuary (2012). Vérifié : triptyque de grands cadres blancs, ombre du visiteur transformée (https://www.vice.com/en/article/how-it-works-chris-milks-ithe-treachery-of-sanctuary) | Ton ombre se désintègre en oiseaux, puis des ailes te poussent | Se reconnaître transformé en direct, métamorphose lisible en 3 s | B : ombre vers particules, ailes remplacées par un élément maison (animaux de lumière) |
| 2 | Memo Akten, Body Paint (2009). Vérifié : peindre avec son corps (https://guide.wonderspaces.com/body-paint) | Le corps peint des nappes de couleur fluides | Le geste devient matière, contrôle immédiat | A : c'est exactement un fluide piloté par la vitesse du corps |
| 3 | Random International, Rain Room (2012). Vérifié (https://www.moma.org/calendar/exhibitions/1352) | La pluie s'arrête autour de toi | Illusion physique : le monde t'obéit, échelle | A : on a déjà « les lignes contournent le corps », il manque la matérialité (gouttes, éclats) |
| 4 | Daniel Rozin, Penguins Mirror, PomPom Mirror. Vérifié (https://www.fastcompany.com/3046856/have-you-ever-seen-your-reflections-in-500-penguins) | Un miroir fait de matière (fourrure, bois) qui t'imite | Se reconnaître dans un matériau improbable | B : miroir de points (on l'a presque : contour de lumière) |
| 5 | Klaus Obermaier, Apparition / D.A.V.E. (non ouvert) | Corps de danseur aux images projetées qui se déforment dessus | Le corps devient écran et paysage | B : projeter sur la silhouette elle-même (masque) |
| 6 | Daily tous les jours, 21 Balançoires (vérifié : https://dailytouslesjours.com/en/work/21-swings) et Chorégraphies pour humains et étoiles (vérifié, Planétarium de Montréal) | Chaque mouvement fait de la musique et de la lumière, jeu collectif | Cause et effet immédiats, plusieurs personnes ensemble | A pour le principe (le son synthétisé existe déjà) |
| 7 | Moment Factory, LAX et Mégaphone (vérifié : https://derivative.ca/community-post/moment-factorys-mastery-temporary-play-space) | Fluide généré par la voix sur une façade, murs de LCD qui réagissent au passage | Échelle, le public voit son impact collectif | B : leur stack est TouchDesigner + GLSL + instancing, comme le nôtre |
| 8 | Moment Factory pour Cirque du Soleil, Rose (lancement Kinect, vérifié par recherche : https://learn.microsoft.com/en-my/archive/blogs/kinectforwindows/kinect-powered-experiences-bring-people-together) | Les silhouettes des invités font partie du visuel | Silhouette comme interface | A |
| 9 | teamLab Borderless, fleurs qui naissent et se fanent sous les pas, murs d'eau qui s'écartent (non ouvert : https://www.teamlab.art) | Immensité, la nature réagit au corps | Échelle et continuité, perte du cadre | B (le cadre est un seul écran) |
| 10 | Universal Everything, Walking City, Fluid Forms (non ouvert : https://universaleverything.com) | Figures humanoïdes de matière fluide | Le corps comme sculpture mouvante | B |
| 11 | Zach Lieberman, Body Paint et expériences de silhouette (non ouvert : https://zach.li) | Dessin avec le corps, boucles, signes | Simplicité radicale, un geste = un effet | A |
| 12 | Kimchi and Chips, Lightform et Mimic (non ouvert : https://kimchiandchips.com) | Lumière qui épouse des volumes, projection suit un objet | Illusion de matérialité | C pour le mapping 3D, B pour la silhouette |
| 13 | Nonotak, Daydream, Shiro (non ouvert : https://www.nonotak.com) | Lignes de lumière et son en synchro | Précision, hypnose | A pour l'esprit des lignes (on l'a) |
| 14 | Créateurs TouchDesigner viraux, nuage de points du corps (point cloud Kinect, rendu instancié). Pistes vérifiées : tutoriels https://derivative.ca/community-post/tutorial/custom-depth-map-kinect-realsense-point-clouds-touchdesigner/65975 et https://derivative.ca/community-post/tutorial/advanced-kinect-rendering-instancing-pbr-depth-refinement-shadows-and-more | Ton corps en volume de points, qu'on peut tourner | Se voir en 3D | A : 512×424 = 217 000 points, instancing |
| 15 | Valtech, Body Tracking Milky Way (vérifié : https://www.futurestudio.valtech.com/innovations/body-tracking-milky-way) | Silhouette Kinect comme masque sur des formes 3D et des couleurs | Le corps contient un univers | A |
| 16 | Projet étudiant Composite (vérifié : https://github.com/EthanCarollo/composite) | Neuf effets temps réel sur Kinect, mapping avec MadMapper | Bibliothèque d'effets de corps réutilisable | A pour s'en inspirer, ne pas copier |
| 17 | « Reactive burning effect » (main qui brûle), reels Instagram TouchDesigner (non ouvert, lien à fournir par Philippe) | Des flammes sortent des mains et suivent les gestes | Pouvoir surnaturel, tout le monde le veut | A : émetteur de fluide ou de particules aux extrémités de la silhouette |
| 18 | Effet « rayons X » / squelette lumineux (reels Instagram, non ouvert) | On voit l'intérieur du corps | Voir l'invisible, léger frisson | B : pas de squelette Kinect v2 sous FreenectTD [UNCLEAR], faux effet par masque de profondeur et motif interne |
| 19 | Time displacement / slit-scan / écho temporel (reels TouchDesigner, non ouvert). Technique vérifiée : Time Machine TOP, https://docs.derivative.ca/Time_Machine_TOP | Le corps se décale dans le temps, bras en retard, fantômes | Perception du temps trahie, très étrange | A : excellente cible, voir direction B |
| 20 | Pinscreen, Kinect v2 vers particules dans TD (vérifié par recherche, Stublisher) | Écran à épingles pixellisé qui prend la forme du corps | Matérialité retrouvée | B |
| 21 | Skin : StreamDiffusion + nuage de points Kinect + splats (vérifié : https://derivative.ca/community-post/wip-live-streamdiffusion-%E2%80%9Cskin%E2%80%9D-kinect-depth-point%E2%80%91cloud-glsl-mat-splats/72899) | Ton corps recouvert d'une peau générée | Se reconnaître transformé en créature | C (StreamDiffusion), mais le principe « peau sur le corps » est faisable en shader |

Ce que ces œuvres ont en commun (le mécanisme à retenir) : un geste produit un effet en moins de 200 ms, l'effet est lisible sans texte, et c'est le CORPS ENTIER qui est transformé (pas un point, pas un repère). Notre version actuelle remplace le corps par un petit repère et fait agir des particules à côté de lui. C'est probablement la cause du « je ressens rien » : le public ne se reconnaît pas.

## 2. Techniques TouchDesigner sur Mac Apple Silicon

Coûts : estimations de raisonnement, à mesurer avec `mesure_setup.py`. La limite non commerciale de 1280 px s'applique aux TOPs : le fluide et l'ensemble doivent tenir sous 1280 de côté (1280×800 en 16:10).

| Technique | Principe | Coût GPU estimé sur M5 | Pièges |
|---|---|---|---|
| Fluide stable (Navier-Stokes 2D) | Boucle de Feedback TOP et GLSL TOP : advection, force du corps, pression par itérations de Jacobi (20 environ), divergence. Une page communautaire dit exister avec une section M1 Pro (non vérifiée, la page n'a pas pu être rouverte). | Grille de 256×160 à 512×320 : faible à moyen. 20 itérations de Jacobi sur 512×320 devraient rester sous 3 ms. | Un GLSL TOP n'a que 3 entrées (déjà rencontré) : ranger vitesse et densité dans les canaux d'une même texture RGBA 16 ou 32 bits. Feedback sans fin qui explose : limiter la vitesse, ajouter une dissipation de 0,98 à 0,995. |
| Flux optique | Optical Flow TOP : Windows et Nvidia seulement (vérifié). Remplacer par la différence de profondeur ou un GLSL maison. | Maison : très faible en 256×212 | Ne pas planifier d'effet qui dépend du TOP natif |
| Particules GPU (POPs, TouchDesigner 2025) | Nouvelle famille d'opérateurs qui tournent sur GPU, millions de points (vérifié : https://docs.derivative.ca/Learning_About_POPs et https://derivative.ca/community-post/2025-official-update/73153) | Un million de points : moyen | [UNCLEAR] Je n'ai pas pu vérifier la prise en charge complète des POPs sous macOS avec OpenGL 4.1 (pas de compute shader classique). À tester en 10 minutes avant de s'engager. Repli : instancing d'un Geometry COMP, ou grains dans un GLSL TOP comme aujourd'hui (70 000 grains, déjà prouvés) |
| Nuage de points Kinect | Image de profondeur vers position XYZ, instancing sur une grille de 512×424 (vérifié : tutoriels Derivative ci-dessus) | 217 000 instances de petits points : moyen | La Kinect v2 sous FreenectTD fournit la profondeur, pas forcément la carte XYZ. Calculer XYZ en GLSL à partir de la profondeur et des intrinsèques approximatives (focale 365 px environ, centre 256 / 212) |
| Feedback / traînées | Feedback TOP avec Level et Blur | Très faible | Les couleurs saturent : plafonner |
| Displacement | Displace TOP ou déplacement de sommets avec la profondeur | Faible | La profondeur bruitée donne des bords en escalier : flou 2 à 3 px avant |
| Slit-scan et écho temporel | Time Machine TOP (vérifié : https://docs.derivative.ca/Time_Machine_TOP) : un Texture 3D TOP contient une pile d'images, une image de contrôle choisit pour chaque pixel quel instant montrer. Alimenter avec la couleur ou la silhouette, contrôler avec la profondeur ou un dégradé. | 64 images en 512×424 mono 16 bits : environ 28 Mo, très léger. En 1280×800 couleur 8 bits : 64 images environ 260 Mo, acceptable sur 16 Go | La doc ne donne pas de limite de mémoire. Alimenter en basse résolution et agrandir. |
| Ray-marching léger | GLSL TOP, champ de distance de la silhouette | Moyen à élevé selon le nombre de pas | Garder 24 à 32 pas à 640×400 puis agrandir |
| Silhouette comme masque | Masque Kinect aligné au mur, flou, seuils | Très faible | Alignement caméra/écran : déjà fait par `sol_setup.py` pour le sol, à refaire pour le mur |

## 3. Le point de vue du recruteur

Ce qui est vérifié :
- Annonce « TouchDesigner developer » de Moment Factory (agrégateur : https://startup.jobs/touchdesigner-developer-moment_factory-3194276 et https://startup.jobs/creative-developer-touchdesigner-moment_factory-2077927) : environ 3 ans de TouchDesigner, Python dans TouchDesigner, logique de programmation, GLSL en atout, Notch en atout, effets visuels temps réel à partir d'une direction artistique, programme optimisé et stable. Le poste n'est pas un stage.
- Annonce « Unreal Developer » à Montréal : Unreal Engine, C++, nDisplay, Git, Perforce (https://builtinmontreal.com/job/unreal-developer/3608879).
- Annonce « UX & Interactive Experience Conceptor » : TouchDesigner, Unity, Unreal, Web (https://jobs.momentfactory.com/en/annonce/4095631-ux-interactive-experience-conceptor-h2v-4h8-montreal).
- Moment Factory fait tourner TouchDesigner à l'intérieur de son système maison X-Agora, avec des scanners IR et de l'OSC (vérifié, article Derivative ci-dessus). Float4 a une plateforme temps réel propriétaire (vérifié par recherche, LinkedIn et IAAPA). Je n'ai trouvé aucune annonce de stage chez Float4 : il faudra écrire directement.
- Daily tous les jours : studio d'installations ludiques, collectives et publiques, interaction avant technologie (vérifié, plusieurs sources).

Conséquence pour la bobine (déduction, pas un fait vérifié) :
- Un recruteur de studio cherche (1) la preuve que tu comprends l'interaction (cause et effet net), (2) la stabilité (60 i/s, pas de bug), (3) le goût (un seul effet maîtrisé vaut mieux que cinq effets moyens), (4) la capacité à travailler avec un capteur réel et un lieu réel.
- Les 3 premières secondes doivent montrer UNE personne réelle, un grand mur et une transformation immédiate de son corps. Pas de titre, pas de plan de logiciel, pas d'explication. Plan large avec la personne et l'écran, puis un gros plan sur le corps transformé.
- Une bobine de 20 à 30 s : 0 à 3 s le choc, 3 à 10 s l'escalade (mouvement ample, vitesse), 10 à 18 s la deuxième personne (interaction entre corps), 18 à 25 s un plan serré d'une main ou d'un visage, 25 à 30 s nom et stack en une ligne (Kinect v2, TouchDesigner, GLSL). Montrer au moins une fois le montage réel (salle sombre, caméra qui filme à la fois la personne et le mur).

## 4. Quatre directions qui choquent

Principe commun : le CORPS ENTIER devient le spectacle, la Kinect donne la silhouette et la vitesse, l'eau et la lave restent comme deux « matières » du corps. Le pont, `kinect_setup.py`, `vivant_meneur.py` et le son synthétisé sont réutilisés.

### Direction A : « Le corps d'encre » (fluide piloté par le corps entier)
- Premier instant : un mur calme d'eau sombre. Quand quelqu'un entre, sa silhouette se creuse dans l'eau et chaque geste laisse un tourbillon de couleur derrière lui.
- Escalade : bouger vite fait chauffer le fluide qui vire du bleu au magma (la vitesse du corps règle la température). Les bras ouverts créent de grandes nappes. À plusieurs, les fluides se mélangent et fusionnent aux points de contact. Les animaux de lumière naissent dans les remous et nagent dans le courant du corps.
- Plan de 5 secondes : 0 s silhouette seule dans une eau calme, 1 s elle lève les bras, 2 à 4 s deux grandes nappes jaillissent et virent au magma, 5 s une baleine de points traverse la trace.
- Technique : fluide Navier-Stokes en GLSL (256×160 ou 512×320), force = différence de silhouette × direction du mouvement, couleur injectée selon la vitesse, rendu final avec les points de lumière existants.
- Risque principal : le fluide donne « de la peinture » sans identité si on ne règle pas la palette et le contraste. Mitigation : palette strictement limitée (deux matières), ajouter le contour du corps en point de lumière pour qu'on se reconnaisse.

### Direction B : « L'écho » (le temps se décale sur le corps)
- Premier instant : on se voit en silhouette de lumière. Dès qu'on lève un bras, des copies fantômes du bras restent dans le passé et se dissolvent en lave, puis en eau.
- Escalade : la distance à la Kinect pilote le temps : les mains tendues vers l'écran montrent le passé, le torse montre le présent, ce qui est loin se fige. Si on marche, une traînée de dix corps successifs. À plusieurs, les échos se croisent et font des figures.
- Plan de 5 secondes : 0 s silhouette normale, 1 s un geste de bras, 2 à 4 s le bras se multiplie en traînée de fantômes, 5 s la personne tourne sur elle-même et dessine une spirale d'échos.
- Technique : Texture 3D TOP + Time Machine TOP (vérifié) avec la profondeur comme carte de temps, 48 à 64 images en 512×424, teinte eau (passé) vers lave (présent), animaux nageant dans les trous de la silhouette.
- Risque principal : en salle sombre sans lumière sur le corps, la Kinect voit la profondeur mais la caméra couleur ne voit rien. Il faudra construire les échos à partir de la silhouette de profondeur, pas de la couleur. Mitigation : ça marche et c'est ce que fait déjà le système.

### Direction C : « Rayons X » (le corps de points et les animaux à l'intérieur)
- Premier instant : un nuage de points du corps entier, grain après grain, en 3D, comme une sculpture de lumière. Les animaux nagent à l'intérieur du corps, comme dans un aquarium humain.
- Escalade : en bougeant, le corps se dissout en cendre de lave et se reforme. Tourner sur soi fait tourner la caméra virtuelle (la silhouette sert de commande). À plusieurs, les corps de points se touchent et s'entrelacent.
- Plan de 5 secondes : 0 s nuage de points d'une personne, 1 s les points se dissolvent à un geste brusque, 2 à 4 s un poisson traverse le torse, 5 s la lave jaillit de la poitrine.
- Technique : profondeur vers XYZ en GLSL, instancing de 100 000 à 217 000 petits points (vérifié : tutoriels Derivative), profondeur de champ simulée par la taille des points, masque pour que les animaux ne soient visibles qu'à l'intérieur de la silhouette.
- Risque principal : le bruit de la Kinect v2 (flottement des bords) et la portée de 0,5 à 4,5 m. Mitigation : lissage temporel de la profondeur, quelques pixels d'érosion, personnes à 2 ou 3 m.

### Direction D : « Les mains qui brûlent » (réaction de feu et d'eau par les extrémités)
- Premier instant : un mur noir, une silhouette de points. Aucune main visible. Dès que quelqu'un étend les bras, des flammes ou des jets d'eau sortent de ses mains.
- Escalade : main gauche eau, main droite lave. Quand les mains se rapprochent, elles font de la vapeur et un éclat, et les animaux de lumière naissent de la rencontre. À plusieurs, les jets se croisent.
- Plan de 5 secondes : 0 s silhouette, 1 s bras écartés, 2 s feu d'un côté et eau de l'autre, 3 à 5 s les mains se rejoignent, éclat de vapeur, une salamandre naît.
- Technique : point le plus éloigné de la silhouette sur chaque côté (déjà fait pour la fleur au mur dans `vivant_meneur.py`), émetteur de fluide ou de particules à ces points, mélange eau et lave par un fluide A en arrière-plan.
- Risque principal : sans squelette Kinect [UNCLEAR si FreenectTD le fournit], le point de main est approximatif (extrémité de la silhouette). Mitigation : on l'a déjà testé au mur le 18 nov. et ça marchait quand le bras était tendu.

Réalisme du calendrier : A est le socle de tout (le fluide sert aux quatre), donc 1 séance. B, C et D demandent chacune 1 séance en plus du fluide. Un bon plan : A d'abord, puis B ou D selon l'essai.

## Résumé (20 lignes)

1. Recherche faite : références principales vérifiées par recherche (Milk, Akten, Rain Room, Rozin, Daily, Moment Factory, tutoriels Derivative) ; les autres sont marquées non ouvertes.
2. Découverte critique : l'Optical Flow TOP ne tourne que sous Windows avec Nvidia 3000 ou plus. Il faut le remplacer par la différence de profondeur, que la Kinect donne déjà.
3. POPs de TouchDesigner 2025 : prise en charge sous macOS [UNCLEAR], à tester en 10 minutes avant de bâtir dessus.
4. Cause probable du « je ressens rien » : le corps n'est plus le spectacle, il n'y a qu'un petit repère et des particules à côté. Les œuvres qui choquent transforment le CORPS ENTIER, en moins de 200 ms, sans texte.
5. Recruteur : Moment Factory demande du TouchDesigner stable, du Python, du GLSL (atout), du Notch (atout). Float4 a une plateforme maison et aucune annonce de stage trouvée. Daily valorise le jeu collectif et l'interaction claire.
6. Bobine : 3 premières secondes avec une vraie personne, un grand mur, une transformation immédiate, aucun texte.
7. Direction la plus forte : A « Le corps d'encre » (fluide piloté par le corps entier, passage eau vers magma selon la vitesse). Elle réutilise tout ce qui existe et correspond à ce que Philippe aime (arte interactivo, fluide).
8. Deuxième direction la plus forte : B « L'écho » (Time Machine TOP, le temps se décale sur le corps). C'est la plus étrange visuellement, très lisible en 5 secondes, très peu coûteuse en GPU, et elle ressemble à des effets viraux.
9. Pourquoi ces deux : elles ne dépendent ni d'un squelette ni de la caméra couleur, elles marchent avec la silhouette de profondeur déjà fiable, et elles se combinent (un fluide dans les échos).
10. C (rayons X et nuage de points) est la plus spectaculaire en image mais la plus risquée : bruit Kinect et coût GPU des 217 000 points.
11. D (mains qui brûlent) est la plus virale mais dépend du point de la main, approximatif sans squelette.
12. Ordre conseillé : fluide d'abord (1 séance), puis B ou D, puis la bobine.
13. À tester avant de s'engager : POPs sous macOS, cadence du fluide à 512×320, Texture 3D de 64 images.
14. À garder : eau et lave comme deux matières du corps, animaux de lumière dans le fluide, son synthétisé.
15. À retirer ou réduire : repère de lumière isolé, grains qui n'interagissent pas avec la silhouette entière.
