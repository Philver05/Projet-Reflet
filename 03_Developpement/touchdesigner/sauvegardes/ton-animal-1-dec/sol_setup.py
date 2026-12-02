"""Aligne la projection au sol sur ce que voit la Kinect, en marchant sur quatre points de lumière.

Un point blanc s'allume au sol. Une seule personne va se placer dessus et ne bouge plus : une note sonne,
le point suivant s'allume. Après le quatrième, le script calcule où tombe l'image dans la vue de la Kinect,
l'écrit dans calibrage_sol.json (relu par kinect_setup.py) et corrige kn_cadre tout de suite.

exec(open(project.folder + '/sol_setup.py', encoding='utf-8').read())

Pour abandonner : op('/project1/cal_meneur').destroy() puis relancer projecteur_setup.py
"""

# Les quatre points, en part de l'image projetée (0,0 = en bas à gauche)
POINTS = globals().get('POINTS', ((0.2, 0.25), (0.8, 0.25), (0.8, 0.75), (0.2, 0.75)))
SORTIE_APRES = globals().get('SORTIE_APRES', 'sc_scene' if op('/project1/sc_scene') is not None else 'lg_finale')
# Images d'immobilité avant de relever un point (180 = 3 s). À 100, une pause en chemin était prise pour un point
IMAGES_DE_REPOS = globals().get('IMAGES_DE_REPOS', 180)

reseau = op('/project1')
for nom in ('cal_meneur', 'cal_vue', 'cal_vue_code'):
    if reseau.op(nom) is not None:
        reseau.op(nom).destroy()

code = reseau.create(textDAT, 'cal_vue_code')
vue = reseau.create(glslTOP, 'cal_vue')
vue.par.pixeldat = code.path
vue.par.outputresolution = 'useinput'
vue.inputConnectors[0].connect(reseau.op('lg_finale'))
reseau.op('window1').par.winop = vue.path

meneur = reseau.create(executeDAT, 'cal_meneur')
meneur.text = f'''import json
import cv2
import numpy as np

POINTS = {tuple(POINTS)!r}
SORTIE_APRES = {SORTIE_APRES!r}
ETAT = {{'rang': -1, 'releves': [], 'ancre': None, 'repos': 0}}
IMAGES_DE_REPOS = {IMAGES_DE_REPOS}
SURFACE_MIN = 1500


def montrer(rang):
    x, y = POINTS[rang]
    op('cal_vue_code').text = """out vec4 fragColor;
void main()
{{
    vec2 uv = vUV.st;
    vec3 fond = texture(sTD2DInputs[0], uv).rgb * 0.25;
    float d = length((uv - vec2(%f, %f)) * vec2(16.0 / 9.0, 1.0));
    float point = smoothstep(0.075, 0.065, d) + 0.6 * smoothstep(0.012, 0.0, abs(d - 0.11));
    fragColor = TDOutputSwizzle(vec4(fond + vec3(point), 1.0));
}}
""" % (x, y)


def ou_est_la_personne():
    masque = (op('kn_masque').numpyArray(delayed=True)[..., 0] > 0.5).astype(np.uint8)
    nombre, _, mesures, centres = cv2.connectedComponentsWithStats(masque)
    if nombre < 2:
        return None
    plus_grande = 1 + int(np.argmax(mesures[1:, cv2.CC_STAT_AREA]))
    if mesures[plus_grande, cv2.CC_STAT_AREA] < SURFACE_MIN:
        return None
    hauteur, largeur = masque.shape
    return float(centres[plus_grande][0] / largeur), float(centres[plus_grande][1] / hauteur)


def conclure():
    image = np.array([[x, y, 1.0] for x, y in POINTS])
    kinect = np.array(ETAT['releves'])
    matrice, _, _, _ = np.linalg.lstsq(image, kinect, rcond=None)
    erreur = float(np.abs(image @ matrice - kinect).max())
    resultat = {{'matrice': matrice.T.tolist(), 'releves': ETAT['releves'], 'erreur': erreur}}
    with open(project.folder + '/calibrage_sol.json', 'w') as fichier:
        json.dump(resultat, fichier, indent=1)
    (a, b, c), (d, e, f) = matrice.T.tolist()
    op('kn_cadre_code').text = """out vec4 fragColor;
void main()
{{
    vec2 uv = vec2(%f * vUV.s + %f * vUV.t + %f, %f * vUV.s + %f * vUV.t + %f);
    float dedans = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
    fragColor = TDOutputSwizzle(vec4(vec3(texture(sTD2DInputs[0], uv).r * dedans), 1.0));
}}
""" % (a, b, c, d, e, f)
    op('window1').par.winop = op(SORTIE_APRES).path
    print('Calibrage fini. Relevés :', ETAT['releves'], '| écart maximal :', round(erreur, 4))
    run("op('/project1/cal_meneur').destroy(); op('/project1/cal_vue').destroy(); op('/project1/cal_vue_code').destroy()", delayFrames=5)


def onFrameStart(frame):
    if ETAT['rang'] < 0:
        ETAT['rang'] = 0
        montrer(0)
        return
    if ETAT['rang'] >= len(POINTS) or frame % 3:
        return
    place = ou_est_la_personne()
    if place is None:
        ETAT['ancre'], ETAT['repos'] = None, 0
        return
    ancre = ETAT['ancre']
    if ancre is None or abs(place[0] - ancre[0]) + abs(place[1] - ancre[1]) > 0.03:
        ETAT['ancre'], ETAT['repos'] = place, 0
        return
    ETAT['repos'] += 3
    deja = ETAT['releves'][-1] if ETAT['releves'] else None
    assez_loin = deja is None or abs(place[0] - deja[0]) + abs(place[1] - deja[1]) > 0.08
    if ETAT['repos'] >= IMAGES_DE_REPOS and assez_loin:
        ETAT['releves'].append(list(place))
        ETAT['rang'] += 1
        ETAT['ancre'], ETAT['repos'] = None, 0
        son = op('son_note_eau_%d' % min(ETAT['rang'], 4))
        if son is not None:
            son.par.cuepulse.pulse()
        print('Point', ETAT['rang'], 'relevé :', [round(v, 3) for v in place])
        if ETAT['rang'] >= len(POINTS):
            conclure()
        else:
            montrer(ETAT['rang'])
    return
'''
meneur.par.framestart = True
meneur.par.active = True
print('Calibrage du sol lancé : aller sur le point blanc et ne plus bouger, quatre fois de suite.')
