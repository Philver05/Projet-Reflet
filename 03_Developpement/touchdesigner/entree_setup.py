# Image d'entrée de l'IA, réécrite le 21 oct. L'ancienne (blob × Noise TOP arc-en-ciel animé) avait deux défauts :
# - un bruit très fin et multicolore : l'IA ne pouvait ni s'y accrocher pour suivre la forme, ni rester stable ;
# - un bruit animé dans le temps : même sans mouvement, l'entrée changeait à chaque image et l'IA redessinait tout.
# La palette est maintenant douce, aux couleurs de la direction bioluminescente, et FIXE : elle est comme posée au sol
# et seul le mouvement la révèle. Mesuré sur le laptop : instabilité entre deux images divisée par deux.
# 13 : valeur validée au mur le 21 oct (étiquette mur-21-oct). 11 donne plus de détails, mais moins stables.
TINDEX = globals().get('TINDEX', 13)
ECHELLE = 10
CYAN = (0.1, 0.9, 0.8)
MAGENTA = (0.85, 0.15, 0.75)
NUIT = (0.02, 0.08, 0.1)

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')
forme = op('/project1/inv_forme') or op('/project1/org_forme')
# Même énergie que les prompts (mouvement ou clap) : au calme la palette reste turquoise, à pleine énergie le magenta
# l'emporte. Les fleurs du stade intense naissent ainsi en magenta (mesuré sur le laptop : 8 % puis 80 % de magenta)
SOURCE_ENERGIE = ("max(0.0, min(1.0, max(op('/project1/energie')[0].eval(), "
                  "op('/project1/son_force')[0].eval() if op('/project1/son_force') else 0.0)))")
manquants = []


def regler(noeud, nom, valeur):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    par.mode = ParMode.CONSTANT
    try:
        par.val = valeur
    except Exception:
        manquants.append(f'{noeud.name}.{nom}={valeur}')


def vec3(rgb):
    return 'vec3({}, {}, {})'.format(*(float(v) for v in rgb))


code = op('/project1/org_entree_code') or reseau.create(textDAT, 'org_entree_code')
code.text = (f'#define ECHELLE {float(ECHELLE)}\n#define CYAN {vec3(CYAN)}\n#define MAGENTA {vec3(MAGENTA)}\n'
             f'#define NUIT {vec3(NUIT)}\n') + '''out vec4 fragColor;

float hasard(vec2 p)
{
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float bruit(vec2 p)
{
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hasard(i), hasard(i + vec2(1.0, 0.0)), u.x),
               mix(hasard(i + vec2(0.0, 1.0)), hasard(i + vec2(1.0, 1.0)), u.x), u.y);
}

void main()
{
    vec2 uv = vUV.st;
    float forme = clamp(texture(sTD2DInputs[0], uv).r, 0.0, 1.0);
    ivec2 taille = textureSize(sTD2DInputs[0], 0);
    vec2 p = vec2(uv.x * float(taille.x) / float(taille.y), uv.y) * ECHELLE;
    float energie = clamp(texture(sTD2DInputs[1], vec2(0.5)).r, 0.0, 1.0);
    float b = 0.65 * bruit(p) + 0.35 * bruit(p * 2.7 + 17.0);
    float seuil_magenta = mix(0.62, 0.25, energie);
    vec3 couleur = NUIT + (CYAN - NUIT) * clamp(b * 1.6, 0.0, 1.0)
                 + (MAGENTA - CYAN) * smoothstep(seuil_magenta, seuil_magenta + 0.2, b);
    float grain = 0.8 + 0.4 * bruit(p * 9.0 + 5.0);
    fragColor = TDOutputSwizzle(vec4(couleur * forme * grain, 1.0));
}
'''

# org_entree change de type (Composite -> GLSL) : on note d'abord quelle entrée de StreamDiffusionTD il alimentait
ancien = op('/project1/org_entree')
indices = []
position = (forme.nodeX + 150, forme.nodeY - 150)
if ancien is not None:
    indices = [i for i, connecteur in enumerate(sd.inputConnectors)
               if any(lien.owner == ancien for lien in connecteur.connections)]
    position = (ancien.nodeX, ancien.nodeY)
    ancien.destroy()
entree = reseau.create(glslTOP, 'org_entree')
regler(entree, 'pixeldat', code.path)
# Un GLSL TOP créé par script sort en 256×256 par défaut : il garde ici la taille de la forme
regler(entree, 'outputresolution', 'useinput')
energie = op('/project1/org_energie') or reseau.create(constantTOP, 'org_energie')
for canal in ('colorr', 'colorg', 'colorb'):
    getattr(energie.par, canal).expr = SOURCE_ENERGIE
    getattr(energie.par, canal).mode = ParMode.EXPRESSION
regler(energie, 'alpha', 1)
entree.inputConnectors[0].connect(forme)
entree.inputConnectors[1].connect(energie)
for i in indices or [0]:
    sd.inputConnectors[i].connect(entree)
entree.nodeX, entree.nodeY = position
code.nodeX, code.nodeY = position[0], position[1] - 150
energie.nodeX, energie.nodeY = position[0] - 150, position[1] - 150

# Débruitage : t_index 1 (sur 50 pas) repartait d'un bruit presque total et ignorait la forme du mouvement.
# À 13, les formes sont stables mais sans détail (des taches). Vers 10-11, de vraies fleurs avec pétales et étamines
# suivent la trace, un peu moins stables. Au-delà de 20, l'IA recopie l'entrée.
avant = [int(bloc.par.Step.eval()) for bloc in sd.par.Tindexblock.sequence]
sd.par.Tindexblock.sequence.numBlocks = 1
sd.par.Tindexblock0step = TINDEX

entree.cook(force=True)
print('Shader org_entree :', entree.errors() or entree.warnings() or 'compilé sans erreur')
print('Entrée de org_entree :', [e.name for e in entree.inputs], '/ entrées StreamDiffusionTD :', [e.name for e in sd.inputs])
print(f'Taille : {entree.width}×{entree.height}, t_index : {avant} -> {[int(b.par.Step.eval()) for b in sd.par.Tindexblock.sequence]}')
print('Paramètres introuvables :', manquants or 'aucun')
