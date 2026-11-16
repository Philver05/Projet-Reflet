# Le meneur du vivant : à chaque image, il suit les personnes, mesure l'affluence, fait éclore les fleurs
# et fait vivre les animaux. Il range tout dans DONNEES, que vivant.glsl lit pour dessiner.
# Portage de la logique de 04_Documentation/simulations/lignes.html. Chargé par vivant_setup.py dans un Execute DAT.
#
# Le sol est mesuré en unités de 0 à 320 en largeur et de 0 à 180 en hauteur, comme la maquette.

import math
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
PLACES_FLEURS = 12
# La fleur entoure le repère de lumière de la personne, que plus rien ne cache
RAYON_FLEUR_MIN, RAYON_FLEUR_MAX = 34.0, 48.0
ATTENTE_AVANT_FLEUR = 45
PETALE_EAU, PETALE_LAVE = (1.0, 0.25, 0.55), (1.0, 0.75, 0.2)

# Faune
PLACES_FAUNE = 34
MEMOIRE = 300
# Les animaux fuient quiconque entre dans ce rayon, d'autant plus fort qu'il est près : on peut les pourchasser
DISTANCE_DE_FUITE = 115.0
# Part de la taille dessinée qu'un animal garde libre autour de lui
PLACE_GARDEE = 0.8
ESPECES = ('baleine', 'raie', 'poisson', 'salamandre', 'phenix', 'serpent', 'papillon')
MONDES = (
    {'vivant': (0.5, 1.1, 1.6), 'faune': (
        {'espece': 'baleine', 'nombre': 1, 'taille': 470, 'allure': 0.42, 'battement': 0.022},
        {'espece': 'raie', 'nombre': 2, 'taille': 230, 'allure': 0.5, 'battement': 0.035},
        {'espece': 'poisson', 'nombre': 9, 'taille': 56, 'allure': 0.85, 'battement': 0.22, 'gregaire': True})},
    {'vivant': (1.3, 0.55, 0.1), 'faune': (
        {'espece': 'phenix', 'nombre': 1, 'taille': 460, 'allure': 0.6, 'battement': 0.04},
        {'espece': 'salamandre', 'nombre': 2, 'taille': 320, 'allure': 0.5, 'battement': 0.06},
        {'espece': 'serpent', 'nombre': 1, 'taille': 400, 'allure': 0.55, 'battement': 0.06},
        {'espece': 'papillon', 'nombre': 8, 'taille': 74, 'allure': 0.75, 'battement': 0.3, 'gregaire': True})},
)

# Une ligne par sorte de donnée, une colonne par animal ou par fleur
LIGNE_PLACE, LIGNE_POSTURE, LIGNE_TEINTE, LIGNE_FLEUR, LIGNE_PETALES, LIGNE_EFFORT, LIGNE_VISITEUR = 0, 1, 2, 3, 4, 5, 6
PLACES_VISITEURS = 16
DONNEES = np.zeros((7, 64, 4), dtype=np.float32)

visiteurs = []
fleurs = []
habitants = []
etat = {'chaleur': 0.0, 'temps': 0}


# ---------- Suivi des personnes ----------

def lire_les_taches():
    """Renvoie le centre, en unités de sol, de chaque tache du masque assez grande pour être une personne."""
    masque = op('sv_petit').numpyArray()[..., 0]
    hauteur, largeur = masque.shape
    nombre, _, mesures, centres = cv2.connectedComponentsWithStats((masque > 0.5).astype(np.uint8), connectivity=8)
    return [(centres[i][0] / largeur * LARGEUR_SOL, centres[i][1] / hauteur * HAUTEUR_SOL)
            for i in range(1, nombre) if mesures[i, cv2.CC_STAT_AREA] >= SURFACE_MIN]


def suivre_les_personnes():
    """Rattache chaque tache à la personne la plus proche de l'image d'avant, pour lui garder son identité."""
    taches = lire_les_taches()
    for visiteur in visiteurs:
        visiteur['vu'] = False
    for x, y in taches:
        libres = [v for v in visiteurs if not v['vu']]
        proche = min(libres, key=lambda v: math.hypot(v['x'] - x, v['y'] - y), default=None)
        if proche is None or math.hypot(proche['x'] - x, proche['y'] - y) > SAUT_MAX:
            visiteurs.append({'x': x, 'y': y, 'vx': 0.0, 'vy': 0.0, 'repos': 0, 'absence': 0, 'vu': True, 'ancre': (x, y)})
            continue
        ancien_x, ancien_y = proche['x'], proche['y']
        proche['x'] += (x - proche['x']) * 0.35
        proche['y'] += (y - proche['y']) * 0.35
        proche['vx'] += (proche['x'] - ancien_x - proche['vx']) * 0.2
        proche['vy'] += (proche['y'] - ancien_y - proche['vy']) * 0.2
        proche['vu'] = True
    for visiteur in visiteurs:
        visiteur['absence'] = 0 if visiteur['vu'] else visiteur['absence'] + 1
        compter_le_repos(visiteur)
    visiteurs[:] = [v for v in visiteurs if v['absence'] <= IMAGES_AVANT_OUBLI]


def compter_le_repos(visiteur):
    """Compte les images passées près de l'ancre. S'en éloigner déplace l'ancre et remet le compte à zéro."""
    if math.hypot(visiteur['x'] - visiteur['ancre'][0], visiteur['y'] - visiteur['ancre'][1]) > RAYON_D_ARRET:
        visiteur['ancre'] = (visiteur['x'], visiteur['y'])
        visiteur['repos'] = 0
    else:
        visiteur['repos'] += 1


chasseur = {'x': 160.0, 'y': 90.0, 'vx': 0.0, 'vy': 0.0, 'repos': 0, 'absence': 0, 'vu': True, 'ancre': (160.0, 90.0)}


def promener_le_chasseur_fictif():
    """Un visiteur fictif qui parcourt le sol, pour essayer la fuite des animaux sans personne sous la Kinect."""
    temps = etat['temps']
    x = LARGEUR_SOL * (0.5 + 0.4 * math.sin(temps * 0.011))
    y = HAUTEUR_SOL * (0.5 + 0.38 * math.sin(temps * 0.017 + 1.0))
    chasseur['vx'], chasseur['vy'] = x - chasseur['x'], y - chasseur['y']
    chasseur['x'], chasseur['y'] = x, y
    compter_le_repos(chasseur)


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
    fleurs.append({'x': visiteur['x'], 'y': visiteur['y'], 'ouverture': 0.0, 'tenue': True, 'hote': visiteur,
                   'angle': random.random() * 6.28, 'teinte': teinte,
                   'rayon': RAYON_FLEUR_MIN + random.random() * (RAYON_FLEUR_MAX - RAYON_FLEUR_MIN)})


def cultiver_le_jardin():
    for visiteur in visiteurs:
        deja_fleuri = any(fleur['tenue'] and fleur['hote'] is visiteur for fleur in fleurs)
        if visiteur['repos'] > ATTENTE_AVANT_FLEUR and not deja_fleuri and len(fleurs) < PLACES_FLEURS:
            faire_pousser(visiteur)
    for fleur in fleurs:
        if fleur['hote'] not in visiteurs or fleur['hote']['repos'] == 0:
            fleur['tenue'] = False
        fleur['ouverture'] = min(1.0, fleur['ouverture'] + 1 / 110) if fleur['tenue'] else fleur['ouverture'] - 1 / 70
        fleur['angle'] += 0.002
    fleurs[:] = [fleur for fleur in fleurs if fleur['ouverture'] > 0]


# ---------- Faune : plusieurs espèces par monde ----------

def peupler():
    habitants.clear()
    for monde, description in enumerate(MONDES):
        for modele in description['faune']:
            meneur = None
            for _ in range(modele['nombre']):
                cap = random.random() * 6.28
                habitant = {
                    'espece': ESPECES.index(modele['espece']), 'monde': monde, 'teinte': description['vivant'], 'meneur': meneur,
                    'x': 40 + random.random() * (LARGEUR_SOL - 80), 'y': 30 + random.random() * (HAUTEUR_SOL - 60),
                    'cap': cap, 'virage': 0.0, 'nage': random.random() * 6.28, 'eclat': 0.0, 'elan': 0.0, 'effort': 0.5, 'vitesse': 0.0,
                    'humeur': [random.random() * 6.28 for _ in range(4)],
                    'caps': [cap] * MEMOIRE, 'instant': 0,
                    'taille': modele['taille'] * (0.8 + random.random() * 0.4),
                    'allure': modele['allure'] * (0.85 + random.random() * 0.3), 'battement': modele['battement']}
                if modele.get('gregaire') and meneur is None:
                    meneur = habitant
                habitants.append(habitant)


def ecart_vers(habitant, angle_vise):
    return math.atan2(math.sin(angle_vise - habitant['cap']), math.cos(angle_vise - habitant['cap']))


def reagir_aux_visiteurs(habitant):
    """Fuit quiconque approche, immobile ou non, en prenant de l'élan. Éclate si on lui fonce dessus."""
    consigne = 0.0
    rayon_corps = max(9.0, habitant['taille'] * 0.04)
    for visiteur in visiteurs:
        dx, dy = habitant['x'] - visiteur['x'], habitant['y'] - visiteur['y']
        distance = math.hypot(dx, dy)
        if not est_immobile(visiteur) and distance < rayon_corps:
            habitant['eclat'] = 1.0
        if distance < DISTANCE_DE_FUITE:
            urgence = 1 - distance / DISTANCE_DE_FUITE
            consigne += ecart_vers(habitant, math.atan2(dy, dx)) * 0.12 * urgence
            habitant['elan'] = max(habitant['elan'], urgence)
    return consigne


def rayon_de(habitant):
    return habitant['taille'] / 8 * PLACE_GARDEE


def eviter_les_autres(habitant):
    """Chacun garde sa place : deux animaux du même monde ne se chevauchent pas."""
    consigne = 0.0
    for autre in habitants:
        if autre is habitant or autre['monde'] != habitant['monde']:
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


def rentrer_par_l_autre_bord(habitant):
    """Un animal qui sort du sol en fuyant revient par le bord opposé : on peut le chasser hors du sol."""
    rayon = habitant['taille'] / 8
    if habitant['x'] < -rayon:
        habitant['x'] = LARGEUR_SOL + rayon
    elif habitant['x'] > LARGEUR_SOL + rayon:
        habitant['x'] = -rayon
    if habitant['y'] < -rayon:
        habitant['y'] = HAUTEUR_SOL + rayon
    elif habitant['y'] > HAUTEUR_SOL + rayon:
        habitant['y'] = -rayon


def vivre(habitant, rang):
    marge = min(45.0, 12 + habitant['taille'] * 0.07)
    consigne = flaner(habitant) + reagir_aux_visiteurs(habitant) + suivre_le_groupe(habitant) + eviter_les_autres(habitant)
    dehors = (habitant['x'] < marge or habitant['x'] > LARGEUR_SOL - marge
              or habitant['y'] < marge or habitant['y'] > HAUTEUR_SOL - marge)
    en_fuite = habitant['elan'] > 0.15
    if dehors and not en_fuite:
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
    visee = habitant['allure'] * (0.55 + 1.1 * habitant['effort'] + 3.4 * habitant['elan'])
    habitant['vitesse'] += (visee - habitant['vitesse']) * (0.08 if visee > habitant['vitesse'] else 0.015)
    habitant['x'] += math.cos(habitant['cap']) * habitant['vitesse']
    habitant['y'] += math.sin(habitant['cap']) * habitant['vitesse']
    rentrer_par_l_autre_bord(habitant)
    # La queue bat d'autant plus vite que l'animal force
    habitant['nage'] += habitant['battement'] * (0.5 + 2.2 * habitant['effort'])
    habitant['eclat'] *= 0.94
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
        presence = presences[habitant['monde']]
        avant, arriere = mesurer_la_posture(habitant)
        # Le rayon du dessin vaut un huitième de la taille de la maquette, qui était en pixels d'un écran de 1280
        DONNEES[LIGNE_PLACE, rang] = (habitant['x'], habitant['y'], habitant['taille'] / 8, habitant['cap'])
        DONNEES[LIGNE_POSTURE, rang] = (habitant['nage'], min(habitant['eclat'], 1.0), avant, arriere)
        DONNEES[LIGNE_TEINTE, rang] = (*[valeur * presence for valeur in habitant['teinte']], habitant['espece'])
        DONNEES[LIGNE_EFFORT, rang] = (habitant['effort'], 0, 0, 0)
    for rang, visiteur in enumerate(visiteurs[:PLACES_VISITEURS]):
        # Le troisième nombre vaut 1 quand la place est occupée
        DONNEES[LIGNE_VISITEUR, rang] = (visiteur['x'], visiteur['y'], 1, visiteur['repos'])
    for rang, fleur in enumerate(fleurs[:PLACES_FLEURS]):
        DONNEES[LIGNE_FLEUR, rang] = (fleur['x'], fleur['y'], fleur['rayon'], fleur['angle'])
        DONNEES[LIGNE_PETALES, rang] = (fleur['ouverture'], *fleur['teinte'])


def onFrameStart(frame):
    tableau = op('sc_etat')
    etat['temps'] += 1
    if not habitants:
        peupler()
    if chasseur in visiteurs:
        visiteurs.remove(chasseur)
    suivre_les_personnes()
    if tableau.par.value3.eval() > 0.5:
        promener_le_chasseur_fictif()
        visiteurs.append(chasseur)
    mesurer_l_affluence(int(tableau.par.value2.eval()))
    cultiver_le_jardin()
    for rang, habitant in enumerate(habitants):
        vivre(habitant, rang)
    ranger_les_donnees(calculer_les_presences())
    tableau.par.value0 = etat['chaleur']
    tableau.par.value1 = len(visiteurs)
    op('sc_donnees').cook(force=True)
    return
