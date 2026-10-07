# Plan de projet jusqu'à la remise

Établi le 7 octobre 2026. Ce document regarde vers l'avant : ce qu'il reste à faire, dans quel ordre et avec quel critère de réussite. Ce qui est déjà fait est détaillé dans [ROADMAP.md](ROADMAP.md).

## 1. Où en est le projet

**Le logiciel est en avance.** L'expérience interactive est complète et validée au mur :

- génération avec StreamDiffusionTD sur deux machines (laptop en 512×512 à 8,2 FPS, PC de l'école en 1024×832 à 2,6 FPS) ;
- énergie du mouvement qui fait passer des feuilles aux bourgeons puis aux fleurs ;
- révélation et mort lentes de la végétation ;
- mode invitation, pollen instantané, fleurs à pleine luminosité et démarrage automatique ;
- neuf scripts relançables et des scripts de séance qui synchronisent les deux postes par GitHub.

**Ce qui est écrit mais pas encore validé :**

- le clap (`son_setup.py`) ;
- la décision sur le ControlNet, aujourd'hui désactivé ;
- la stabilité sur la durée avec la configuration de l'école.

**Ce qui est en retard :**

- l'installation physique au sol ;
- la robustesse pour le jour J ;
- la documentation visible de l'extérieur (page Notion du 30 septembre, heures incomplètes).

## 2. Ce que « terminé » veut dire

L'installation est terminée quand les cinq conditions suivantes sont remplies.

1. **Au sol**, la végétation pousse sous les pieds du visiteur, sans décalage visible et sans boucle entre la caméra et la projection.
2. **Les interactions retenues** fonctionnent en conditions réelles, avec une ou plusieurs personnes.
3. **Le projet se lance en un clic** et tient trois heures sans intervention. Si la génération s'arrête, il reprend tout seul.
4. **Une procédure écrite** permet à une autre personne de monter, lancer et démonter l'installation.
5. **La documentation** (README, page Notion, heures, vidéo) montre l'état final.

## 3. Le temps disponible

- Trois blocs de cours de spécialisation par semaine sur le PC de l'école : le lundi de 15 h 20 à 18 h, le mardi de 14 h 25 à 17 h 05 et le mercredi de 12 h 35 à 15 h 15. Cela fait environ 27 séances d'ici le 15 décembre, soit environ 70 heures.
- Pas de cours le 12 octobre (Action de grâce), du 13 au 16 octobre (encadrement, rattrapage et évaluation) et le 26 octobre. Le 8 et le 30 octobre suivent l'horaire du lundi.
- Dernière séance prévue le mardi 15 décembre. Journées d'évaluation du 21 au 23 décembre.
- Entre les séances, les scripts se préparent à distance sur le laptop, puis se testent à l'école.
- **À confirmer :** la date exacte de la remise et de la présentation, et les exigences du plan de cours.

## 4. Lots de travail

### A. Valider l'existant (semaine du 7 octobre)

- [ ] Tester le clap et décider de le garder ou de le retirer.
- [ ] Décider pour le ControlNet. Recommandation : le laisser désactivé, car le rendu est validé sans lui et la carte de l'école utilise déjà 9,8 Go sur 12.
- [ ] Analyser le journal de mémoire vidéo du 6 octobre (`vram_ecole.csv`).
- [ ] Sauvegarder le `.toe` et l'envoyer avec `Fin de seance.bat`.

**Terminé quand** chaque fonction écrite est soit validée, soit retirée.

### B. Installation au sol (13 au 30 octobre), lot critique

- [ ] Trouver le local, le projecteur, une fixation en hauteur (plafond, potence ou trépied haut) et les rallonges. La webcam USB au plafond demandera sans doute une rallonge USB active de plus de 5 m.
- [ ] Préparer avant le test : un outil d'alignement entre la caméra et la projection, une mire de calibration et le lancement en un clic.
- [ ] Test au sol n° 1 : cadrage, alignement, boucle caméra/projection, lumière ambiante, distance du micro, comparaison des résolutions 512, 768 et 1024.
- [ ] Corrections : alignement, filtre infrarouge si une boucle apparaît, résolution retenue (le moteur se recompile à chaque changement).

**Terminé quand** la végétation apparaît sous les pieds, sans boucle, avec une fluidité jugée acceptable.

### C. Interactions restantes (2 au 11 novembre)

- [ ] Séance à deux ou trois personnes : énergie, pollen et invitation à plusieurs.
- [ ] « La rencontre » : quand deux silhouettes se rejoignent, une fleur rare éclot. Conception, puis test.
- [ ] Le clap en conditions réelles, si on le garde.

**Terminé quand** chaque interaction retenue est comprise par un visiteur sans explication, ou retirée.

### D. Son (9 au 18 novembre)

- [ ] Une ambiance sonore qui suit l'énergie, et des SFX pour l'éclosion et le pollen, avec des attaques douces.
- [ ] Une détection robuste du clap : reconnaître la forme d'un clap plutôt que son volume, suivre le bruit de fond en continu, rendre le micro sourd pendant nos propres SFX, ajouter un temps de repos.
- [ ] Le choix et le placement des haut-parleurs, orientés loin de la caméra.

**Terminé quand** le son ne déclenche jamais l'installation tout seul.

### E. Robustesse et jour J (23 novembre au 2 décembre)

- [ ] Le lancement en un clic : TouchDesigner, le stream et la fenêtre sur le projecteur.
- [ ] Un chien de garde : si StreamDiffusionTD ne produit plus d'image, il relance le stream, et le pollen et la traînée restent visibles en attendant.
- [ ] Un test de trois heures sur le PC de l'école, avec un journal de la mémoire vidéo.
- [ ] Une procédure du jour J écrite, une liste du matériel et un plan B (pipeline de secours ou vidéo enregistrée).
- [ ] Une répétition complète et chronométrée : montage, lancement, démontage.

**Terminé quand** quelqu'un d'autre peut lancer l'installation en suivant la procédure.

### F. Présentation (30 novembre au 9 décembre)

- [ ] Un tableau de bord sur l'écran de contrôle : FPS, mémoire vidéo, énergie, son et présence.
- [ ] Un changement de palette au clavier pour la démonstration.
- [ ] Un indice au sol ou un panneau qui invite à bouger, et à applaudir si le clap est gardé.
- [ ] Le support de présentation, si le cours en demande un.

### G. Documentation et évaluation (en continu, puis 7 au 15 décembre)

- [ ] Obtenir le plan de cours et la grille d'évaluation, puis ajuster ce plan.
- [ ] Lancer `Debut de seance.bat` et `Fin de seance.bat` à chaque séance, pour que les heures se comptent seules.
- [ ] Remettre à jour la page Notion : énergie, invitation, pollen, installation au sol.
- [ ] Ajouter des images animées : la progression des feuilles aux fleurs, le pollen et l'invitation.
- [ ] Filmer chaque test au sol (vue du dessus et vue de côté) pour monter la vidéo finale au fil des semaines.
- [ ] Rédiger le rapport ou le bilan final, si le cours en demande un.
- [ ] Avant de rendre le dépôt public : retirer l'identifiant étudiant du contexte local et revérifier les crédits.

## 5. Calendrier semaine par semaine

| Semaine | Séances à l'école | Objectif | Résultat attendu |
|---|---|---|---|
| 7 au 9 oct. | mer. 7, jeu. 8 | A : valider l'existant | Clap décidé, `.toe` envoyé, plan de cours demandé |
| 12 au 16 oct. | aucune | B : préparer le test au sol à distance, réserver le local et le matériel | Outil d'alignement et lancement en un clic prêts |
| 19 au 21 oct. | lun., mar., mer. | B : test au sol n° 1 | Vidéo du test et liste de corrections |
| 27 au 30 oct. | mar., mer., ven. | B : corrections, résolution retenue, filtre infrarouge si besoin | Installation au sol validée |
| 2 au 4 nov. | lun., mar., mer. | C : séance à plusieurs, conception de la rencontre | Comportement à plusieurs observé |
| 9 au 11 nov. | lun., mar., mer. | C et D : rencontre testée, son conçu | Rencontre gardée ou retirée |
| 16 au 18 nov. | lun., mar., mer. | D : son et clap robuste | Aucun déclenchement par le son de l'installation |
| 23 au 25 nov. | lun., mar., mer. | E : lancement en un clic, chien de garde, test de trois heures | Trois heures sans intervention |
| 30 nov. au 2 déc. | lun., mar., mer. | E et F : procédure, plan B, tableau de bord, palette | Première répétition complète |
| 7 au 9 déc. | lun., mar., mer. | F et G : vidéo finale, documentation, deuxième répétition | Documentation finale |
| 14 et 15 déc. | lun., mar. | Marge et présentation (à confirmer) | Installation présentée |
| 21 au 23 déc. | évaluations | Remise finale (à confirmer) | |

La marge de la dernière semaine sert à absorber un retard. Si le test au sol révèle un gros problème, c'est le lot F qui se réduit en premier, jamais le lot E.

## 6. Risques et parades

| Risque | Comment on le voit | Parade |
|---|---|---|
| Boucle entre la caméra et la projection au sol | De la végétation apparaît sans personne | Filtre passe-infrarouge 850 nm avec éclairage infrarouge, ou masque de zone |
| Pas de fixation possible au plafond | Constaté en visitant le local | Potence ou trépied haut, caméra et projecteur sur le même support |
| Alignement imprécis | Les plantes poussent à côté des pieds | Outil d'alignement par quatre coins |
| Fluidité trop basse en 1024×832 | Les plantes arrivent en retard | Résolution 768 ou 512, le pollen masque la latence |
| StreamDiffusionTD plante en direct | Le sol reste vide | Chien de garde qui relance, pollen et traînée toujours visibles |
| Le PC de l'école n'est pas disponible le jour J | Annoncé par le cégep avant la présentation | Guide d'installation et dépôt à jour, laptop en 512×512 en secours |
| Salle bruyante ou boucle sonore | Les fleurs éclosent toutes seules | Détection robuste, micro sourd pendant nos SFX, interrupteur pour couper le clap |
| Mémoire vidéo saturée sur la durée | Arrêt au bout de quelques heures | Test de trois heures, journal de mémoire, résolution réduite |
| Exigences du cours inconnues | Aucun plan de cours en main | Obtenir le plan de cours cette semaine |

## 7. Qui fait quoi

- **Philippe**, seul ou à l'école : le matériel, le local, l'aide pour les tests à plusieurs, tous les tests physiques, les décisions artistiques, le plan de cours et les heures.
- **Claude**, à distance : les scripts (alignement, chien de garde, lancement, son, rencontre, tableau de bord), l'analyse des vidéos, des captures et du `.toe`, et la documentation.

## 8. Décisions en attente

| Décision | Quand | Recommandation |
|---|---|---|
| Garder le clap | Après le test de la semaine du 7 octobre | Garder seulement si l'effet surprend vraiment |
| ControlNet | Maintenant | Laisser désactivé |
| Résolution au sol | Après le test au sol n° 1 | Choisir sur une comparaison filmée |
| Garder la rencontre | Après la séance à plusieurs | Garder seulement si elle se comprend sans explication |

## 9. Règles de travail

- Chaque séance commence par `Debut de seance.bat` et finit par `Fin de seance.bat`.
- Tout réglage passe par un script relançable, pour se reproduire à l'identique sur les deux postes.
- Dans le Textport, chaque ligne collée commence directement par `exec`, sans espace devant.
- Le `.toe` de l'école se lit à distance avec `toeexpand`, sur une copie, mais ne se modifie jamais à distance.
