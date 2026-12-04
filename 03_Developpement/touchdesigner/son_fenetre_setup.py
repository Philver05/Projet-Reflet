"""Le son de « La fenêtre », version aquarium (préfixe sfe_) : doux, feutré, chaque son répond au visiteur.

Sons : ambiances par 03_Developpement/son/fabriquer_ambiances_aquarium.py, sons courts tirés de la banque d'earshot
(gouttes, bulles, scintillements en ré). À lancer après son_setup.py et fenetre_essai.py :

exec(open(project.folder + '/son_fenetre_setup.py', encoding='utf-8').read())

- fond_aquarium et fond_lave : boucles mélangées par la chaleur de l'aquarium. Les fonds du jeu des animaux se taisent.
- Une ambiance par décor (fabriquer_ambiances_decors.py) : fond_lagon, fond_abysses, fond_banquise, fond_aurore,
  fond_nuit. Elles se fondent l'une dans l'autre pendant le passage d'un décor au suivant (fe_sons règle les volumes).
  Retour de Philippe le 4 déc. : « le son est le même partout, blouk, blouk, blouk ». Les petites bulles de la
  sculpture, enfin audibles depuis la réparation de jouer(), sonnaient sans arrêt et dans tous les décors : elles
  sont maintenant rares, plus douces, et ne jouent que dans l'aquarium.
- geste_0 / geste_1 : un frôlement d'eau feutré quand le mouvement s'élance (un grand geste), pas en continu.
- bulle_0 à bulle_5 : les petites bulles qui s'échappent de la sculpture, rares au repos, plus fréquentes en bougeant.
- eclat_0 à eclat_2 : une bulle percée par le visiteur (fe_bulles_meneur), une note de la gamme.
- Chaque décor a le son de ses bulles, sur les mêmes trois notes (ré, fa dièse, la) : perle_ (lagon, kalimba),
  meduse_ (abysses, goutte grave), flocon_ (banquise, glockenspiel), voile_ (aurore, célesta), planete_ (nuit
  étoilée, cloche longue). Dans la lave et dans l'aquarium : eclat_.
- Dans une série (bulles percées coup sur coup), les notes montent : ré, fa dièse, la, puis ré et fa dièse à
  l'octave (le même fichier lu deux fois plus vite). serie_0 : l'arpège de la cinquième bulle.
- supernova_0 : la montée de quatre secondes avant la supernova qui clôt le décor final ; final_0 rejoue à l'explosion.
- final_0 et final_1 : l'ouverture du décor final (une montée puis un grand coup, et un scintillement long).
- dore_0 : une bulle dorée percée, le décor change. choc_0 : l'onde de choc d'un clap (clap_setup.py).
- apparition, dissolution, bascule_lave, bascule_eau : entrée, départ, changement d'état de l'aquarium.
Volume : op('/project1/son_volume').par.value0 ; couper : op('/project1/son_sortie').par.active = False
"""

import glob
import os

reseau = op('/project1')
DOSSIER = os.path.normpath(project.folder + '/../son/sons/fenetre')
VOLUMES = {'fond': 0.6, 'geste': 0.35, 'bulle': 0.14, 'eclat': 0.5, 'apparition': 0.35, 'dissolution': 0.35, 'bascule': 0.4,
           'dore': 0.4, 'choc': 0.5, 'perle': 0.45, 'meduse': 0.6, 'flocon': 0.5, 'voile': 0.45, 'planete': 0.45,
           'final': 0.6, 'serie': 0.5, 'supernova': 0.45}
fichiers = sorted(glob.glob(DOSSIER + '/*.wav'))
if not fichiers:
    raise RuntimeError('Aucun son dans ' + DOSSIER + ' : lancer fabriquer_ambiances_aquarium.py avant')
if reseau.op('son_melange') is None or reseau.op('fe_reglages') is None:
    raise RuntimeError('Lancer son_setup.py et fenetre_essai.py avant')
if 'mouvement' not in [c.name for c in reseau.op('fe_reglages').chans()]:
    raise RuntimeError('Relancer fenetre_essai.py : le canal mouvement manque dans fe_reglages')

for ancien in [n.name for n in reseau.children if n.name.startswith('sfe_') or n.name == 'fe_sons']:
    if reseau.op(ancien) is not None:
        reseau.op(ancien).destroy()

lecteurs = []
for rang, fichier in enumerate(fichiers):
    nom = os.path.basename(fichier)[:-4]
    lecteur = reseau.create(audiofileinCHOP, 'sfe_' + nom)
    lecteur.par.file = fichier
    lecteur.par.volume = VOLUMES[nom.split('_')[0]]
    boucle = nom.startswith('fond')
    lecteur.par.repeat = 'on' if boucle else 'off'
    lecteur.par.play = True
    lecteur.nodeX, lecteur.nodeY = -1600 + 150 * (rang % 8), -1300 - 110 * (rang // 8)
    lecteurs.append(lecteur)
    if not boucle:
        # Un son d'événement reste muet tant qu'on ne le relance pas depuis son début
        lecteur.par.cuepoint = 1.0
        lecteur.par.cuepulse.pulse()

chaleur = "op('/project1/fe_reglages')['chaleur']"
# Les ambiances des décors partent muettes : fe_sons règle leur volume à chaque image, selon le décor et la chaleur
for lecteur in lecteurs:
    if lecteur.name.startswith('sfe_fond_') and lecteur.name not in ('sfe_fond_aquarium', 'sfe_fond_lave'):
        lecteur.par.volume = 0
reseau.op('sfe_fond_lave').par.volume.expr = f"{VOLUMES['fond']} * ({chaleur}) ** 0.5"
# Les fonds du jeu des animaux (mer, éruption) se taisent : ils sonnaient trop « mer » pour un aquarium
for nom in ('son_fond_eau', 'son_fond_lave'):
    if reseau.op(nom) is not None:
        reseau.op(nom).par.volume.expr = ''
        reseau.op(nom).par.volume = 0

melange = reseau.create(mathCHOP, 'sfe_melange')
for rang, lecteur in enumerate(lecteurs):
    melange.inputConnectors[rang].connect(lecteur)
melange.par.chopop = 'add'
general = reseau.op('son_melange')
general.inputConnectors[len(general.inputs)].connect(melange)
reseau.op('son_sortie').par.active = True
# Le son part dans le projecteur s'il est branché (sinon la sortie par défaut du Mac). TouchDesigner ne voit un
# projecteur branché qu'après avoir été rouvert : le brancher AVANT d'ouvrir TouchDesigner (hall, 2 déc.)
sortie = reseau.op('son_sortie')
for identifiant, libelle in zip(sortie.par.device.menuNames, sortie.par.device.menuLabels):
    if any(mot in libelle.lower() for mot in ('benq', 'optoma', 'viewsonic', 'epson', 'projector', 'pj')):
        sortie.par.device = identifiant
        print('Son envoyé au projecteur :', libelle)
        break

sons = reseau.create(executeDAT, 'fe_sons')
sons.text = '''import math
import random

ETAT = {'present': False, 'absent': 999, 'vu': 0, 'chaud': False, 'avant': None, 'aire': 0.0, 'mouvement': 0.0,
        'elan': False, 'repos_geste': 0, 'note': 0, 'finals': None}
# L'ambiance de chaque décor, dans l'ordre de AMBIANCES (fe_bulles_meneur), puis la nuit étoilée
FONDS = ('fond_aquarium', 'fond_lagon', 'fond_abysses', 'fond_banquise', 'fond_aurore', 'fond_nuit')
VOLUME_DES_FONDS = %s
# Le son d'une bulle percée, selon le décor (même ordre que AMBIANCES dans fe_bulles_meneur, puis la nuit étoilée)
SONS_DES_BULLES = ('eclat', 'perle', 'meduse', 'flocon', 'voile', 'planete')


def jouer(nom, vitesse=1.0):
    lecteur = op('sfe_' + nom)
    if lecteur is not None:
        lecteur.par.speed = vitesse
        # Le point de reprise revient au début : il avait été mis à une seconde pour que le son reste muet à la
        # création, et tous les sons de moins d'une seconde restaient muets ensuite (trouvé le 4 déc.)
        lecteur.par.cuepoint = 0
        lecteur.par.cuepulse.pulse()


def onFrameStart(frame):
    r = op('fe_reglages')
    vu = r['vu'].eval() > 0.5
    chaleur = r['chaleur'].eval()
    # La vitesse du mouvement : le déplacement de la tête et le changement de forme du corps (un bras qui bouge)
    oeil = (r['oeil_x'].eval(), r['oeil_y'].eval(), r['oeil_z'].eval())
    vitesse = 0.0 if ETAT['avant'] is None else math.dist(oeil, ETAT['avant']) * 60
    ETAT['avant'] = oeil
    aire = float(op('fe_suivi').module.DEBOUT[..., 0].mean())
    forme = abs(aire - ETAT['aire']) * 250
    ETAT['aire'] += (aire - ETAT['aire']) * 0.3
    # Moins sensible qu'avant : un geste modéré reste calme, seuls les grands gestes comptent
    voulu = min(1.0, max(0.0, vitesse * 0.5 + forme - 0.1)) if vu else 0.0
    ETAT['mouvement'] += (voulu - ETAT['mouvement']) * (0.12 if voulu > ETAT['mouvement'] else 0.04)
    op('fe_suivi').module.ecrire('mouvement', ETAT['mouvement'])
    # Un frôlement d'eau quand le mouvement s'élance, au plus toutes les secondes
    ETAT['repos_geste'] = max(0, ETAT['repos_geste'] - 1)
    if ETAT['mouvement'] > 0.55 and not ETAT['elan'] and ETAT['repos_geste'] == 0:
        ETAT['elan'], ETAT['repos_geste'] = True, 60
        jouer('geste_' + str(random.randrange(2)))
    elif ETAT['mouvement'] < 0.3:
        ETAT['elan'] = False
    # Entrée et sortie : il faut être vu (ou perdu) un moment, sinon une perte d'une image ferait un son
    ETAT['vu'] = ETAT['vu'] + 1 if vu else 0
    ETAT['absent'] = 0 if vu else ETAT['absent'] + 1
    if not ETAT['present'] and ETAT['vu'] > 20:
        ETAT['present'] = True
        jouer('apparition')
    if ETAT['present'] and ETAT['absent'] > 90:
        ETAT['present'] = False
        jouer('dissolution')
    # L'ambiance du décor : chacune se fond dans la suivante pendant le passage, et la lave les couvre toutes
    decors = op('fe_bulles_meneur').module.ETAT
    for rang, nom in enumerate(FONDS):
        poids = (1.0 - decors['passage'] if decors['depuis'] == rang else 0.0) + (decors['passage'] if decors['vers'] == rang else 0.0)
        op('sfe_' + nom).par.volume = VOLUME_DES_FONDS * min(1.0, poids) ** 0.5 * (1.0 - chaleur) ** 0.5
    # Les petites bulles de la sculpture : seulement dans l'aquarium, rares, un peu plus fréquentes en bougeant
    dans_l_aquarium = decors['vers'] == 0 and chaleur < 0.5
    if ETAT['present'] and dans_l_aquarium and random.random() < 0.002 + 0.006 * ETAT['mouvement']:
        jouer('bulle_' + str(random.randrange(6)))
    # Les bulles percées : une note de la gamme chacune, qui monte d'une bulle à la suivante
    crevees = op('fe_bulles_meneur').module.CREVEES
    decor = op('fe_bulles_meneur').module.ETAT['vers']
    son_de_bulle = 'eclat' if chaleur > 0.5 else SONS_DES_BULLES[decor]
    while crevees:
        percee = crevees.pop()
        # Une bulle percée à la main porte son rang dans la série : les rangs 3 et 4 sonnent à l'octave
        rang = percee[2] if len(percee) > 2 else ETAT['note'] % 3
        jouer(son_de_bulle + '_' + str(rang % 3), 2.0 if rang >= 3 else 1.0)
        ETAT['note'] += 1
    series = op('fe_bulles_meneur').module.SERIES
    while series:
        series.pop()
        jouer('serie_0')
    # L'ouverture du décor final : une montée, un grand coup et un long scintillement
    finals = op('fe_bulles_meneur').module.ETAT['finals']
    if ETAT['finals'] is not None and finals > ETAT['finals']:
        jouer('final_0')
        jouer('final_1')
    ETAT['finals'] = finals
    # La fin du décor final : la montée part quatre secondes avant la supernova, le grand coup tombe dessus
    reste = op('fe_bulles_meneur').module.ETAT['final']
    if reste == 240:
        jouer('supernova_0')
    elif reste == 36:
        jouer('final_0')
    # La bulle dorée percée (un scintillement) et l'onde de choc d'un clap (un coup sourd)
    module = op('fe_bulles_meneur').module
    while module.DOREES:
        module.DOREES.pop()
        jouer('dore_0')
    while module.CHOCS:
        module.CHOCS.pop()
        jouer('choc_0')
    # La bascule : vers la lave quand la chaleur passe le milieu en montant, vers l'eau en descendant
    if not ETAT['chaud'] and chaleur > 0.55:
        ETAT['chaud'] = True
        jouer('bascule_lave')
    elif ETAT['chaud'] and chaleur < 0.45:
        ETAT['chaud'] = False
        jouer('bascule_eau')
    return
'''
sons.text = sons.text.replace('VOLUME_DES_FONDS = %s', 'VOLUME_DES_FONDS = ' + str(VOLUMES['fond']))
sons.par.framestart = True
sons.par.active = True
print(len(lecteurs), 'sons de la fenêtre branchés, sortie :', reseau.op('son_sortie').par.active.eval())
