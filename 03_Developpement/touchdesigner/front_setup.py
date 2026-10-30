# Étape 2 de l'effet de pousse (04_Documentation/Analyse-effet-de-pousse.md) : revele s'allumait d'un bloc
# (MONTEE = 1.0). Ici, seul le cœur du mouvement (cible > NOYAU) s'allume tout de suite. Ailleurs, un pixel ne
# monte que si un voisin à PAS pixels est déjà révélé : la végétation part du cœur et rampe vers les bords.
# Un bruit fixe module la vitesse pixel par pixel, le front avance en vrilles irrégulières au lieu d'un cercle.
# Simulé hors de TouchDesigner (tache de 100 px) : 39 % tout de suite, 90 % en 30 images (~1,5 s à 20 images/s).
# La mort lente (DESCENTE) ne change pas. Pour revenir à l'apparition d'un bloc : relancer apparition_setup.py.
NOYAU = globals().get('NOYAU', 0.9)
VITESSE = globals().get('VITESSE', 0.2)
PAS = globals().get('PAS', 4.0)
CELLULES = globals().get('CELLULES', 50.0)
DESCENTE = 0.04

revele = op('/project1/revele')
code = op('/project1/revele_code')
if revele is None or code is None or revele.OPType != 'glslTOP':
    raise RuntimeError('revele doit être le GLSL TOP de apparition_setup.py : lancer ce script avant')

code.text = (f'#define NOYAU {float(NOYAU)}\n#define VITESSE {float(VITESSE)}\n#define PAS {float(PAS)}\n'
             f'#define CELLULES {float(CELLULES)}\n#define DESCENTE {float(DESCENTE)}\n') + '''out vec4 fragColor;

float hachage(vec2 p)
{
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Bruit de valeur fixe (pas de temps) : les mêmes endroits poussent toujours plus vite, comme des veines
float bruit(vec2 uv)
{
    vec2 p = uv * vec2(CELLULES, CELLULES * 0.5625);
    vec2 i = floor(p);
    vec2 f = smoothstep(0.0, 1.0, fract(p));
    return mix(mix(hachage(i), hachage(i + vec2(1.0, 0.0)), f.x),
               mix(hachage(i + vec2(0.0, 1.0)), hachage(i + vec2(1.0, 1.0)), f.x), f.y);
}

void main()
{
    vec2 uv = vUV.st;
    float cible = texture(sTD2DInputs[0], uv).r;
    float actuel = texture(sTD2DInputs[1], uv).r;
    if (cible <= actuel) {
        fragColor = TDOutputSwizzle(vec4(vec3(mix(actuel, cible, DESCENTE)), 1.0));
        return;
    }
    vec2 texel = 1.0 / vec2(textureSize(sTD2DInputs[1], 0));
    float voisin = 0.0;
    for (int k = 0; k < 8; k++) {
        float angle = 0.7853982 * float(k);
        voisin = max(voisin, texture(sTD2DInputs[1], uv + vec2(cos(angle), sin(angle)) * PAS * texel).r);
    }
    float pousse = clamp(voisin / max(cible, 0.001), 0.0, 1.0);
    float vitesse = cible > NOYAU ? 1.0 : VITESSE * pousse * (0.3 + 1.4 * bruit(uv));
    fragColor = TDOutputSwizzle(vec4(vec3(mix(actuel, cible, clamp(vitesse, 0.0, 1.0))), 1.0));
}
'''

revele.cook(force=True)
print('Shader revele (front de pousse) :', revele.errors() or revele.warnings() or 'compilé sans erreur', f'({revele.width}×{revele.height})')
print('Entrées revele :', [e.name for e in revele.inputs])
print(f'Noyau {NOYAU}, vitesse {VITESSE}, pas {PAS} px, {CELLULES:.0f} cellules de bruit, descente {DESCENTE}')
print("Pour revenir à l'apparition d'un bloc : exec(open(project.folder + '/apparition_setup.py', encoding='utf-8').read(), globals())")
