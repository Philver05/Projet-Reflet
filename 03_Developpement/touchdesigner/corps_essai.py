"""Essai : le corps en nuage de points 3D, tiré de la profondeur de la Kinect (préfixe cp_).

Sert à mesurer si le Mac tient ce rendu, fluide, avant de choisir une direction. Ne touche pas au projecteur.
Pour le voir au mur : op('/project1/window1').par.winop = '/project1/cp_finale'

exec(open(project.folder + '/corps_essai.py', encoding='utf-8').read())
"""

reseau = op('/project1')
LARGEUR, HAUTEUR = 1280, 720
TAILLE_POINT = globals().get('TAILLE_POINT', 0.006)


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


def shader(nom, texte, entrees, taille):
    code = reseau.op(nom + '_code') or reseau.create(textDAT, nom + '_code')
    code.text = texte
    noeud = recreer(nom, glslTOP)
    noeud.par.pixeldat = code.path
    noeud.par.outputresolution = 'custom'
    noeud.par.resolutionw, noeud.par.resolutionh = taille[0], taille[1]
    noeud.par.format = taille[2]
    for rang, entree in enumerate(entrees):
        noeud.inputConnectors[rang].connect(entree)
    noeud.par.vec0name = 'uTemps'
    noeud.par.vec0valuex.expr = 'absTime.seconds % 3600'
    return noeud


profondeur, masque = reseau.op('kn_profondeur'), reseau.op('kn_masque')
if profondeur is None or masque is None:
    raise RuntimeError('Lancer kinect_setup.py avant')

# 1. Une position 3D par pixel de profondeur, en mètres, en miroir. Alpha : 1 si le point appartient à une personne
points = shader('cp_points', '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    float z = texture(sTD2DInputs[0], uv).r * 4.5;
    float corps = texture(sTD2DInputs[1], vec2(1.0 - uv.x, uv.y)).r;
    // Champ de vision de la Kinect v2 : 70,6 degrés en largeur, 60 en hauteur
    vec3 p = vec3((0.5 - uv.x) * 2.0 * 0.708 * z, (uv.y - 0.5) * 2.0 * 0.577 * z, -z);
    fragColor = vec4(p, (z > 0.3 && corps > 0.5) ? 1.0 : 0.0);
}
''', (profondeur, masque), (512, 424, 'rgba32float'))

# 2. La couleur de chaque point : lumière d'eau, plus vive près du bord du corps et vers l'avant
teinte = shader('cp_teinte', '''uniform vec4 uTemps;
out vec4 fragColor;
float hasard(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main()
{
    vec4 p = texture(sTD2DInputs[0], vUV.st);
    float h = hasard(gl_FragCoord.xy);
    float scintille = 0.6 + 0.4 * sin(uTemps.x * (2.0 + 4.0 * h) + h * 40.0);
    vec3 couleur = mix(vec3(0.05, 0.35, 1.0), vec3(0.7, 0.98, 1.0), pow(h, 6.0)) * scintille;
    fragColor = vec4(couleur * p.a * 0.35, 1.0);
}
''', (points,), (512, 424, 'rgba16float'))

# 3. Un petit carré par point, en perspective, sommé en lumière
matiere = recreer('cp_matiere', constantMAT)
matiere.par.blending = True
matiere.par.srcblend = 'one'
matiere.par.destblend = 'one'
matiere.par.depthtest = False
matiere.par.depthwriting = False
geo = recreer('cp_geo', geometryCOMP)
for enfant in geo.children:
    enfant.destroy()
carre = geo.create(rectangleSOP, 'carre')
carre.par.sizex = TAILLE_POINT
carre.par.sizey = TAILLE_POINT
carre.render = carre.display = True
geo.par.material = matiere.path
geo.par.instancing = True
geo.par.instanceop = points.path
geo.par.instancetx, geo.par.instancety, geo.par.instancetz = 'r', 'g', 'b'
geo.par.instancecolorop = teinte.path
geo.par.instancer, geo.par.instanceg, geo.par.instanceb = 'r', 'g', 'b'
camera = recreer('cp_camera', cameraCOMP)
camera.par.tz = 0.4
camera.par.ty = 0.0
camera.par.fov = 62
# La caméra tourne doucement autour du corps : on voit que c'est en relief
camera.par.ry.expr = 'math.sin(absTime.seconds * 0.4) * 6'
rendu = recreer('cp_rendu', renderTOP)
rendu.par.camera = camera.path
rendu.par.geometry = geo.path
rendu.par.lights = ''
rendu.par.outputresolution = 'custom'
rendu.par.resolutionw, rendu.par.resolutionh = LARGEUR, HAUTEUR
rendu.par.format = 'rgba16float'

# 4. Traîne et halo : le mouvement laisse un sillage de lumière
retour = recreer('cp_retour', feedbackTOP)
retour.inputConnectors[0].connect(rendu)
traine = shader('cp_traine', '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    // Le sillage monte et se dissipe, comme une vapeur lumineuse
    vec3 avant = texture(sTD2DInputs[0], uv - vec2(0.0, 0.0012)).rgb;
    fragColor = vec4(avant * 0.9 + texture(sTD2DInputs[1], uv).rgb, 1.0);
}
''', (retour, rendu), (LARGEUR, HAUTEUR, 'rgba16float'))
retour.par.top = traine.name
halo = recreer('cp_halo', blurTOP)
halo.inputConnectors[0].connect(traine)
halo.par.size = 18
finale = shader('cp_finale', '''uniform vec4 uTemps;
out vec4 fragColor;
void main()
{
    vec3 c = texture(sTD2DInputs[0], vUV.st).rgb + texture(sTD2DInputs[1], vUV.st).rgb * 1.2;
    fragColor = vec4(1.0 - exp(-c * 1.4), 1.0);
}
''', (traine, halo), (LARGEUR, HAUTEUR, 'rgba16float'))

for i, noeud in enumerate((points, teinte, geo, camera, rendu, retour, traine, halo, finale)):
    noeud.nodeX, noeud.nodeY = -1600 + 170 * i, -2600
for noeud in (points, teinte, traine, finale):
    noeud.cook(force=True)
    print(noeud.name, noeud.errors() or 'ok')
print('rendu', rendu.width, rendu.height, rendu.errors() or 'ok')
