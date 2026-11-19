"""Le vivant : suivi des personnes, chaleur (l'eau vire à la lave), fleurs à l'arrêt et faune de points.

La logique est dans vivant_meneur.py (un Execute DAT qui tourne à chaque image), le dessin dans vivant.glsl.
Les deux fichiers sont liés au projet : les modifier sur le disque suffit, TouchDesigner les recharge.
À lancer après lignes_setup.py, et de nouveau chaque fois que lignes_setup.py est relancé :

exec(open(project.folder + '/vivant_setup.py', encoding='utf-8').read())

Pour simuler de l'affluence : op('/project1/sc_etat').par.value2 = 4
Pour faire courir un visiteur fictif après les animaux : op('/project1/sc_etat').par.value3 = 1
"""

LARGEUR, HAUTEUR = 1280, 720
# Taille de l'image où le meneur cherche les personnes : assez petite pour être lue à chaque image
SUIVI_L, SUIVI_H = 96, 80
# Rayon, en unités de sol, du galet que les lignes contournent à la place de chaque personne
RAYON_DU_GALET = 7.0

reseau = op('/project1')
MODE = globals().get('MODE') or reseau.fetch('mode', 'sol')
attendus = ('null1', 'lg_masque_reduit', 'lg_traine', 'lg_halo', 'lg_finale')
if any(reseau.op(nom) is None for nom in attendus):
    raise RuntimeError('Lancer mac_setup.py et lignes_setup.py avant')


def recreer(nom, type_op):
    ancien = reseau.op(nom)
    if ancien is not None:
        ancien.destroy()
    return reseau.create(type_op, nom)


def lier_au_fichier(noeud, fichier):
    noeud.par.file = project.folder + '/' + fichier
    noeud.par.syncfile = True


def creer_shader(nom, code, entrees):
    noeud = recreer(nom, glslTOP)
    noeud.par.pixeldat = code.path
    noeud.par.outputresolution = 'custom'
    noeud.par.resolutionw, noeud.par.resolutionh = LARGEUR, HAUTEUR
    noeud.par.format = 'rgba16float'
    for rang, entree in enumerate(entrees):
        noeud.inputConnectors[rang].connect(entree)
    return noeud


# 1. Ce que le meneur lit : le masque des personnes en petit
petit = recreer('sv_petit', resolutionTOP)
petit.inputConnectors[0].connect(reseau.op('null1'))
petit.par.outputresolution = 'custom'
petit.par.resolutionw, petit.par.resolutionh = SUIVI_L, SUIVI_H
petit.par.format = 'rgba8fixed'

# 2. Ce que le meneur écrit : la chaleur et le nombre de personnes. value2 ajoute des personnes fictives
tableau = reseau.op('sc_etat') or reseau.create(constantCHOP, 'sc_etat')
for rang, nom in enumerate(('chaleur', 'personnes', 'foule_en_plus', 'chasseur_fictif', 'mur')):
    setattr(tableau.par, f'name{rang}', nom)
tableau.par.value4 = 1 if MODE == 'mur' else 0

# 3. Les données des animaux et des fleurs, passées au shader dans une petite image
donnees = recreer('sc_donnees', scriptTOP)
donnees.par.outputresolution = 'custom'
donnees.par.resolutionw, donnees.par.resolutionh = 64, 9
donnees.par.format = 'rgba32float'
donnees.par.callbacks.eval().text = '''def onCook(scriptOp):
    scriptOp.copyNumpyArray(op('sc_meneur').module.DONNEES)
    return
'''

# 4. Le meneur
meneur = recreer('sc_meneur', executeDAT)
lier_au_fichier(meneur, 'vivant_meneur.py')
meneur.par.framestart = True
meneur.par.active = True

# 5. Le dessin de la faune et des fleurs, puis la scène : les lignes, cachées par les fleurs, plus le vivant
code_vivant = reseau.op('sc_vivant_code') or reseau.create(textDAT, 'sc_vivant_code')
lier_au_fichier(code_vivant, 'vivant.glsl')
vivant = creer_shader('sc_vivant', code_vivant, (donnees,))
# Le temps fait scintiller les points des fleurs. uTemps.y porte la chaleur, pour la couleur des repères
vivant.par.vec0name = 'uTemps'
vivant.par.vec0valuex.expr = 'absTime.seconds % 3600'
vivant.par.vec0valuey.expr = "op('/project1/sc_etat').par.value0.eval()"
code_scene = reseau.op('sc_scene_code') or reseau.create(textDAT, 'sc_scene_code')
code_scene.text = '''out vec4 fragColor;
void main()
{
    vec3 lignes = texture(sTD2DInputs[0], vUV.st).rgb;
    vec4 vivant = texture(sTD2DInputs[1], vUV.st);
    fragColor = TDOutputSwizzle(vec4(lignes * (1.0 - vivant.a) + vivant.rgb, 1.0));
}
'''
if MODE == 'mur':
    # Au mur, chacun voit son reflet : le contour de sa silhouette en lumière, de la couleur du monde
    code_scene.text = '''uniform vec4 uTemps;
out vec4 fragColor;
float corps(vec2 uv) { return texture(sTD2DInputs[2], uv).r; }
float hasard(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main()
{
    vec2 uv = vUV.st;
    vec3 lignes = texture(sTD2DInputs[0], uv).rgb;
    vec4 vivant = texture(sTD2DInputs[1], uv);
    vec2 pas = vec2(1.5 / 512.0, 1.5 / 288.0);
    float dedans = corps(uv);
    float pente = abs(corps(uv + vec2(pas.x, 0.0)) - corps(uv - vec2(pas.x, 0.0)))
                + abs(corps(uv + vec2(0.0, pas.y)) - corps(uv - vec2(0.0, pas.y)));
    // Le contour est fait de points qui scintillent, comme les animaux
    float grain = hasard(floor(uv * vec2(320.0, 180.0)) + floor(uTemps.x * 8.0));
    float contour = smoothstep(0.2, 1.0, pente) * (0.15 + 0.85 * step(0.45, grain)) * 1.5;
    float semis = dedans * step(0.93, grain) * 0.35;
    vec3 teinte = mix(vec3(0.35, 0.85, 1.0), vec3(1.0, 0.62, 0.22), uTemps.y);
    fragColor = TDOutputSwizzle(vec4(lignes * (1.0 - vivant.a) + vivant.rgb + teinte * (contour + semis), 1.0));
}
'''
    scene = creer_shader('sc_scene', code_scene, (reseau.op('lg_traine'), vivant, reseau.op('null1')))
    scene.par.vec0name = 'uTemps'
    scene.par.vec0valuex.expr = 'absTime.seconds % 3600'
    scene.par.vec0valuey.expr = "op('/project1/sc_etat').par.value0.eval()"
else:
    scene = creer_shader('sc_scene', code_scene, (reseau.op('lg_traine'), vivant))

# 6. Ce que les lignes contournent : un petit galet rond à la place de chaque personne, et non sa silhouette.
# La silhouette vue du dessus (tête, épaules, bras) faisait une grande tache noire qui cachait la fleur et les animaux
code_points = reseau.op('sv_points_code') or reseau.create(textDAT, 'sv_points_code')
code_points.text = f'''out vec4 fragColor;
void main()
{{
    vec2 sol = vUV.st * vec2(320.0, 180.0);
    float presence = 0.0;
    for (int i = 0; i < 16; i++)
    {{
        vec4 visiteur = texelFetch(sTD2DInputs[0], ivec2(i, 6), 0);
        vec2 ecart = sol - visiteur.xy;
        presence += visiteur.z * exp(-dot(ecart, ecart) / {2 * RAYON_DU_GALET ** 2});
    }}
    fragColor = TDOutputSwizzle(vec4(vec3(min(presence, 1.0)), 1.0));
}}
'''
points = creer_shader('sv_points', code_points, (donnees,))
points.par.resolutionw, points.par.resolutionh = 160, 90
# Au mur, les lignes contournent la silhouette entière : c'est elle le reflet
reseau.op('lg_masque_reduit').inputConnectors[0].connect(reseau.op('null1') if MODE == 'mur' else points)

# 7. La finition des lignes (halo, courbe de tons) s'applique maintenant à toute la scène
reseau.op('lg_halo').inputConnectors[0].connect(scene)
reseau.op('lg_finale').inputConnectors[0].connect(scene)

for rang, noeud in enumerate((petit, tableau, donnees, meneur, code_vivant, vivant, code_scene, scene, code_points, points)):
    noeud.nodeX, noeud.nodeY = -1600 + 200 * rang, -300

for noeud in (vivant, scene):
    noeud.cook(force=True)
    print(f'Shader {noeud.name} :', noeud.errors() or noeud.warnings() or 'compilé sans erreur', f'({noeud.width}×{noeud.height})')
print('Meneur :', meneur.errors() or 'chargé')
