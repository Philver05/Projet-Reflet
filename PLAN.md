# Plan de projet jusqu'à la remise

Établi le 7 octobre 2026, recalé le 21 octobre sur la date de remise réelle : **le samedi 28 novembre 2026**. Ce document regarde vers l'avant : ce qu'il reste à faire, dans quel ordre et avec quel critère de réussite. Ce qui est déjà fait est détaillé dans [ROADMAP.md](ROADMAP.md).

## 1. Où en est le projet

**Le logiciel est en avance.** L'expérience interactive est complète et validée au mur :

- génération avec StreamDiffusionTD sur deux machines (laptop en 512×512 à 8,2 FPS, PC de l'école en 1024×832 à 2,6 FPS) ;
- énergie du mouvement qui fait passer des feuilles aux bourgeons puis aux fleurs ;
- révélation et mort lentes de la végétation ;
- mode invitation, pollen instantané, fleurs à pleine luminosité et démarrage automatique ;
- neuf scripts relançables et des scripts de séance qui synchronisent les deux postes par GitHub.

**Ce qui est écrit mais pas encore validé :**

- le clap (`son_setup.py`) : il n'apparaît pas dans le `.toe` envoyé le 7 octobre, donc il n'a pas encore été testé ;
- la décision sur le ControlNet, aujourd'hui désactivé ;
- la stabilité sur la durée avec la configuration de l'école.

**Ce qui est en retard :**

- l'installation physique au sol, qui devait être testée la semaine du 19 octobre ;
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

- Trois blocs de cours de spécialisation par semaine sur le PC de l'école : le lundi de 15 h 20 à 18 h, le mardi de 14 h 25 à 17 h 05 et le mercredi de 12 h 35 à 15 h 15.
- **15 séances après le 21 octobre**, soit environ 40 heures : mardi 27, mercredi 28 et vendredi 30 octobre (horaire du lundi), puis trois séances par semaine du 2 au 25 novembre.
- Pas de séance le 26 octobre (cours suspendus).
- La dernière séance avant la remise est le mercredi 25 novembre. La remise est le samedi 28 novembre.
- Entre les séances, les scripts se préparent à distance sur le laptop, puis se testent à l'école.
- **À confirmer :** si le 28 novembre est la date d'envoi des fichiers ou celle de la présentation, et les exigences du plan de cours.

## 4. Ce qui est retiré pour tenir le 28 novembre

Avec 15 séances, le plan garde le sol, la robustesse et la documentation. Ces options sortent du périmètre :

- « la rencontre » (deux silhouettes qui font éclore une fleur rare) ;
- les SFX et la détection robuste du clap ;
- le tableau de bord sur l'écran de contrôle et le changement de palette au clavier ;
- une version web en p5.js, sans IA : webcam, traînée, végétation dessinée par code, spores et clap au micro (2 à 3 séances, utile au portfolio).

Le clap reste seulement s'il fonctionne simplement en séance, avec un interrupteur pour le couper. Si l'installation au sol est validée avant le 4 novembre, une option peut revenir.

## 5. Lots de travail

### A. Valider l'existant (21 octobre)

- [x] Lancer `son_setup.py`, tester le clap, puis le garder ou le retirer. Gardé, validé le 21 octobre.
- [ ] Décider pour le ControlNet. Recommandation : le laisser désactivé, car le rendu est validé sans lui et la carte de l'école utilise déjà 9,8 Go sur 12.
- [ ] Demander à l'enseignant un local, un projecteur et une fixation en hauteur pour la semaine du 27 octobre, ainsi que le plan de cours.
- [ ] Sauvegarder le `.toe` et l'envoyer avec `Fin de seance.bat`.

**Terminé quand** le clap est validé ou retiré, et que le test au sol a un local.

### B. Installation au sol (22 octobre au 4 novembre), lot critique

- [x] Préparé à distance : un outil d'alignement entre la caméra et la projection, qui se calibre seul à partir de mires projetées (`alignement_setup.py`).
- [ ] Préparé à distance : le lancement en un clic.
- [x] Tester l'alignement au mur. Fait dès le 21 octobre.
- [ ] Mercredi 28 ou vendredi 30 octobre : test au sol n° 1 (cadrage, alignement, boucle caméra/projection, lumière ambiante, comparaison des résolutions 512 et 1024).
- [ ] Semaine du 2 novembre : corrections (filtre infrarouge si une boucle apparaît, résolution retenue) et une séance à deux ou trois personnes.

Prévoir une rallonge USB active de plus de 5 m si la webcam est fixée en hauteur.

La boucle caméra/projection est confirmée depuis le 21 octobre. Au sol, tester d'abord `boucle_setup.py`, puis prévoir une caméra infrarouge avec un filtre passe-infrarouge 850 nm si le masque ne suffit pas.

**Terminé quand** la végétation apparaît sous les pieds, sans boucle, avec une fluidité jugée acceptable.

### C. Robustesse et jour J (9 au 11 novembre)

- [ ] Un chien de garde : si StreamDiffusionTD ne produit plus d'image, il relance le stream, et le pollen et la traînée restent visibles en attendant.
- [ ] Un test de trois heures sur le PC de l'école, avec un journal de la mémoire vidéo.
- [ ] Une procédure du jour J écrite, une liste du matériel et un plan B (pipeline de secours ou vidéo enregistrée).

**Terminé quand** quelqu'un d'autre peut lancer l'installation en suivant la procédure.

### D. Répétitions et vidéo (16 au 18 novembre)

- [ ] Une répétition complète et chronométrée : montage, lancement, démontage.
- [ ] Le tournage de l'installation au sol, en vue du dessus et en vue de côté.
- [ ] Un indice au sol ou un panneau qui invite à bouger.

### E. Documentation finale (en continu, puis 23 au 25 novembre)

- [ ] Lancer `Debut de seance.bat` et `Fin de seance.bat` à chaque séance, pour que les heures se comptent seules.
- [ ] Remettre à jour la page Notion : énergie, invitation, pollen, installation au sol.
- [ ] Ajouter des images animées : la progression des feuilles aux fleurs, le pollen et l'invitation.
- [ ] Monter la vidéo finale.
- [ ] Rédiger le rapport ou le bilan final, si le cours en demande un.
- [ ] Une répétition finale le mercredi 25 novembre.
- [ ] Avant de rendre le dépôt public : retirer l'identifiant étudiant du contexte local et revérifier les crédits.

## 6. Calendrier semaine par semaine

| Semaine | Séances à l'école | Objectif | Résultat attendu |
|---|---|---|---|
| 21 oct. | mer. 21 | A : valider l'existant | Clap décidé, local et projecteur demandés |
| 22 au 26 oct. | aucune | B : préparer à distance l'alignement et le lancement en un clic | Outils prêts pour le 27 |
| 27 au 30 oct. | mar. 27, mer. 28, ven. 30 | B : alignement testé au mur, puis test au sol n° 1 | Vidéo du test et liste de corrections |
| 2 au 4 nov. | lun., mar., mer. | B : corrections au sol, séance à plusieurs | Installation au sol validée |
| 9 au 11 nov. | lun., mar., mer. | C : chien de garde, test de trois heures, procédure, plan B | Trois heures sans intervention |
| 16 au 18 nov. | lun., mar., mer. | D : répétition complète, tournage | Première répétition chronométrée |
| 23 au 25 nov. | lun., mar., mer. | E : documentation finale, répétition finale | Dossier prêt |
| 28 nov. | | Remise | |

Si un lot glisse, c'est la vidéo et les images animées qui se réduisent en premier, jamais le sol ni la robustesse.

## 7. Risques et parades

| Risque | Comment on le voit | Parade |
|---|---|---|
| Boucle entre la caméra et la projection au sol | De la végétation apparaît sans personne | Filtre passe-infrarouge 850 nm avec éclairage infrarouge, ou masque de zone |
| Pas de local ou de fixation disponible le 27 octobre | Réponse de l'enseignant le 21 octobre | Potence ou trépied haut, test au mur incliné en dernier recours |
| Alignement imprécis | Les plantes poussent à côté des pieds | Outil d'alignement par mires projetées |
| Fluidité trop basse en 1024×832 | Les plantes arrivent en retard | Résolution 512, le pollen masque la latence |
| StreamDiffusionTD plante en direct | Le sol reste vide | Chien de garde qui relance, pollen et traînée toujours visibles |
| Le PC de l'école n'est pas disponible le jour J | Annoncé par le cégep avant la présentation | Guide d'installation et dépôt à jour, laptop en 512×512 en secours |
| Mémoire vidéo saturée sur la durée | Arrêt au bout de quelques heures | Test de trois heures, journal de mémoire, résolution réduite |
| Exigences du cours inconnues | Aucun plan de cours en main | Le demander le 21 octobre |

## 8. Qui fait quoi

- **Philippe**, seul ou à l'école : le matériel, le local, l'aide pour les tests à plusieurs, tous les tests physiques, les décisions artistiques, le plan de cours et les heures.
- **Claude**, à distance : les scripts (alignement, lancement, chien de garde), l'analyse des vidéos, des captures et du `.toe`, et la documentation.

## 9. Décisions en attente

| Décision | Quand | Recommandation |
|---|---|---|
| Garder le clap | 21 octobre | Garder seulement s'il marche sans réglage, avec un interrupteur |
| ControlNet | Maintenant | Laisser désactivé |
| Résolution au sol | Après le test au sol n° 1 | Choisir sur une comparaison filmée |

## 10. Règles de travail

- Chaque séance commence par `Debut de seance.bat` et finit par `Fin de seance.bat`.
- Tout réglage passe par un script relançable, pour se reproduire à l'identique sur les deux postes.
- Dans le Textport, chaque ligne collée commence directement par `exec`, sans espace devant.
- Le `.toe` de l'école se lit à distance avec `toeexpand`, sur une copie, mais ne se modifie jamais à distance.
