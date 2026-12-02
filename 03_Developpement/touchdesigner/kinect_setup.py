"""Présence des personnes par la Kinect v2 (plugin FreenectTD, dossier Plugins/ à côté du projet).

La Kinect mesure une distance par pixel, en infrarouge : elle ne voit pas la projection et garde les personnes immobiles.
Le décor vide est mémorisé une fois. Est une personne tout ce qui est nettement plus près que ce décor.
Le masque obtenu remplace l'entrée de null1, que lignes_setup.py lit.

Personne ne doit être dans le champ pendant les 10 secondes qui suivent le lancement :

exec(open(project.folder + '/kinect_setup.py', encoding='utf-8').read())

Pour mémoriser le décor de nouveau (Kinect déplacée) : relancer le script.
"""

import td

# 'sol' : Kinect au plafond. 'mur' : Kinect face au public, l'image est retournée comme dans un miroir
MODE = globals().get('MODE') or op('/project1').fetch('mode', 'sol')
DISTANCE_MIN_MM = globals().get('DISTANCE_MIN_MM', 500)
# Face au public, on ne garde que ceux qui sont à moins de 3,5 m : les passants du fond ne jouent pas
DISTANCE_MAX_MM = globals().get('DISTANCE_MAX_MM', 3500 if MODE == 'mur' else 4500)
# Écart avec le décor à partir duquel on compte une présence, en part de la plage de distance (0.04 = 16 cm)
ECART_MIN = globals().get('ECART_MIN', 0.04)
LISSAGE = globals().get('LISSAGE', 5)
MIROIR = globals().get('MIROIR', MODE == 'mur')
# En dessous de cette distance de la Kinect, on n'est pas vu : trop près, la silhouette devient géante. 0 = pas de limite
DISTANCE_DE_JEU_MIN_MM = globals().get('DISTANCE_DE_JEU_MIN_MM', 2000 if MODE == 'mur' else 0)
# Fond sans mesure tenu pour très loin. De face : le fond de salle est hors de portée. Au sol : un sol noir
# (hall du cégep, 1er déc.) absorbe l'infrarouge et n'a pas de mesure, une personne dessus ne serait pas vue.
# True = très loin (1). Un nombre = distance du sol en part de DISTANCE_MAX_MM (0.75 au hall) : le sol qui clignote
# entre mesuré et non mesuré ne compte alors pas comme une présence
DECOR_LOIN = globals().get('DECOR_LOIN', MODE == 'mur')
DISTANCE_DU_FOND = 1.0 if DECOR_LOIN is True else float(DECOR_LOIN or 0)
IMAGES_AVANT_ALLUMAGE = 120
# Hauteur de la bande de 512 pixels de large gardée pour une projection en 16:9
CADRE_H = 288
# La Kinect met quelques secondes à livrer sa première image après l'allumage
IMAGES_AVANT_DECOR = 600

reseau = op('/project1')
manquants = []


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


def regler(noeud, nom, valeur):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    try:
        par.val = valeur
    except Exception:
        manquants.append(f'{noeud.name}.{nom}={valeur}')


def creer_shader(nom, texte, entrees):
    code = reseau.op(nom + '_code') or reseau.create(textDAT, nom + '_code')
    code.text = texte
    noeud = recreer(nom, glslTOP)
    regler(noeud, 'pixeldat', code.path)
    regler(noeud, 'outputresolution', 'useinput')
    regler(noeud, 'format', 'rgba8fixed')
    for i, entree in enumerate(entrees):
        noeud.inputConnectors[i].connect(entree)
    return noeud


def creer_execute(nom, texte):
    noeud = recreer(nom, executeDAT)
    noeud.text = texte
    regler(noeud, 'framestart', True)
    regler(noeud, 'active', True)
    return noeud


if not hasattr(td, 'FreenectTOP'):
    raise RuntimeError('Plugin FreenectTOP absent : le dossier Plugins/ doit être à côté du projet au démarrage')
if reseau.op('null1') is None:
    raise RuntimeError('null1 introuvable : lancer mac_setup.py avant')

# 1. La Kinect. Le plugin ne cherche l'appareil que s'il est éteint puis rallumé une fois le nœud en place
kinect = reseau.op('kn_kinect') or reseau.create(td.FreenectTOP, 'kn_kinect')
regler(kinect, 'Enabledepth', True)
regler(kinect, 'Manualdepththresh', True)
regler(kinect, 'Depththreshmin', DISTANCE_MIN_MM)
regler(kinect, 'Depththreshmax', DISTANCE_MAX_MM)
deja_en_marche = kinect.par.Active.eval() and reseau.op('kn_profondeur') is not None and reseau.op('kn_profondeur').width > 200
if not deja_en_marche:
    regler(kinect, 'Active', False)
    run("op('/project1/kn_kinect').par.Active = True", delayFrames=IMAGES_AVANT_ALLUMAGE)

# Le nœud ne lit l'appareil que lorsqu'il calcule : on le force à chaque image
# La Kinect livre 30 images par seconde : la lire une image sur deux suffit et soulage le processeur
reveil = creer_execute('kn_reveil', '''PASSAGES = [0]


def onFrameStart(frame):
    PASSAGES[0] += 1
    if PASSAGES[0] % 2 == 0:
        op('kn_kinect').cook(force=True)
    return
''')

# 2. La profondeur est la deuxième image du nœud. 0 = distance inconnue, 1 = DISTANCE_MAX_MM
profondeur = recreer('kn_profondeur', renderselectTOP)
regler(profondeur, 'top', kinect.name)
regler(profondeur, 'colorbufindex', 1)

# 3. Le décor vide : une image gardée en mémoire, figée après IMAGES_AVANT_DECOR
decor = recreer('kn_decor', cacheTOP)
decor.inputConnectors[0].connect(profondeur)
regler(decor, 'cachesize', 1)
regler(decor, 'active', True)
run("decor = op('/project1/kn_decor'); decor.par.active = False; "
    "part = float((decor.numpyArray()[..., 0] > 0.01).mean()); "
    "print('Décor mémorisé, mesuré sur', round(part * 100), '% de l image.' if part > 0.2 else '% de l image : TROP PEU, relancer le script.')",
    delayFrames=IMAGES_AVANT_DECOR)

# 3 bis. Le fond qui se corrige tout seul. Si quelqu'un se trouvait dans le champ pendant la mémorisation, il est
# resté dans le décor : là où il se tenait, plus personne ne serait vu. Dès qu'un point se révèle plus loin que le
# décor (la personne est partie), le fond recule jusqu'à lui. Rouge : le fond. Vert : 1 une fois le fond mis en place.
# Bleu : depuis combien de temps le point n'a plus de mesure (deux secondes de suite : il n'y a rien, le fond est loin)
fond_retour = recreer('kn_fond_retour', feedbackTOP)
fond_retour.inputConnectors[0].connect(decor)
fond_code = reseau.op('kn_fond_code') or reseau.create(textDAT, 'kn_fond_code')
fond_code.text = '''out vec4 fragColor;
void main()
{
    float ici = texture(sTD2DInputs[0], vUV.st).r;
    vec4 avant = texture(sTD2DInputs[1], vUV.st);
    float fond = avant.g > 0.5 ? avant.r : texture(sTD2DInputs[2], vUV.st).r;
    float vide = avant.g > 0.5 ? avant.b : 0.0;
    if (ici > 0.03)
    {
        vide = 0.0;
        if (fond > 0.01 && ici > fond + 0.02) fond += (ici - fond) * 0.1;
    }
    else if (fond > 0.01)
    {
        vide += 1.0 / 120.0;
        if (vide >= 1.0) { fond = 0.0; vide = 0.0; }
    }
    fragColor = vec4(fond, 1.0, vide, 1.0);
}
'''
fond = recreer('kn_fond', glslTOP)
regler(fond, 'pixeldat', fond_code.path)
regler(fond, 'outputresolution', 'useinput')
regler(fond, 'format', 'rgba16float')
for rang, entree in enumerate((profondeur, fond_retour, decor)):
    fond.inputConnectors[rang].connect(entree)
regler(fond_retour, 'top', fond.name)

# 4. Présence : nettement plus près que le décor. Là où le décor n'a pas pu être mesuré (coins), rien ne compte :
# les mesures y clignotent et feraient de fausses présences
brut = creer_shader('kn_brut', f'''#define ECART_MIN {float(ECART_MIN)}
#define MIROIR {1 if MIROIR else 0}
#define DECOR_LOIN {1 if DECOR_LOIN else 0}
#define DISTANCE_DU_FOND {DISTANCE_DU_FOND}
#define TROP_PRES {DISTANCE_DE_JEU_MIN_MM / DISTANCE_MAX_MM}
out vec4 fragColor;
void main()
{{
    vec2 uv = vUV.st;
#if MIROIR
    uv.x = 1.0 - uv.x;
#endif
    float distance_ici = texture(sTD2DInputs[0], uv).r;
    float distance_decor = texture(sTD2DInputs[1], uv).r;
#if DECOR_LOIN
    // De face, le fond de la salle est hors de portée et n'a pas de mesure : on le tient pour très loin,
    // sinon une personne devant ce fond ne serait pas vue
    if (distance_decor <= 0.01) distance_decor = DISTANCE_DU_FOND;
#endif
    bool mesure_valide = distance_ici > 0.03 && distance_ici > TROP_PRES && distance_decor > 0.01;
    // Les bords de l'image de profondeur sont peu fiables
    bool au_bord = uv.x < 0.03 || uv.x > 0.97 || uv.y < 0.04 || uv.y > 0.96;
    float presence = (mesure_valide && !au_bord && distance_decor - distance_ici > ECART_MIN) ? 1.0 : 0.0;
    fragColor = TDOutputSwizzle(vec4(vec3(presence), 1.0));
}}
''', (profondeur, fond))

# 5. Nettoyage : les taches plus petites que le lissage disparaissent
lisse = recreer('kn_lisse', blurTOP)
lisse.inputConnectors[0].connect(brut)
regler(lisse, 'size', LISSAGE)
masque = creer_shader('kn_masque', '''out vec4 fragColor;
void main()
{
    float presence = smoothstep(0.45, 0.65, texture(sTD2DInputs[0], vUV.st).r);
    fragColor = TDOutputSwizzle(vec4(vec3(presence), 1.0));
}
''', (lisse,))

# 6. Gardien : le flux du plugin peut se figer. Trois relevés identiques de suite (6 s) : on rallume la Kinect
gardien = creer_execute('kn_gardien', '''ETAT = {'somme': None, 'pareil': 0, 'relances': 0, 'attente': 0}


def onFrameStart(frame):
    if absTime.frame % 120:
        return
    if ETAT['attente'] > 0:
        ETAT['attente'] -= 1
        return
    kinect = op('kn_kinect')
    somme = float(op('kn_profondeur').numpyArray()[..., 0].sum()) if kinect.width > 200 else -1.0
    ETAT['pareil'] = ETAT['pareil'] + 1 if somme == ETAT['somme'] else 0
    ETAT['somme'] = somme
    if ETAT['pareil'] >= 3:
        ETAT['pareil'] = 0
        ETAT['relances'] += 1
        ETAT['attente'] = 8
        kinect.par.Active = False
        run("op('/project1/kn_kinect').par.Active = True", delayFrames=240)
        print('Gardien : Kinect figée ou muette, relance numéro', ETAT['relances'])
    return
''')

# 7. Cadre : l'image de la Kinect est plus haute que la projection (512×424 contre 16:9). On en garde la bande
# centrale, pour qu'un pas ait la même longueur dans les deux sens une fois l'image étalée sur la projection
# Si le sol a été calibré (sol_setup.py), on lit la zone exacte où tombe l'image projetée
import json
import os
CALIBRAGE = project.folder + '/calibrage_sol.json'
if MODE == 'sol' and os.path.exists(CALIBRAGE):
    (a, b, c), (d, e, f) = json.load(open(CALIBRAGE))['matrice']
    lecture = f'vec2({a} * vUV.s + {b} * vUV.t + {c}, {d} * vUV.s + {e} * vUV.t + {f})'
else:
    lecture = f'vec2(vUV.s, 0.5 + (vUV.t - 0.5) * {CADRE_H / 424})'
cadre = creer_shader('kn_cadre', f'''out vec4 fragColor;
void main()
{{
    vec2 uv = {lecture};
    float dedans = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
    fragColor = TDOutputSwizzle(vec4(vec3(texture(sTD2DInputs[0], uv).r * dedans), 1.0));
}}
''', (masque,))
regler(cadre, 'outputresolution', 'custom')
regler(cadre, 'resolutionw', 512)
regler(cadre, 'resolutionh', CADRE_H)

reseau.op('null1').inputConnectors[0].connect(cadre)

for i, noeud in enumerate((kinect, profondeur, decor, brut, lisse, masque, cadre)):
    noeud.nodeX, noeud.nodeY = -1600 + 200 * i, 300
for i, noeud in enumerate((reveil, gardien, reseau.op('kn_brut_code'), reseau.op('kn_masque_code'))):
    noeud.nodeX, noeud.nodeY = -1600 + 200 * i, 500

print('Kinect : décor mémorisé dans 10 secondes. Personne dans le champ.')
print('Paramètres introuvables :', manquants or 'aucun')

# Recréer les nœuds de la Kinect débranche la fenêtre de contrôle : on la reconstruit si elle existe
if reseau.op('kn_vue') is not None:
    exec(open(project.folder + '/kinect_vue.py', encoding='utf-8').read())
