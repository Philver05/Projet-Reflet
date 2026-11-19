# Le meneur du vivant : à chaque image, il suit les personnes, mesure l'affluence, fait éclore les fleurs,
# fait vivre les animaux et mène le jeu. Il range tout dans DONNEES, que vivant.glsl lit pour dessiner.
#
# Le jeu : les animaux sont rares et fuient. On les attrape en les touchant.
#   - Les communs (un petit banc) sont toujours là. Ils fuient vite, mais on les surprend.
#   - Un commun attrapé ne disparaît pas : il devient le compagnon de celui qui l'a touché et tourne autour de lui.
#   - Quand une personne a PRISES_POUR_LE_RARE compagnons, un animal rare entre. Ses compagnons filent alors
#     l'encercler et le ralentissent : ce sont eux qui permettent de l'attraper.
#   - Un rare attrapé laisse une fleur. Cette fleur attire les communs, et FLEURS_POUR_LA_LEGENDE fleurs réunies
#     sur le sol font entrer la légende, qui ne reste que DUREE_DE_LA_LEGENDE.
#   - Attraper la légende déclenche la floraison du sol entier, puis tout recommence.
# Trois ajouts donnent au jeu ses trois échelles de temps (04_Documentation/recherches/gamification/) :
#   - le filet (la seconde) : deux personnes proches sont reliées par un fil de lumière qui attrape les animaux ;
#   - le jardin des prises (la visite) : chaque grand animal attrapé laisse une fleur de sa couleur, qui pâlit ;
#   - le bestiaire (la journée) : au bord du sol, les grands animaux en silhouettes, allumés une fois attrapés ce jour-là.
# Portage de la logique de 04_Documentation/simulations/lignes.html. Chargé par vivant_setup.py dans un Execute DAT.
#
# Le sol est mesuré en unités de 0 à 320 en largeur et de 0 à 180 en hauteur, comme la maquette.

import datetime
import json
import math
import os
import random

import cv2
import numpy as np

LARGEUR_SOL, HAUTEUR_SOL = 320.0, 180.0

# Suivi des personnes
SURFACE_MIN = 25              # en pixels de sv_petit : en dessous, une tache n'est pas une personne
SAUT_MAX = 45.0               # distance au-delà de laquelle une tache est une nouvelle personne
IMAGES_AVANT_OUBLI = 20
# Une personne arrêtée bouge encore : elle se balance, tourne la tête. Elle est à l'arrêt tant qu'elle reste
# dans un cercle de ce rayon autour de l'endroit où elle s'est posée
RAYON_D_ARRET = 12.0
IMAGES_POUR_ETRE_IMMOBILE = 20

# Affluence
FOULE_POUR_LA_LAVE = 5
INERTIE_DE_LA_CHALEUR = 0.004

# Fleurs
PLACES_FLEURS = 24
# La fleur entoure le repère de lumière de la personne, que plus rien ne cache
RAYON_FLEUR_MIN, RAYON_FLEUR_MAX = 34.0, 48.0
ATTENTE_AVANT_FLEUR = 45
RAYON_FLEUR_AU_MUR = (17.0, 24.0)
# Au mur, pas de fleur : celui qui reste immobile se couvre de corail (dessiné par sc_scene) et les petits
# poissons viennent à lui. Deux gestes opposés : poursuivre pour attraper, ou attendre pour apprivoiser
# Hauteur, en unités d'écran, d'une personne debout à la bonne distance (environ 4 m de la Kinect)
TAILLE_DE_REFERENCE = 105.0
IMAGES_POUR_ETRE_CALME = 90       # une seconde et demie sans bouger
IMAGES_DE_SURSAUT = 30            # après un geste brusque, on ne peut rien attraper pendant ce temps
ATTRAIT_DU_CORAIL = 150.0         # distance jusqu'où un poisson est attiré par quelqu'un d'immobile
DISTANCE_AU_CORAIL = 14.0         # il s'arrête à cette distance du bord du corps, ou vient dans la main tendue
IMAGES_POUR_APPRIVOISER = 300     # cinq secondes près de quelqu'un de calme : le poisson devient son compagnon
PETALE_EAU, PETALE_LAVE = (1.0, 0.25, 0.55), (1.0, 0.75, 0.2)

# Faune
PLACES_FAUNE = 34
MEMOIRE = 300
# Les animaux fuient quiconque entre dans ce rayon, d'autant plus fort qu'il est près : on peut les pourchasser
DISTANCE_DE_FUITE = 115.0
# Le dernier masque lu, et le mode de l'installation (False : au sol, True : au mur, en miroir)
MASQUE = [None]
ELOIGNEMENT = [None]
MUR = [False]
# Au mur : les animaux fuient-ils de plus loin une grande silhouette ? Se règle par sc_etat.value5
COMPENSER = [True]
# Part de la taille dessinée qu'un animal garde libre autour de lui
PLACE_GARDEE = 0.8
ESPECES = ('baleine', 'raie', 'poisson', 'salamandre', 'phenix', 'serpent', 'papillon',
           'tortue', 'meduse', 'requin', 'pieuvre', 'scarabee', 'dragon')
# Trois étages par monde : les communs, le rare, la légende. Le rare et la légende sont tirés au sort parmi plusieurs
# espèces, jamais deux fois la même de suite : chaque grand animal qui entre est une surprise.
# `fuite` est la vitesse que la peur ajoute, en unités de sol par image. Un marcheur fait environ 1,9 : tous le
# distancent d'abord, puis s'essoufflent. C'est le souffle (IMAGES_DE_SOUFFLE) qui règle la durée de la poursuite
COMMUN, RARE, LEGENDE = 0, 1, 2
MONDES = (
    {'vivant': (0.5, 1.1, 1.6), 'etages': (
        ({'espece': 'poisson', 'nombre': 6, 'taille': 56, 'allure': 0.85, 'battement': 0.22, 'fuite': 2.8, 'gregaire': True},),
        ({'espece': 'raie', 'taille': 250, 'allure': 0.5, 'battement': 0.035, 'fuite': 2.6},
         {'espece': 'tortue', 'taille': 240, 'allure': 0.45, 'battement': 0.05, 'fuite': 2.4},
         {'espece': 'meduse', 'taille': 210, 'allure': 0.35, 'battement': 0.06, 'fuite': 2.2},
         {'espece': 'requin', 'taille': 310, 'allure': 0.7, 'battement': 0.09, 'fuite': 2.8}),
        ({'espece': 'baleine', 'taille': 500, 'allure': 0.42, 'battement': 0.022, 'fuite': 2.4},
         {'espece': 'pieuvre', 'taille': 440, 'allure': 0.45, 'battement': 0.05, 'fuite': 2.4}))},
    {'vivant': (1.3, 0.55, 0.1), 'etages': (
        ({'espece': 'papillon', 'nombre': 6, 'taille': 74, 'allure': 0.75, 'battement': 0.3, 'fuite': 2.8, 'gregaire': True},),
        ({'espece': 'salamandre', 'taille': 320, 'allure': 0.5, 'battement': 0.06, 'fuite': 2.6},
         {'espece': 'serpent', 'taille': 380, 'allure': 0.55, 'battement': 0.06, 'fuite': 2.6},
         {'espece': 'scarabee', 'taille': 240, 'allure': 0.55, 'battement': 0.12, 'fuite': 2.4}),
        ({'espece': 'phenix', 'taille': 480, 'allure': 0.6, 'battement': 0.04, 'fuite': 2.4},
         {'espece': 'dragon', 'taille': 540, 'allure': 0.6, 'battement': 0.07, 'fuite': 2.4}))},
)
# Un grand animal ne reste pas : passé ce temps, il sort du sol et un autre viendra plus tard
DUREE_DU_RARE = 60 * 40
# Même si personne ne joue, un grand animal traverse le sol de temps en temps
ATTENTE_DU_PASSAGE = (60 * 45, 60 * 80)
PRISES_POUR_LE_RARE = 4
# Après la légende, le sol se repose : pendant ce temps les prises ne comptent pas. La rareté se mérite
TREVE_APRES_LA_LEGENDE = 60 * 45
# Un animal poursuivi s'essouffle : après ce nombre d'images de fuite à fond, il ne va plus qu'au quart de sa vitesse
# de fuite et se laisse rattraper. Il reprend son souffle dès qu'on le laisse. C'est ce qui récompense la poursuite
IMAGES_DE_SOUFFLE = (300, 600, 1400)
REPRISE_DU_SOUFFLE = 0.002
DUREE_DE_LA_LEGENDE = 60 * 60     # en images : une minute, puis elle repart
FLEURS_DE_LA_FLORAISON = 7
DUREE_DE_LA_FLORAISON = 60 * 9

# Le filet : deux personnes sont reliées quand elles sont à cette distance l'une de l'autre, ni collées ni trop loin
FILET_MIN, FILET_MAX = 22.0, 125.0
EPAISSEUR_DU_FILET = 5.0

# Le jardin des prises : la fleur que laisse un grand animal attrapé, et le temps qu'elle met à disparaître
COULEUR_DES_TRACES = {'raie': (0.45, 0.8, 1.2), 'tortue': (0.4, 1.1, 0.7), 'meduse': (1.0, 0.5, 1.1), 'requin': (0.7, 0.8, 1.0),
                      'baleine': (0.5, 1.0, 1.3), 'pieuvre': (1.1, 0.45, 0.6), 'salamandre': (1.2, 0.6, 0.15),
                      'serpent': (1.2, 0.35, 0.1), 'scarabee': (1.1, 0.8, 0.2), 'phenix': (1.3, 0.7, 0.2), 'dragon': (1.2, 0.3, 0.3)}
DUREE_D_UNE_TRACE = 60 * 360
# Une fleur de prise sert à deux choses : elle attire les communs dans ce rayon (on sait où les trouver),
# et il en faut ce nombre en même temps sur le sol pour faire venir la légende
ATTRAIT_D_UNE_FLEUR = 130.0
FLEURS_POUR_LA_LEGENDE = 3
TRACES_MAX = 8

# Le bestiaire : une rangée de silhouettes en bas du sol. Ce qui a été attrapé dans la journée est gardé sur le disque
FICHIER_DU_BESTIAIRE = project.folder + '/pont/bestiaire.json'
RAYON_DU_BESTIAIRE = 9.0
# Colonne où le meneur écrit combien de places sont occupées : le shader ne parcourt que celles-là
COLONNE_DES_COMPTES = 63

# Une ligne par sorte de donnée, une colonne par animal ou par fleur
LIGNE_PLACE, LIGNE_POSTURE, LIGNE_TEINTE, LIGNE_FLEUR, LIGNE_PETALES, LIGNE_EFFORT, LIGNE_VISITEUR, LIGNE_ONDE, LIGNE_FILET = range(9)
PLACES_VISITEURS = 16
PLACES_ONDES = 8
PLACES_FILETS = 8
DONNEES = np.zeros((9, 64, 4), dtype=np.float32)

visiteurs = []
fleurs = []
habitants = []
# Les ondes de lumière qui s'élargissent sur le sol à chaque prise
ondes = []
# La liste des prises (image, espèce), pour relire une partie après coup
journal = []
# Les fils de lumière tendus entre deux personnes : (personne, personne, force de 0 à 1)
filets = []
etat = {'chaleur': 0.0, 'temps': 0, 'etage': COMMUN, 'prises': 0, 'legende_restante': 0, 'rare_restant': 0, 'treve': 0,
        'avant_passage': 60 * 30, 'derniers': {}, 'presences': (1.0, 0.0)}


# ---------- Le son : un lecteur par fichier, posé par son_setup.py ----------

# Mis à False par les essais accélérés, qui déclencheraient des milliers de sons
SON_ACTIF = [True]


def monde_sonore():
    return 'lave' if etat['chaleur'] > 0.5 else 'eau'


def jouer(nom):
    """Rejoue un son depuis son début. Sans effet si le son n'est pas monté dans le projet."""
    lecteur = op('son_' + nom)
    if SON_ACTIF[0] and lecteur is not None:
        lecteur.par.cuepulse.pulse()


def jouer_une_note(degre=None):
    """Joue une note de la gamme dans l'instrument du monde en cours : cloche de verre dans l'eau, bois dans la lave."""
    jouer(f'note_{monde_sonore()}_{random.randrange(5) if degre is None else degre}')


# ---------- Les règles propres au mur ----------
# La version mur a ses propres règles. Tout ce qui est écrit ici remplace, au mur seulement, le réglage du même nom
# défini plus haut pour le sol. Régler le mur ne change donc jamais le sol, et l'inverse non plus.
REGLES_DU_MUR = {
    'SURFACE_MIN': 120,                    # une personne debout à 3 m couvre environ 300 pixels : le reste est du décor
    'DISTANCE_DE_FUITE': 80.0,             # les animaux fuient le bord du corps, pas son centre
    'PRISES_POUR_LE_RARE': 3,              # trois compagnons, attrapés ou apprivoisés, font venir le rare
    'FLEURS_POUR_LA_LEGENDE': 2,           # deux rares attrapés font venir la légende
    'DUREE_DU_RARE': 60 * 50,              # le rare reste 50 secondes
    'DUREE_DE_LA_LEGENDE': 60 * 90,        # la légende reste une minute et demie
    'TREVE_APRES_LA_LEGENDE': 60 * 25,     # et le jeu reprend 25 secondes après elle
    'ATTENTE_DU_PASSAGE': (60 * 30, 60 * 50),  # sans aucune prise, un rare passe de lui-même plus souvent
}
# Les réglages du sol tels qu'ils sont écrits plus haut, gardés pour pouvoir y revenir
REGLES_DU_SOL = {nom: globals()[nom] for nom in REGLES_DU_MUR}


def appliquer_les_regles():
    """Met en place les réglages de la version en cours. Les fonctions lisent ces noms à chaque appel."""
    globals().update(REGLES_DU_MUR if MUR[0] else REGLES_DU_SOL)


# ---------- Suivi des personnes ----------

def lire_les_taches():
    """Renvoie le centre, en unités de sol, de chaque tache du masque assez grande pour être une personne."""
    # Lecture différée : TouchDesigner rend l'image demandée au passage précédent, sans arrêter la carte graphique.
    # Une lecture immédiate coûtait 16 millisecondes par image et faisait tomber la cadence
    image = op('sv_petit').numpyArray(delayed=True)
    if image is None:
        return []
    masque = image[..., 0]
    hauteur, largeur = masque.shape
    nombre, etiquettes, mesures, centres = cv2.connectedComponentsWithStats((masque > 0.5).astype(np.uint8), connectivity=8)
    surface_min = SURFACE_MIN
    gardees = [i for i in range(1, nombre) if mesures[i, cv2.CC_STAT_AREA] >= surface_min]
    if MUR[0]:
        # De face, un câble, un coin de bureau ou un reflet font de petites taches : seules les taches de la taille
        # d'une personne comptent, pour le suivi comme pour le contact
        corps = np.isin(etiquettes, gardees)
        MASQUE[0] = corps.astype(np.float32)
        # Distance de chaque point à la silhouette la plus proche, et sens dans lequel elle grandit :
        # au mur, les animaux fuient le bord du corps (une main tendue), pas son centre
        eloignement = cv2.distanceTransform((~corps).astype(np.uint8), cv2.DIST_L2, 3)
        ELOIGNEMENT[0] = (eloignement, *np.gradient(eloignement))
    taches = []
    for i in gardees:
        x, y = centres[i][0] / largeur * LARGEUR_SOL, centres[i][1] / hauteur * HAUTEUR_SOL
        main_x, main_y, tendue, taille = x, y, False, 0.0
        if MUR[0]:
            # La main : le point de la silhouette le plus éloigné du centre, au-dessus de lui.
            # Bras baissés, c'est le sommet de la tête ; bras levé ou tendu, c'est le bout des doigts
            lignes, colonnes = np.nonzero(etiquettes == i)
            en_haut = lignes > centres[i][1]
            if en_haut.any():
                ecarts = (colonnes[en_haut] - centres[i][0]) ** 2 + (lignes[en_haut] - centres[i][1]) ** 2
                bout = int(np.argmax(ecarts))
                main_x, main_y = colonnes[en_haut][bout] / largeur * LARGEUR_SOL, lignes[en_haut][bout] / hauteur * HAUTEUR_SOL
                # Une main est tendue quand ce point sort nettement du corps : sur le côté, ou bien au-dessus de la tête.
                # Sinon ce n'est que le sommet de la tête, et une fleur posée sur la tête ne plaît pas
                taille = mesures[i, cv2.CC_STAT_HEIGHT] / hauteur * HAUTEUR_SOL
                tendue = abs(main_x - x) > 0.22 * taille or main_y - y > 0.62 * taille
        taches.append((x, y, main_x, main_y, tendue, taille))
    return taches


def touche_le_corps(x, y, rayon):
    """Au mur : vrai si la silhouette de quelqu'un (une main, un bras, le corps) recouvre ce point."""
    masque = MASQUE[0]
    if masque is None:
        return False
    hauteur, largeur = masque.shape
    # Il faut toucher le cœur de l'animal : avec tout son corps pour filet, le toucher du bord était trop facile
    for dx, dy in ((0, 0),):
        colonne = int((x + dx * 0.5) / LARGEUR_SOL * largeur)
        ligne = int((y + dy * 0.5) / HAUTEUR_SOL * hauteur)
        if 0 <= colonne < largeur and 0 <= ligne < hauteur and masque[ligne, colonne] > 0.5:
            return True
    return False


def suivre_les_personnes():
    """Rattache chaque tache à la personne la plus proche de l'image d'avant, pour lui garder son identité."""
    taches = lire_les_taches()
    for visiteur in visiteurs:
        visiteur['vu'] = False
    for x, y, main_x, main_y, tendue, taille in taches:
        libres = [v for v in visiteurs if not v['vu']]
        proche = min(libres, key=lambda v: math.hypot(v['x'] - x, v['y'] - y), default=None)
        if proche is None or math.hypot(proche['x'] - x, proche['y'] - y) > SAUT_MAX:
            visiteurs.append({'x': x, 'y': y, 'vx': 0.0, 'vy': 0.0, 'repos': 0, 'absence': 0, 'vu': True, 'ancre': (x, y),
                              'main': [main_x, main_y], 'tendue': 0, 'taille': taille})
            # Le sol salue celui qui entre par la note la plus grave de la gamme
            jouer_une_note(0)
            continue
        ancien_x, ancien_y = proche['x'], proche['y']
        proche['x'] += (x - proche['x']) * 0.35
        proche['y'] += (y - proche['y']) * 0.35
        proche['vx'] += (proche['x'] - ancien_x - proche['vx']) * 0.2
        proche['vy'] += (proche['y'] - ancien_y - proche['vy']) * 0.2
        proche['vu'] = True
        main = proche.setdefault('main', [main_x, main_y])
        main[0] += (main_x - main[0]) * 0.3
        main[1] += (main_y - main[1]) * 0.3
        proche['taille'] = proche.get('taille', taille) + (taille - proche.get('taille', taille)) * 0.1
        # Compte les images où la main est tendue ; il retombe vite quand elle se baisse
        proche['tendue'] = min(proche.get('tendue', 0) + 1, 40) if tendue else max(proche.get('tendue', 0) - 3, 0)
    for visiteur in visiteurs:
        visiteur['absence'] = 0 if visiteur['vu'] else visiteur['absence'] + 1
        compter_le_repos(visiteur)
    visiteurs[:] = [v for v in visiteurs if v['absence'] <= IMAGES_AVANT_OUBLI]


def compter_le_repos(visiteur):
    """Compte les images passées près de l'ancre. S'en éloigner déplace l'ancre et remet le compte à zéro."""
    if math.hypot(visiteur['x'] - visiteur['ancre'][0], visiteur['y'] - visiteur['ancre'][1]) > RAYON_D_ARRET:
        visiteur['ancre'] = (visiteur['x'], visiteur['y'])
        if visiteur['repos'] > IMAGES_POUR_ETRE_CALME:
            # Celui qui se remet à bouger fait sursauter les poissons venus près de lui : ils ont un instant pour fuir
            visiteur['sursaut'] = IMAGES_DE_SURSAUT
        visiteur['repos'] = 0
    else:
        visiteur['repos'] += 1
    visiteur['sursaut'] = max(0, visiteur.get('sursaut', 0) - 1)


chasseur = {'x': 160.0, 'y': 90.0, 'vx': 0.0, 'vy': 0.0, 'repos': 0, 'absence': 0, 'vu': True, 'ancre': (160.0, 90.0)}


def promener_le_chasseur_fictif():
    """Un visiteur fictif qui court après l'animal visible le plus proche, pour essayer le jeu sans personne sous la Kinect."""
    proies = [h for h in habitants if est_visible(h) and not h['pris'] and h['maitre'] is None]
    cible = chasseur.get('cible')
    # Comme une vraie personne, il vise le plus gros animal en vue et ne le lâche pas pendant vingt secondes
    if cible not in proies or etat['temps'] > chasseur.get('fin_de_poursuite', 0):
        cible = min(proies, key=lambda h: (-h['etage'], math.hypot(h['x'] - chasseur['x'], h['y'] - chasseur['y'])), default=None)
        chasseur['cible'], chasseur['fin_de_poursuite'] = cible, etat['temps'] + 1200
    if cible is None:
        return
    dx, dy = cible['x'] - chasseur['x'], cible['y'] - chasseur['y']
    distance = math.hypot(dx, dy) + 0.001
    # Un marcheur pressé, qui ne sort pas du sol
    chasseur['vx'], chasseur['vy'] = dx / distance * 1.9, dy / distance * 1.9
    chasseur['x'] = borner(chasseur['x'] + chasseur['vx'], 0, LARGEUR_SOL)
    chasseur['y'] = borner(chasseur['y'] + chasseur['vy'], 0, HAUTEUR_SOL)
    compter_le_repos(chasseur)


# ---------- Le filet : un fil de lumière entre deux personnes proches ----------

def tendre_les_filets():
    """Relie chaque personne à sa voisine la plus proche, si elle est à bonne distance. À cinq, on obtient quelques
    fils et non une toile de dix."""
    filets.clear()
    deja_tendus = set()
    for personne in visiteurs:
        autres = [autre for autre in visiteurs if autre is not personne]
        voisine = min(autres, key=lambda autre: math.hypot(personne['x'] - autre['x'], personne['y'] - autre['y']), default=None)
        if voisine is None:
            continue
        distance = math.hypot(personne['x'] - voisine['x'], personne['y'] - voisine['y'])
        paire = frozenset((id(personne), id(voisine)))
        if FILET_MIN < distance < FILET_MAX and paire not in deja_tendus and len(filets) < PLACES_FILETS:
            deja_tendus.add(paire)
            # Le fil faiblit quand les deux personnes s'éloignent, jusqu'à se rompre
            filets.append((personne, voisine, borner((FILET_MAX - distance) / 30)))


def distance_au_fil(x, y, premier, second):
    ax, ay, bx, by = premier['x'], premier['y'], second['x'], second['y']
    longueur2 = (bx - ax) ** 2 + (by - ay) ** 2
    part = borner(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / longueur2) if longueur2 > 0 else 0.0
    return math.hypot(x - (ax + part * (bx - ax)), y - (ay + part * (by - ay)))


def est_immobile(visiteur):
    return visiteur['repos'] > IMAGES_POUR_ETRE_IMMOBILE


# ---------- Affluence : l'eau par défaut, la lave quand il y a du monde ----------

def borner(valeur, bas=0.0, haut=1.0):
    return max(bas, min(haut, valeur))


def mesurer_l_affluence(foule_en_plus):
    foule = len(visiteurs) + foule_en_plus
    cible = borner((foule - 1) / (FOULE_POUR_LA_LAVE - 1))
    etat['chaleur'] += (cible - etat['chaleur']) * INERTIE_DE_LA_CHALEUR


def calculer_les_presences():
    """L'eau s'efface avant que la lave n'apparaisse : on ne voit jamais les deux faunes à la fois."""
    def seuil(bas, haut):
        return borner((etat['chaleur'] - bas) / (haut - bas))
    return 1 - seuil(0.35, 0.6), seuil(0.5, 0.75)


# ---------- Jardin : une fleur éclot là où quelqu'un s'arrête, et se défait quand il repart ----------

def faire_pousser(visiteur):
    dose = etat['chaleur'] ** 2 * (3 - 2 * etat['chaleur'])
    variation = 0.75 + random.random() * 0.5
    teinte = [min((eau + (lave - eau) * dose) * variation, 1.2) for eau, lave in zip(PETALE_EAU, PETALE_LAVE)]
    jouer('eclosion_' + monde_sonore())
    # Au sol, la fleur entoure la personne. Au mur, elle éclot dans sa main, à la taille d'une fleur qu'on tient
    x, y = visiteur.get('main', (visiteur['x'], visiteur['y'])) if MUR[0] else (visiteur['x'], visiteur['y'])
    petit, grand = (RAYON_FLEUR_AU_MUR if MUR[0] else (RAYON_FLEUR_MIN, RAYON_FLEUR_MAX))
    fleurs.append({'x': x, 'y': y, 'ouverture': 0.0, 'tenue': True, 'hote': visiteur,
                   'angle': random.random() * 6.28, 'teinte': teinte,
                   'rayon': petit + random.random() * (grand - petit)})


def faire_fleurir_le_sol():
    """La récompense de la légende : des fleurs éclosent partout sur le sol, puis se referment."""
    jouer('floraison_' + monde_sonore())
    dose = etat['chaleur'] ** 2 * (3 - 2 * etat['chaleur'])
    # Une fleur par case d'une grille de quatre sur deux, tirée dans le désordre : elles couvrent le sol sans s'empiler
    cases = random.sample([(colonne, ligne) for colonne in range(4) for ligne in range(2)], FLEURS_DE_LA_FLORAISON)
    for colonne, ligne in cases:
        variation = 0.75 + random.random() * 0.5
        teinte = [min((eau + (lave - eau) * dose) * variation, 1.2) for eau, lave in zip(PETALE_EAU, PETALE_LAVE)]
        fleurs.append({'x': (colonne + 0.25 + random.random() * 0.5) * LARGEUR_SOL / 4, 'y': 28 + (ligne + 0.2 + random.random() * 0.6) * (HAUTEUR_SOL - 34) / 2,
                       'ouverture': 0.0, 'tenue': True, 'hote': None, 'duree': DUREE_DE_LA_FLORAISON + random.randrange(120),
                       'angle': random.random() * 6.28, 'teinte': teinte, 'rayon': 24 + random.random() * 9})


def cultiver_le_jardin():
    for visiteur in visiteurs:
        deja_fleuri = any(fleur['tenue'] and fleur['hote'] is visiteur for fleur in fleurs)
        # Au mur, la fleur ne vient que dans une main tendue et tenue un instant
        main_offerte = not MUR[0]
        if visiteur['repos'] > ATTENTE_AVANT_FLEUR and main_offerte and not deja_fleuri and len(fleurs) < PLACES_FLEURS - FLEURS_DE_LA_FLORAISON:
            faire_pousser(visiteur)
    for fleur in fleurs:
        if fleur['hote'] is None:
            # Une fleur de la floraison ne dépend de personne : elle tient le temps qui lui est donné
            fleur['duree'] -= 1
            fleur['tenue'] = fleur['duree'] > 0
        elif fleur['hote'] not in visiteurs or fleur['hote']['repos'] == 0:
            fleur['tenue'] = False
        elif MUR[0] and fleur['hote'].get('tendue', 0) == 0:
            fleur['tenue'] = False
        elif MUR[0] and fleur['tenue'] and 'main' in fleur['hote']:
            # La fleur suit la main qui la tient, avec un peu de retard
            fleur['x'] += (fleur['hote']['main'][0] - fleur['x']) * 0.2
            fleur['y'] += (fleur['hote']['main'][1] - fleur['y']) * 0.2
        fleur['ouverture'] = min(1.0, fleur['ouverture'] + 1 / 110) if fleur['tenue'] else fleur['ouverture'] - 1 / 70
        fleur['angle'] += 0.002
    fleurs[:] = [fleur for fleur in fleurs if fleur['ouverture'] > 0]


# ---------- Faune : peu d'animaux, qui entrent par les bords ----------

def tirer_une_espece(monde, etage):
    """Tire une espèce de cet étage comme on tire d'un sac : toutes passent avant qu'une seule ne revienne."""
    sac = etat['derniers'].setdefault((monde, etage), [])
    if not sac:
        sac.extend(random.sample(MONDES[monde]['etages'][etage], len(MONDES[monde]['etages'][etage])))
    return sac.pop()


def faire_entrer(monde, etage, meneur=None):
    """Fait entrer un animal par un bord du sol, tourné vers l'intérieur. Il apparaît peu à peu."""
    modele = tirer_une_espece(monde, etage)
    taille = modele['taille'] * (0.9 + random.random() * 0.2)
    rayon = taille / 8
    entrees = ((-rayon, random.random() * HAUTEUR_SOL, 0.0), (LARGEUR_SOL + rayon, random.random() * HAUTEUR_SOL, math.pi),
               (random.random() * LARGEUR_SOL, -rayon, math.pi / 2), (random.random() * LARGEUR_SOL, HAUTEUR_SOL + rayon, -math.pi / 2))
    # Il entre par le bord le plus loin des personnes : on le voit arriver, on ne le reçoit pas dans les pieds
    x, y, cap = max(entrees, key=lambda e: min((math.hypot(e[0] - v['x'], e[1] - v['y']) for v in visiteurs), default=random.random()))
    habitant = {
        'espece': ESPECES.index(modele['espece']), 'monde': monde, 'etage': etage, 'teinte': MONDES[monde]['vivant'], 'meneur': meneur,
        'x': x, 'y': y, 'cap': cap, 'virage': 0.0, 'nage': random.random() * 6.28, 'eclat': 0.0, 'elan': 0.0, 'effort': 0.8, 'vitesse': 0.0,
        'humeur': [random.random() * 6.28 for _ in range(4)], 'caps': [cap] * MEMOIRE, 'instant': 0,
        'taille': taille, 'allure': modele['allure'] * (0.85 + random.random() * 0.3), 'battement': modele['battement'],
        'fuite': modele['fuite'], 'souffle': 1.0, 'maitre': None, 'vie': 0.0, 'pris': False, 'part': False, 'entree': 200}
    habitants.append(habitant)
    return habitant


def completer_les_communs():
    """Garde le banc de chaque monde au complet : un commun attrapé est remplacé par un autre, qui entre par un bord."""
    for monde, description in enumerate(MONDES):
        # Les compagnons ne font plus partie du banc : un commun adopté est remplacé par un autre, sauvage
        banc = [h for h in habitants if h['monde'] == monde and h['etage'] == COMMUN and not h['pris'] and h['maitre'] is None]
        meneur = banc[0] if banc else None
        for membre in banc[1:]:
            membre['meneur'] = meneur
        if meneur is not None:
            meneur['meneur'] = None
        for _ in range(description['etages'][COMMUN][0]['nombre'] - len(banc)):
            nouveau = faire_entrer(monde, COMMUN, meneur)
            meneur = meneur or nouveau


def faire_entrer_l_etage(etage):
    for monde in range(len(MONDES)):
        faire_entrer(monde, etage)


def est_visible(habitant):
    return etat['presences'][habitant['monde']] > 0.5 and habitant['vie'] > 0.5


def planter_une_trace(habitant):
    """Le grand animal attrapé laisse une fleur de sa couleur, plus grande pour une légende, qui pâlira peu à peu."""
    traces = [fleur for fleur in fleurs if fleur.get('trace')]
    if len(traces) >= TRACES_MAX:
        fleurs.remove(traces[0])
    fleurs.append({'x': borner(habitant['x'], 20, LARGEUR_SOL - 20), 'y': borner(habitant['y'], 30, HAUTEUR_SOL - 15),
                   'ouverture': 0.0, 'tenue': True, 'hote': None, 'trace': True, 'duree': DUREE_D_UNE_TRACE,
                   'angle': random.random() * 6.28, 'teinte': list(COULEUR_DES_TRACES[ESPECES[habitant['espece']]]),
                   'rayon': 17.0 if habitant['etage'] == RARE else 26.0})


def lire_le_bestiaire():
    """Renvoie les espèces attrapées aujourd'hui. Le fichier ne garde qu'un jour : le lendemain, tout est à refaire."""
    try:
        with open(FICHIER_DU_BESTIAIRE, encoding='utf-8') as fichier:
            contenu = json.load(fichier)
    except (OSError, ValueError):
        return set()
    return set(contenu['especes']) if contenu.get('jour') == datetime.date.today().isoformat() else set()


def inscrire_au_bestiaire(habitant):
    espece = ESPECES[habitant['espece']]
    if espece in bestiaire:
        return
    bestiaire.add(espece)
    with open(FICHIER_DU_BESTIAIRE, 'w', encoding='utf-8') as fichier:
        json.dump({'jour': datetime.date.today().isoformat(), 'especes': sorted(bestiaire)}, fichier)
    # Sa silhouette s'allume au bord du sol, signalée par une petite onde
    for monde, modele, x, y in places_du_bestiaire():
        if modele['espece'] == espece and monde == habitant['monde']:
            lancer_une_onde(x, y, 0.6)


def places_du_bestiaire():
    """Renvoie (monde, modèle, x, y) pour chaque grand animal, rangés en une ligne centrée en bas du sol."""
    places = []
    for monde, description in enumerate(MONDES):
        modeles = [modele for etage in (RARE, LEGENDE) for modele in description['etages'][etage]]
        for rang, modele in enumerate(modeles):
            places.append((monde, modele, LARGEUR_SOL / 2 + (rang - (len(modeles) - 1) / 2) * 25, 12.0))
    return places


bestiaire = lire_le_bestiaire()


def lancer_une_onde(x, y, force):
    if len(ondes) < PLACES_ONDES:
        ondes.append({'x': x, 'y': y, 'rayon': 4.0, 'force': force})


def compagnons_de(personne):
    return [h for h in habitants if h['maitre'] is personne and not h['pris']]


def adopter(habitant, preneur):
    """Le commun attrapé devient le compagnon de celui qui l'a touché. Le quatrième compagnon fait venir le rare."""
    habitant['maitre'] = preneur
    habitant['eclat'] = 1.0
    habitant['elan'] = 0.0
    if len(compagnons_de(preneur)) >= PRISES_POUR_LE_RARE and etat['etage'] == COMMUN and etat['treve'] == 0:
        appeler_le_rare()


def liberer_l_escorte(monde):
    """Le grand animal est pris ou reparti : les compagnons ont fait leur travail et se dispersent en poussière."""
    for habitant in habitants:
        if habitant['maitre'] is not None and habitant['monde'] == monde:
            habitant['pris'] = True


def attraper(habitant, preneur=None):
    """Une personne vient de toucher l'animal. Un commun la suit désormais ; un grand animal éclate et le jeu avance."""
    journal.append((etat['temps'], ESPECES[habitant['espece']]))
    # Un éclat, et une note d'autant plus haute dans la gamme que l'animal est rare
    jouer('eclat')
    jouer_une_note((random.randrange(3), 3, 4)[habitant['etage']])
    lancer_une_onde(habitant['x'], habitant['y'], (0.5, 1.0, 2.0)[habitant['etage']])
    if habitant['etage'] == COMMUN:
        etat['prises'] += 1
        if preneur is not None and len(compagnons_de(preneur)) < PRISES_POUR_LE_RARE:
            adopter(habitant, preneur)
        else:
            # Celui qui a déjà toute son escorte, ou une prise sans preneur : le commun éclate simplement
            habitant['pris'] = True
            habitant['eclat'] = 1.0
        return
    habitant['pris'] = True
    habitant['eclat'] = 1.0
    planter_une_trace(habitant)
    inscrire_au_bestiaire(habitant)
    liberer_l_escorte(habitant['monde'])
    if habitant['etage'] == RARE:
        recommencer_le_jeu()
        if len(fleurs_de_prise()) >= FLEURS_POUR_LA_LEGENDE:
            appeler_la_legende()
    else:
        # La légende est prise : les fleurs qui l'avaient appelée se fondent dans la floraison du sol entier
        for fleur in fleurs_de_prise():
            fleur['duree'] = min(fleur['duree'], DUREE_DE_LA_FLORAISON)
        faire_fleurir_le_sol()
        recommencer_le_jeu()
        etat['treve'] = TREVE_APRES_LA_LEGENDE


def fleurs_de_prise():
    return [fleur for fleur in fleurs if fleur.get('trace') and fleur['tenue']]


def appeler_la_legende():
    """Assez de fleurs de prise sont réunies : chacune lance une onde, et la légende entre."""
    etat['etage'] = LEGENDE
    etat['legende_restante'] = DUREE_DE_LA_LEGENDE
    for fleur in fleurs_de_prise():
        lancer_une_onde(fleur['x'], fleur['y'], 1.4)
    jouer('appel_legende_' + monde_sonore())
    faire_entrer_l_etage(LEGENDE)


def aller_vers_une_fleur(habitant):
    """Un commun tranquille se laisse attirer par la fleur de prise la plus proche et vient tourner autour."""
    if habitant['etage'] != COMMUN or habitant['elan'] > 0.1:
        return 0.0
    proche = min(fleurs_de_prise(), key=lambda f: math.hypot(f['x'] - habitant['x'], f['y'] - habitant['y']), default=None)
    if proche is None:
        return 0.0
    dx, dy = proche['x'] - habitant['x'], proche['y'] - habitant['y']
    distance = math.hypot(dx, dy)
    if distance > ATTRAIT_D_UNE_FLEUR:
        return 0.0
    # De loin il vient droit dessus, de près il tourne autour au lieu de se poser dessus
    vise = math.atan2(dy, dx) + (1.3 if distance < proche['rayon'] * 1.4 else 0.0)
    return ecart_vers(habitant, vise) * 0.035


def appeler_le_rare():
    etat['etage'], etat['rare_restant'] = RARE, DUREE_DU_RARE
    jouer('appel_rare_' + monde_sonore())
    faire_entrer_l_etage(RARE)


def recommencer_le_jeu():
    etat['etage'], etat['prises'], etat['legende_restante'] = COMMUN, 0, 0
    etat['avant_passage'] = random.randrange(*ATTENTE_DU_PASSAGE)
    for habitant in habitants:
        if habitant['etage'] != COMMUN and not habitant['pris']:
            habitant['part'] = True


def est_sorti(habitant):
    rayon = habitant['taille'] / 8
    return (habitant['x'] < -rayon or habitant['x'] > LARGEUR_SOL + rayon
            or habitant['y'] < -rayon or habitant['y'] > HAUTEUR_SOL + rayon)


def cap_vers_la_sortie(habitant):
    """Le cap qui mène au bord le plus proche."""
    sorties = ((habitant['x'], math.pi), (LARGEUR_SOL - habitant['x'], 0.0), (habitant['y'], -math.pi / 2), (HAUTEUR_SOL - habitant['y'], math.pi / 2))
    return min(sorties)[1]


def mener_le_jeu():
    """Fait vieillir les ondes, retire les animaux disparus, et laisse repartir la légende que personne n'a attrapée."""
    for onde in ondes:
        onde['rayon'] += 2.2
        onde['force'] *= 0.985
    ondes[:] = [onde for onde in ondes if onde['rayon'] < 420]
    for habitant in habitants:
        habitant['vie'] = borner(habitant['vie'] + (-0.02 if habitant['pris'] else 0.012))
        habitant['entree'] = max(0, habitant['entree'] - 1)
    # Un animal attrapé disparaît en poussière. Un animal qui repart n'est retiré qu'une fois tout à fait sorti du sol
    habitants[:] = [h for h in habitants if not ((h['pris'] and h['vie'] <= 0) or (h['part'] and est_sorti(h)))]
    if etat['etage'] == COMMUN and etat['treve'] == 0:
        etat['avant_passage'] -= 1
        if etat['avant_passage'] <= 0:
            appeler_le_rare()
    if etat['etage'] == RARE:
        etat['rare_restant'] -= 1
        if etat['rare_restant'] <= 0:
            # Le rare repart sans avoir été attrapé, et l'escorte qui le tenait se disperse
            recommencer_le_jeu()
            for monde in range(len(MONDES)):
                liberer_l_escorte(monde)
    etat['treve'] = max(0, etat['treve'] - 1)
    # Un compagnon dont la personne a quitté le sol redevient sauvage
    for habitant in habitants:
        if habitant['maitre'] is not None and habitant['maitre'] not in visiteurs:
            habitant['maitre'] = None
    if etat['etage'] == LEGENDE:
        etat['legende_restante'] -= 1
        if etat['legende_restante'] <= 0:
            # La légende repart : les fleurs qui l'avaient appelée ont servi, elles se referment
            for fleur in fleurs_de_prise():
                fleur['duree'] = min(fleur['duree'], 120)
            recommencer_le_jeu()
    completer_les_communs()


def ecart_vers(habitant, angle_vise):
    return math.atan2(math.sin(angle_vise - habitant['cap']), math.cos(angle_vise - habitant['cap']))


def reagir_au_mur(habitant, rayon_de_prise, distance_de_fuite):
    """Au mur, l'animal réagit à la silhouette entière. Renvoie le virage voulu, ou None s'il vient d'être attrapé."""
    proche = min(visiteurs, key=lambda v: math.hypot(v['x'] - habitant['x'], v['y'] - habitant['y']))
    calme = proche['repos'] > IMAGES_POUR_ETRE_CALME
    # Plus on est près de la Kinect, plus la silhouette est grande et balaie l'écran. Les animaux fuient donc
    # un géant de plus loin, dans la même proportion : la difficulté reste la même où qu'on se tienne
    if COMPENSER[0]:
        distance_de_fuite *= borner(proche.get('taille', 0.0) / TAILLE_DE_REFERENCE, 1.0, 2.6)
    if not calme and proche.get('sursaut', 0) == 0 and touche_le_corps(habitant['x'], habitant['y'], rayon_de_prise):
        # On attrape avec n'importe quelle partie de sa silhouette, mais seulement en mouvement
        attraper(habitant, proche)
        return None
    if ELOIGNEMENT[0] is None:
        return 0.0
    eloignement, pente_y, pente_x = ELOIGNEMENT[0]
    hauteur, largeur = eloignement.shape
    colonne = min(largeur - 1, max(0, int(habitant['x'] / LARGEUR_SOL * largeur)))
    ligne = min(hauteur - 1, max(0, int(habitant['y'] / HAUTEUR_SOL * hauteur)))
    distance = float(eloignement[ligne, colonne]) * LARGEUR_SOL / largeur
    vers_le_large = math.atan2(float(pente_y[ligne, colonne]), float(pente_x[ligne, colonne]))
    if calme and habitant['etage'] == COMMUN:
        # Quelqu'un d'immobile est un récif : les petits poissons viennent à sa main tendue, sinon au bord de son corps
        main = proche.get('main') if proche.get('tendue', 0) >= 25 else None
        if main is not None:
            ecart = math.hypot(main[0] - habitant['x'], main[1] - habitant['y'])
            pres = ecart < 26
            consigne = ecart_vers(habitant, math.atan2(main[1] - habitant['y'], main[0] - habitant['x'])) * (0.02 if pres else 0.07)
        elif distance < ATTRAIT_DU_CORAIL:
            pres = distance < DISTANCE_AU_CORAIL + 12
            if distance < DISTANCE_AU_CORAIL:
                consigne = ecart_vers(habitant, vers_le_large) * 0.08
            else:
                consigne = ecart_vers(habitant, vers_le_large + math.pi) * 0.06
        else:
            return 0.0
        habitant['confiance'] = habitant.get('confiance', 0) + 1 if pres else max(0, habitant.get('confiance', 0) - 2)
        if habitant['confiance'] > IMAGES_POUR_APPRIVOISER and len(compagnons_de(proche)) < PRISES_POUR_LE_RARE:
            habitant['confiance'] = 0
            jouer_une_note()
            lancer_une_onde(habitant['x'], habitant['y'], 0.6)
            adopter(habitant, proche)
        return consigne
    habitant['confiance'] = 0
    if distance < distance_de_fuite:
        urgence = max(1 - distance / distance_de_fuite, 1.0 if proche.get('sursaut', 0) > 0 and distance < 45 else 0.0)
        habitant['elan'] = max(habitant['elan'], urgence)
        return ecart_vers(habitant, vers_le_large) * 0.12 * urgence
    return 0.0


def reagir_aux_visiteurs(habitant):
    """Fuit quiconque approche, immobile ou non, en prenant de l'élan. Se fait attraper si on le touche."""
    consigne = 0.0
    if habitant['pris'] or habitant['maitre'] is not None or not est_visible(habitant):
        return consigne
    # Tant qu'il n'est pas tout à fait entré, il avance sans voir personne et on ne peut pas l'attraper :
    # s'il fuyait déjà, il resterait collé au bord par lequel il arrive
    if habitant['entree'] > 0 or habitant['vie'] < 0.9:
        return consigne
    prenable = True
    # On touche un animal en entrant dans le cœur de son corps, à peu près la moitié de ce qu'on en voit
    rayon_de_prise = max(10.0, habitant['taille'] / 8 * 0.3)
    distance_de_fuite = DISTANCE_DE_FUITE
    if MUR[0] and visiteurs:
        consigne_du_mur = reagir_au_mur(habitant, rayon_de_prise, distance_de_fuite)
        if consigne_du_mur is None:
            return consigne
        consigne += consigne_du_mur
    for visiteur in [] if MUR[0] else visiteurs:
        dx, dy = habitant['x'] - visiteur['x'], habitant['y'] - visiteur['y']
        distance = math.hypot(dx, dy)
        if prenable and not MUR[0] and distance < rayon_de_prise:
            attraper(habitant, visiteur)
            return consigne
        if distance < distance_de_fuite:
            urgence = 1 - distance / distance_de_fuite
            consigne += ecart_vers(habitant, math.atan2(dy, dx)) * 0.12 * urgence
            habitant['elan'] = max(habitant['elan'], urgence)
    for premier, second, force in filets:
        if force > 0.3 and distance_au_fil(habitant['x'], habitant['y'], premier, second) < EPAISSEUR_DU_FILET + rayon_de_prise * 0.4:
            # La prise revient à celui des deux qui est le plus près de l'animal
            attraper(habitant, min((premier, second), key=lambda p: math.hypot(p['x'] - habitant['x'], p['y'] - habitant['y'])))
            break
    return consigne


def longer_les_bords(habitant):
    """Un animal en fuite près d'un bord ne s'y écrase pas : il vire pour le longer et ressortir du coin."""
    PORTEE = 38.0
    vers_l_interieur_x = max(0.0, 1 - habitant['x'] / PORTEE) - max(0.0, 1 - (LARGEUR_SOL - habitant['x']) / PORTEE)
    vers_l_interieur_y = max(0.0, 1 - habitant['y'] / PORTEE) - max(0.0, 1 - (HAUTEUR_SOL - habitant['y']) / PORTEE)
    force = math.hypot(vers_l_interieur_x, vers_l_interieur_y)
    if force < 0.01:
        return 0.0
    return ecart_vers(habitant, math.atan2(vers_l_interieur_y, vers_l_interieur_x)) * 0.16 * min(force, 1.0)


def rayon_de(habitant):
    return habitant['taille'] / 8 * PLACE_GARDEE


def eviter_les_autres(habitant):
    """Chacun garde sa place : deux animaux du même monde ne se chevauchent pas."""
    consigne = 0.0
    for autre in habitants:
        if autre is habitant or autre['monde'] != habitant['monde'] or autre['pris'] or autre['maitre'] is not None:
            continue
        dx, dy = habitant['x'] - autre['x'], habitant['y'] - autre['y']
        distance = math.hypot(dx, dy) + 0.001
        espace = rayon_de(habitant) + rayon_de(autre)
        if distance >= espace:
            continue
        urgence = 1 - distance / espace
        consigne += ecart_vers(habitant, math.atan2(dy, dx)) * 0.06 * urgence
        # Les petits cèdent la place aux gros : chacun est repoussé en proportion de la taille de l'autre
        part = autre['taille'] / (habitant['taille'] + autre['taille'])
        # Rattrape à chaque image un tiers de l'empiètement : deux corps ne restent jamais l'un sur l'autre
        recul = (espace - distance) * 0.33 * part
        habitant['x'] += dx / distance * recul
        habitant['y'] += dy / distance * recul
    return consigne


def suivre_le_groupe(habitant):
    meneur = habitant['meneur']
    if meneur is None:
        return 0.0
    dx, dy = meneur['x'] - habitant['x'], meneur['y'] - habitant['y']
    rappel = ecart_vers(habitant, math.atan2(dy, dx)) * 0.012 if math.hypot(dx, dy) > 34 else 0.0
    return rappel + ecart_vers(habitant, meneur['cap']) * 0.008


def flaner(habitant):
    """Une errance propre à chaque animal : trois ondes lentes qui ne retombent jamais ensemble, donc jamais le même trajet."""
    temps, humeur = etat['temps'], habitant['humeur']
    return (math.sin(temps * 0.0041 + humeur[0]) + 0.7 * math.sin(temps * 0.0093 + humeur[1])
            + 0.4 * math.sin(temps * 0.0217 + humeur[2])) * 0.004


def choisir_l_effort(habitant):
    """Un animal ne nage pas en continu : il donne quelques coups de queue puis se laisse glisser. En fuite, il force."""
    envie = 0.5 + 0.5 * math.sin(etat['temps'] * 0.013 + habitant['humeur'][3])
    return borner(0.15 + 0.6 * envie ** 3 + habitant['elan'] + 0.5 * habitant['eclat'])


def proie_de_l_escorte(habitant):
    """Le grand animal rare que les compagnons doivent encercler, s'il y en a un en vue dans leur monde."""
    for autre in habitants:
        if autre['etage'] == RARE and autre['monde'] == habitant['monde'] and est_visible(autre) and not autre['pris'] and not autre['part']:
            return autre
    return None


def escorter(habitant):
    """Un compagnon tourne autour de sa personne. Dès qu'un rare est en vue, il file l'encercler pour le ralentir."""
    maitre = habitant['maitre']
    suite = compagnons_de(maitre)
    proie = proie_de_l_escorte(habitant)
    centre_x, centre_y, rayon = (proie['x'], proie['y'], proie['taille'] / 8 * 0.7) if proie else (maitre['x'], maitre['y'], 19.0)
    angle = etat['temps'] * 0.025 + suite.index(habitant) * 2 * math.pi / len(suite)
    rayon_x = rayon_y = rayon
    if MUR[0] and not proie:
        # Au mur, la personne est une silhouette entière : ses compagnons tournent autour de son corps, pas dedans
        taille = maitre.get('taille', 100.0)
        rayon_x, rayon_y = max(32.0, 0.32 * taille), 0.55 * taille + 10
    dx = centre_x + rayon_x * math.cos(angle) - habitant['x']
    dy = borner(centre_y + rayon_y * math.sin(angle), 8, HAUTEUR_SOL - 6) - habitant['y']
    # Il rejoint sa place d'un mouvement souple, plus vif quand il est loin
    pas = min(3.2, 0.12 * math.hypot(dx, dy) + 0.2)
    distance = math.hypot(dx, dy) + 0.001
    habitant['x'] += dx / distance * min(pas, distance)
    habitant['y'] += dy / distance * min(pas, distance)
    habitant['cap'] += ecart_vers(habitant, math.atan2(dy, dx) if distance > 3 else angle + math.pi / 2) * 0.25
    habitant['instant'] = (habitant['instant'] + 1) % MEMOIRE
    habitant['caps'][habitant['instant']] = habitant['cap']
    habitant['vitesse'] = max(pas, 0.3)
    habitant['effort'] = 0.7
    habitant['nage'] += habitant['battement'] * 1.8
    habitant['eclat'] *= 0.94
    habitant['vie'] = max(habitant['vie'], 0.6)


def escorte_autour(habitant):
    """Compte les compagnons qui encerclent ce grand animal."""
    portee = habitant['taille'] / 8 + 14
    return sum(1 for h in habitants if h['maitre'] is not None and not h['pris'] and h['monde'] == habitant['monde']
               and math.hypot(h['x'] - habitant['x'], h['y'] - habitant['y']) < portee)


def vivre(habitant, rang):
    if habitant['maitre'] is not None and not habitant['pris']:
        escorter(habitant)
        return
    marge = min(45.0, 12 + habitant['taille'] * 0.07)
    consigne = (flaner(habitant) + reagir_aux_visiteurs(habitant) + suivre_le_groupe(habitant) + eviter_les_autres(habitant)
                + aller_vers_une_fleur(habitant))
    dehors = (habitant['x'] < marge or habitant['x'] > LARGEUR_SOL - marge
              or habitant['y'] < marge or habitant['y'] > HAUTEUR_SOL - marge)
    en_fuite = habitant['elan'] > 0.15
    # Une fois entré, un animal reste sur le sol : on peut l'acculer contre un bord, seul ou à plusieurs.
    # (Les laisser sortir par un bord pour rentrer par l'autre les rendait presque impossibles à attraper.)
    reste_sur_le_sol = habitant['entree'] == 0
    if habitant['part']:
        # Un animal qui repart gagne le bord le plus proche et sort tout à fait du sol, sans se presser
        consigne = ecart_vers(habitant, cap_vers_la_sortie(habitant)) * 0.04
        habitant['elan'] = max(habitant['elan'], 0.25)
    elif en_fuite and reste_sur_le_sol:
        consigne += longer_les_bords(habitant)
    elif dehors and not en_fuite:
        vers_le_centre = math.atan2(HAUTEUR_SOL / 2 - habitant['y'], LARGEUR_SOL / 2 - habitant['x'])
        consigne += ecart_vers(habitant, vers_le_centre) * 0.03
    # Les gros animaux tournent plus lentement, sauf quand ils fuient
    souplesse = 1.0 if en_fuite else 60 / (60 + habitant['taille'] * 0.15)
    habitant['virage'] += (consigne * souplesse - habitant['virage']) * (0.2 if en_fuite else 0.08)
    habitant['cap'] += habitant['virage']
    habitant['instant'] = (habitant['instant'] + 1) % MEMOIRE
    habitant['caps'][habitant['instant']] = habitant['cap']
    # L'effort monte vite et retombe lentement. La vitesse le suit avec l'inertie d'un corps dans l'eau :
    # l'animal accélère en battant, puis glisse sur son erre
    voulu = choisir_l_effort(habitant)
    habitant['effort'] += (voulu - habitant['effort']) * (0.12 if voulu > habitant['effort'] else 0.02)
    if en_fuite:
        habitant['souffle'] = max(0.0, habitant['souffle'] - habitant['elan'] / IMAGES_DE_SOUFFLE[habitant['etage']])
    else:
        habitant['souffle'] = min(1.0, habitant['souffle'] + REPRISE_DU_SOUFFLE)
    visee = habitant['allure'] * (0.55 + 1.1 * habitant['effort']) + habitant['fuite'] * habitant['elan'] * (0.25 + 0.75 * habitant['souffle'])
    if habitant['etage'] == RARE:
        # Chaque compagnon qui l'encercle lui ôte un sixième de sa vitesse : à quatre, il ne va plus qu'au tiers
        visee *= max(0.33, 1 - escorte_autour(habitant) / 6)
    if habitant['pris']:
        visee = 0.0
    habitant['vitesse'] += (visee - habitant['vitesse']) * (0.08 if visee > habitant['vitesse'] else 0.015)
    habitant['x'] += math.cos(habitant['cap']) * habitant['vitesse']
    habitant['y'] += math.sin(habitant['cap']) * habitant['vitesse']
    if reste_sur_le_sol and not habitant['part']:
        habitant['x'] = borner(habitant['x'], 0, LARGEUR_SOL)
        habitant['y'] = borner(habitant['y'], 0, HAUTEUR_SOL)
    # La queue bat d'autant plus vite que l'animal force
    habitant['nage'] += habitant['battement'] * (0.5 + 2.2 * habitant['effort'])
    # Un animal attrapé reste en poussière jusqu'à disparaître
    habitant['eclat'] = 1.0 if habitant['pris'] else habitant['eclat'] * 0.94
    habitant['elan'] *= 0.98


def cap_il_y_a(habitant, images):
    recul = min(round(images), MEMOIRE - 1)
    return habitant['caps'][(habitant['instant'] - recul) % MEMOIRE]


def mesurer_la_posture(habitant):
    """Le corps suit le chemin de la tête : chaque partie garde le cap que la tête avait en y passant."""
    longueur = habitant['taille'] / 4 * 0.9
    traversee = longueur / max(habitant['vitesse'], 0.05)
    tour_milieu = habitant['cap'] - cap_il_y_a(habitant, traversee / 2)
    tour_queue = habitant['cap'] - cap_il_y_a(habitant, traversee)
    return borner(tour_milieu * 2, -1, 1), borner((tour_queue - tour_milieu) * 2, -1, 1)


# ---------- Ce que le shader lit ----------

def ranger_les_donnees(presences):
    DONNEES.fill(0)
    for rang, habitant in enumerate(habitants[:PLACES_FAUNE]):
        presence = presences[habitant['monde']] * habitant['vie']
        avant, arriere = mesurer_la_posture(habitant)
        # Le rayon du dessin vaut un huitième de la taille de la maquette, qui était en pixels d'un écran de 1280
        DONNEES[LIGNE_PLACE, rang] = (habitant['x'], habitant['y'], habitant['taille'] / 8, habitant['cap'])
        DONNEES[LIGNE_POSTURE, rang] = (habitant['nage'], min(habitant['eclat'], 1.0), avant, arriere)
        # Un compagnon se reconnaît à sa lumière plus vive et plus chaude que celle des animaux sauvages
        teinte = [valeur * 1.2 + 0.45 for valeur in habitant['teinte']] if habitant['maitre'] is not None else habitant['teinte']
        DONNEES[LIGNE_TEINTE, rang] = (*[valeur * presence for valeur in teinte], habitant['espece'])
        DONNEES[LIGNE_EFFORT, rang] = (habitant['effort'], 0, 0, 0)
    # Au mur, pas de repère : la silhouette de lumière en tient lieu
    for rang, visiteur in enumerate([] if MUR[0] else visiteurs[:PLACES_VISITEURS]):
        # Le troisième nombre vaut 1 quand la place est occupée
        DONNEES[LIGNE_VISITEUR, rang] = (visiteur['x'], visiteur['y'], 1, visiteur['repos'])
    for rang, onde in enumerate(ondes[:PLACES_ONDES]):
        DONNEES[LIGNE_ONDE, rang] = (onde['x'], onde['y'], onde['rayon'], onde['force'])
    for rang, fleur in enumerate(fleurs[:PLACES_FLEURS]):
        # Une trace pâlit avec le temps, de tout son éclat à un quart
        eclat_restant = 0.25 + 0.75 * fleur['duree'] / DUREE_D_UNE_TRACE if fleur.get('trace') else 1.0
        DONNEES[LIGNE_FLEUR, rang] = (fleur['x'], fleur['y'], fleur['rayon'], fleur['angle'])
        DONNEES[LIGNE_PETALES, rang] = (fleur['ouverture'], *[valeur * eclat_restant for valeur in fleur['teinte']])
    for rang, (premier, second, force) in enumerate(filets[:PLACES_FILETS]):
        DONNEES[LIGNE_FILET, rang] = (premier['x'], premier['y'], second['x'], second['y'])
        DONNEES[LIGNE_POSTURE, 55 + rang] = (force, 0, 0, 0)
    for rang, (monde, modele, x, y) in enumerate(places_du_bestiaire()):
        # Les silhouettes suivent les animaux vivants dans les mêmes lignes
        colonne = min(len(habitants), PLACES_FAUNE) + rang
        # Une espèce pas encore attrapée aujourd'hui reste une silhouette à peine visible
        eclat_de_la_silhouette = presences[monde] * (0.85 if modele['espece'] in bestiaire else 0.16)
        DONNEES[LIGNE_PLACE, colonne] = (x, y, RAYON_DU_BESTIAIRE, 0.0)
        DONNEES[LIGNE_POSTURE, colonne] = (etat['temps'] * 0.02, 0, 0, 0)
        DONNEES[LIGNE_TEINTE, colonne] = (*[valeur * eclat_de_la_silhouette for valeur in MONDES[monde]['vivant']], ESPECES.index(modele['espece']))


def compter_les_places():
    """Dit au shader combien de colonnes lire dans chaque ligne. Parcourir toutes les places à chaque pixel coûtait
    une centaine de lectures par pixel, pour une trentaine d'utiles."""
    faune = min(len(habitants), PLACES_FAUNE) + len(places_du_bestiaire())
    DONNEES[LIGNE_PLACE, COLONNE_DES_COMPTES] = (faune, min(len(fleurs), PLACES_FLEURS), 0 if MUR[0] else min(len(visiteurs), PLACES_VISITEURS), min(len(filets), PLACES_FILETS))
    DONNEES[LIGNE_POSTURE, COLONNE_DES_COMPTES] = (min(len(ondes), PLACES_ONDES), 0, 0, 0)


def onFrameStart(frame):
    tableau = op('sc_etat')
    MUR[0] = tableau.par.value4.eval() > 0.5
    COMPENSER[0] = tableau.par.value5.eval() > 0.5
    appliquer_les_regles()
    etat['temps'] += 1
    etat['presences'] = calculer_les_presences()
    if chasseur in visiteurs:
        visiteurs.remove(chasseur)
    suivre_les_personnes()
    if tableau.par.value3.eval() > 0.5:
        promener_le_chasseur_fictif()
        visiteurs.append(chasseur)
    mesurer_l_affluence(int(tableau.par.value2.eval()))
    tendre_les_filets()
    cultiver_le_jardin()
    mener_le_jeu()
    for rang, habitant in enumerate(list(habitants)):
        vivre(habitant, rang)
    ranger_les_donnees(etat['presences'])
    compter_les_places()
    tableau.par.value0 = etat['chaleur']
    tableau.par.value1 = len(visiteurs)
    op('sc_donnees').cook(force=True)
    return
