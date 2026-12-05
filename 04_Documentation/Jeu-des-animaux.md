# Le jeu des animaux

Note du 16 novembre 2026. Elle décrit le jeu construit dans `03_Developpement/touchdesigner/vivant_meneur.py`.

## L'idée

Les animaux sont rares et ils fuient. On les attrape en les touchant. Chaque prise fait avancer le jeu d'un cran, jusqu'à un animal de légende qui ne reste qu'une minute.

Il n'y a rien à expliquer au public. Une personne entre, voit quelques poissons s'écarter d'elle, essaie d'en toucher un, et comprend le reste toute seule.

## Les trois étages

| Étage | Dans l'eau | Dans la lave | Quand il est là |
|---|---|---|---|
| Les communs | 6 poissons | 6 papillons de braise | Toujours. Un commun attrapé est remplacé par un autre, qui entre par un bord. |
| Le rare | Raie, tortue, méduse ou requin | Salamandre, serpent de feu ou scarabée | Après 4 communs attrapés, ou de lui-même toutes les 45 à 80 secondes. Il reste 40 secondes, puis sort du sol. |
| La légende | Baleine ou pieuvre | Phénix ou dragon | Quand trois fleurs de prise sont réunies sur le sol. Elle repart au bout d'une minute si personne ne l'attrape. |

Au repos, le sol ne porte donc que six petits animaux. Les grands sont des événements : un seul à la fois, jamais deux fois la même espèce de suite. Les espèces sont tirées comme d'un sac, toutes passent avant qu'une seule ne revienne. La planche `captures/especes-des-deux-mondes-16-nov.jpg` les montre toutes.

Un grand animal que personne n'attrape gagne le bord le plus proche et sort tout à fait de l'image. Le suivant sera d'une autre espèce.

## Les compagnons : un animal attrapé sert à quelque chose

Demandé par Philippe le 16 novembre : un animal capturé ne doit pas disparaître inutilement.

- **Un petit animal attrapé devient le compagnon** de celui qui l'a touché. Il tourne autour de son repère de lumière, d'une lumière plus vive et plus chaude que celle des animaux sauvages. Un autre, sauvage, entre pour le remplacer.
- **Chaque personne peut avoir quatre compagnons.** Le quatrième fait venir l'animal rare. Le progrès de chacun se lit donc sur lui : on voit qui en a un, deux ou quatre.
- **Quand le rare entre, les compagnons filent l'encercler.** Chacun lui ôte un sixième de sa vitesse : à quatre, il ne va plus qu'au tiers. Ce sont eux qui permettent de l'attraper.
- **Leur travail fait, ils se dispersent en poussière** : quand le rare est attrapé, ou quand il repart.
- **Une personne qui quitte le sol rend ses compagnons à l'état sauvage.**

La règle « quatre communs attrapés font venir le rare » devient donc « quatre compagnons autour d'une même personne ». La capture `captures/compagnons-16-nov.jpg` montre les compagnons, l'encerclement d'un serpent de feu, puis la floraison.

## Les fleurs de prise : ce qu'elles apportent

Demandé par Philippe le 16 novembre : la fleur laissée par un animal attrapé restait là sans rien apporter.

- **Elle attire les petits animaux.** Les communs tranquilles viennent tourner autour de la fleur de prise la plus proche. On sait donc où les trouver, et on peut les y attendre.
- **Trois fleurs réunies font venir la légende.** Chaque rare attrapé laisse une fleur, qui dure six minutes. Quand il y en a trois en même temps sur le sol, chacune lance une onde et la légende entre. Le sol montre ainsi où en est la partie : une fleur, deux fleurs, puis l'événement.
- **Elles se fondent dans la floraison** quand la légende est attrapée, et se referment si elle repart.

L'ancienne règle, « attraper le rare fait entrer la légende », est remplacée. La légende devient plus rare, et elle se mérite à plusieurs prises. La capture `captures/fleurs-de-prise-utiles-16-nov.jpg` montre les papillons rassemblés autour d'une fleur.

## Ce qui rend la poursuite possible

- **Les animaux vont plus vite qu'un marcheur**, mais ils s'essoufflent. Après quelques secondes de fuite, ils ralentissent et se laissent rattraper. Ils reprennent leur souffle dès qu'on les laisse.
- **Le souffle règle la difficulté.** Un poisson tient environ cinq secondes de fuite à fond, la raie dix, la baleine plus de vingt.
- **Les animaux restent sur le sol.** On peut les acculer contre un bord, seul ou à plusieurs. Près d'un bord, ils virent pour le longer et tenter de ressortir du coin.
- **Un animal qui entre ne peut pas être attrapé pendant quatre secondes**, et il entre par le bord le plus loin des gens. On le voit arriver.

## Ce que le public reçoit

- **À chaque prise**, l'animal éclate en poussière de lumière et une onde s'élargit sur le sol.
- **À la prise du rare**, une grande onde part du centre : la légende arrive.
- **À la prise de la légende**, sept fleurs éclosent sur tout le sol pendant une dizaine de secondes. Ensuite le sol se repose trois quarts de minute, pendant lesquels les prises ne comptent pas.

## Les trois échelles de temps

Choisies par Philippe le 16 novembre sur une planche de références (gardée hors du dépôt public, car ses images appartiennent à leurs auteurs).

| Échelle | Ce qui existait | Ce qui s'ajoute |
|---|---|---|
| La seconde | Pourchasser et attraper | **Le filet.** Chaque personne est reliée à sa voisine la plus proche par un fil de lumière, si elles sont à bonne distance. Le fil attrape les animaux qu'il touche. Seul, on joue déjà ; à deux, on a un pouvoir de plus. |
| La visite | Le rare, la légende, la floraison | **Le jardin des prises.** Chaque grand animal attrapé laisse une fleur de sa couleur à l'endroit de la prise. Elle pâlit pendant quatre minutes. Le sol garde huit traces au plus. |
| La journée | Rien | **Le bestiaire.** En bas du sol, les grands animaux du monde en cours sont rangés en silhouettes à peine visibles. Une espèce attrapée dans la journée s'allume. Le lendemain, tout est à refaire. |

La capture `captures/filet-jardin-bestiaire-16-nov.jpg` montre les trois ensemble, avec des visiteurs fictifs.

## Ce qui est mesuré, et ce qui ne l'est pas

Un chasseur fictif, qui marche vite et vise toujours le plus gros animal, boucle un cycle complet en 70 à 100 secondes. Il attrape son premier poisson en 4 à 20 secondes. Le script `pont/essai_du_jeu.py` refait cette mesure.

Ce chasseur est plus efficace qu'une vraie personne : il ne se trompe jamais de direction et ne s'arrête pas. Avec de vraies personnes, le cycle sera plus long. **Aucune partie n'a encore été jouée par un humain.** Tous les réglages sont en tête de `vivant_meneur.py`.

## Le son

Choisi par Philippe le 16 novembre sur la planche `recherches/son/planche-son.html`. Tous les sons sont fabriqués par synthèse (`03_Developpement/son/fabriquer_les_sons.py`) : aucune licence à gérer.

- **Une gamme imposée.** Ré, mi, fa dièse, la, si. Toutes les notes déclenchées en font partie, donc rien ne sonne faux à plusieurs.
- **Un instrument par monde.** Des cloches de verre dans l'eau, des lames de bois dans la lave.
- **Deux fonds, un curseur.** Le fond de l'eau et celui de la lave jouent en boucle, mélangés par la chaleur du sol.

| Événement | Son |
|---|---|
| Une personne entre | La note la plus grave de la gamme |
| Elle s'arrête, la fleur éclot | Quatre notes qui montent |
| Une prise | Un éclat, et une note d'autant plus haute que l'animal est rare |
| Le rare entre | Un appel grave qui glisse sur trois notes |
| La légende entre | Un appel long et très grave |
| La légende est attrapée | Toute la gamme en cascade sur trois octaves |

Le montage est dans `03_Developpement/touchdesigner/son_setup.py`. Chaque son a son lecteur, et le meneur le rejoue par `jouer(nom)`. Le son sort par la sortie audio par défaut du Mac.

## Les pistes pour la suite

- **Un appel par espèce.** Aujourd'hui, tous les rares d'un monde ont le même appel.
- **Le son qui suit la position**, à gauche ou à droite selon l'endroit de la prise.
- **Le jeu à plusieurs** : la légende pourrait n'être attrapée que si deux personnes la touchent presque en même temps.
- **Le lien avec la chaleur** : aujourd'hui l'affluence fait virer l'eau à la lave. Les prises pourraient y contribuer aussi.
