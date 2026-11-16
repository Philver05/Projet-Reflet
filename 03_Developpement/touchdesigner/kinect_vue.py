"""Ouvre une fenêtre de contrôle sur l'écran du Mac : ce que voit la Kinect, en direct.

À gauche l'image en couleur, au milieu la profondeur (noir = distance inconnue), à droite le masque des présences.
Sert à orienter la Kinect avant de mémoriser le décor avec kinect_setup.py.

exec(open(project.folder + '/kinect_vue.py', encoding='utf-8').read())

Pour la fermer : op('/project1/kn_vue').par.winclose.pulse()
"""

# La licence non commerciale limite les images à 1280 pixels de large : trois vignettes de 420
LARGEUR_VIGNETTE, HAUTEUR_VIGNETTE = 420, 316

reseau = op('/project1')


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


sources = [reseau.op(nom) for nom in ('kn_kinect', 'kn_profondeur', 'kn_masque')]
if any(source is None for source in sources):
    raise RuntimeError('Kinect absente : lancer kinect_setup.py avant')
# Détruire un GLSL TOP détruit aussi les textes qui lui sont attachés : on vérifie que chaque nœud existe encore
for nom in [noeud.name for noeud in reseau.children if noeud.name.startswith('kn_vue_')]:
    if reseau.op(nom) is not None:
        reseau.op(nom).destroy()

# Un seul shader range les trois images côte à côte, chacune entière dans sa case
code = reseau.create(textDAT, 'kn_vue_code')
code.text = '''out vec4 fragColor;
void main()
{
    int rang = int(min(floor(vUV.s * 3.0), 2.0));
    vec2 uv = vec2(fract(vUV.s * 3.0), vUV.t);
    vec2 taille = uTD2DInfos[rang].res.zw;
    float forme_case = %f;
    float forme_image = taille.x / taille.y;
    vec2 echelle = forme_image > forme_case ? vec2(1.0, forme_image / forme_case) : vec2(forme_case / forme_image, 1.0);
    uv = (uv - 0.5) * echelle + 0.5;
    bool dehors = uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0;
    vec3 couleur = rang == 0 ? texture(sTD2DInputs[0], uv).rgb : vec3(rang == 1 ? texture(sTD2DInputs[1], uv).r : texture(sTD2DInputs[2], uv).r);
    fragColor = TDOutputSwizzle(vec4(dehors ? vec3(0.08) : couleur, 1.0));
}
''' % (LARGEUR_VIGNETTE / HAUTEUR_VIGNETTE)
planche = reseau.create(glslTOP, 'kn_vue_planche')
planche.par.pixeldat = code.path
planche.par.outputresolution = 'custom'
planche.par.resolutionw, planche.par.resolutionh = LARGEUR_VIGNETTE * len(sources), HAUTEUR_VIGNETTE
planche.par.format = 'rgba8fixed'
for rang, source in enumerate(sources):
    planche.inputConnectors[rang].connect(source)
code.nodeX, code.nodeY = -1200, 700
planche.nodeX, planche.nodeY = -1000, 700

fenetre = recreer('kn_vue', windowCOMP)
fenetre.par.winop = planche.name
fenetre.par.borders = True
fenetre.par.winw, fenetre.par.winh = LARGEUR_VIGNETTE * len(sources), HAUTEUR_VIGNETTE
fenetre.nodeX, fenetre.nodeY = -800, 700
fenetre.par.winopen.pulse()
print('Fenêtre de contrôle ouverte :', planche.width, 'x', planche.height, planche.errors() or '')
