# Étape 1 de l'effet de pousse (04_Documentation/Analyse-effet-de-pousse.md) : l'IA repeint toute l'image 4 fois
# par seconde, aucune fleur ne persiste. On garde l'image affichée en mémoire (Feedback TOP) et on n'y laisse entrer
# l'image de l'IA que là où il y a du mouvement récent. Derrière la personne, les fleurs restent telles quelles.
# L'accueil du mouvement s'éteint en ~0,7 s (MEMOIRE_ACCUEIL par image) : l'IA a le temps de livrer les fleurs
# de ce passage avant qu'elles ne soient figées. RENOUVEAU garde un peu de vie dans les zones figées (~2,5 s).
SEUIL_BAS = globals().get('SEUIL_BAS', 0.02)
SEUIL_HAUT = globals().get('SEUIL_HAUT', 0.12)
MEMOIRE_ACCUEIL = globals().get('MEMOIRE_ACCUEIL', 0.95)
RENOUVEAU = globals().get('RENOUVEAU', 0.02)

reseau = op('/project1')
comp = op('/project1/comp2')
fondu = op('/project1/fondu')
flou = op('/project1/revele_flou')
manquants = []


def obtenir(nom, type_op):
    noeud = op('/project1/' + nom)
    if noeud is not None and not isinstance(noeud, type_op):
        noeud.destroy()
        noeud = None
    return noeud or reseau.create(type_op, nom)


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


def shader(nom, code, entrees):
    # Recréé à chaque lancement : déconnecter une entrée d'un GLSL TOP décale les suivantes
    ancien = op('/project1/' + nom)
    if ancien is not None:
        ancien.destroy()
    noeud = reseau.create(glslTOP, nom)
    regler(noeud, 'pixeldat', code.path)
    # Un GLSL TOP créé par script sort en 256×256 par défaut
    regler(noeud, 'outputresolution', 'useinput')
    # En 8 bits, une mémoire qui décroît lentement laisse un résidu figé
    regler(noeud, 'format', 'rgba16float')
    for i, entree in enumerate(entrees):
        noeud.inputConnectors[i].connect(entree)
    return noeud


if fondu is None or flou is None:
    raise RuntimeError('fondu ou revele_flou introuvable : lancer fondu_setup.py et revele_setup.py avant')

# Accueil : 1 là où le mouvement est présent, puis décroissance lente une fois la personne partie
accueil_code = obtenir('gel_accueil_code', textDAT)
accueil_code.text = (f'#define SEUIL_BAS {float(SEUIL_BAS)}\n#define SEUIL_HAUT {float(SEUIL_HAUT)}\n'
                     f'#define MEMOIRE_ACCUEIL {float(MEMOIRE_ACCUEIL)}\n') + '''out vec4 fragColor;
void main()
{
    float mouvement = smoothstep(SEUIL_BAS, SEUIL_HAUT, texture(sTD2DInputs[0], vUV.st).r);
    float avant = texture(sTD2DInputs[1], vUV.st).r;
    fragColor = TDOutputSwizzle(vec4(vec3(max(mouvement, avant * MEMOIRE_ACCUEIL)), 1.0));
}
'''
accueil_retour = obtenir('gel_accueil_retour', feedbackTOP)
accueil_retour.inputConnectors[0].connect(flou)
accueil = shader('gel_accueil', accueil_code, (flou, accueil_retour))
regler(accueil_retour, 'top', accueil.name)

# Gel : l'image de l'IA n'entre que là où l'accueil est ouvert, ailleurs l'ancienne image reste
gel_code = obtenir('gel_code', textDAT)
gel_code.text = f'#define RENOUVEAU {float(RENOUVEAU)}\n' + '''out vec4 fragColor;
void main()
{
    vec3 nouvelle = texture(sTD2DInputs[0], vUV.st).rgb;
    vec3 ancienne = texture(sTD2DInputs[1], vUV.st).rgb;
    float accueil = texture(sTD2DInputs[2], vUV.st).r;
    fragColor = TDOutputSwizzle(vec4(mix(ancienne, nouvelle, max(accueil, RENOUVEAU)), 1.0));
}
'''
gel_retour = obtenir('gel_retour', feedbackTOP)
gel_retour.inputConnectors[0].connect(fondu)
gel = shader('gel', gel_code, (fondu, gel_retour, accueil))
regler(gel_retour, 'top', gel.name)
regler(gel_retour, 'format', 'rgba16float')

comp.inputConnectors[0].connect(gel)

for i, noeud in enumerate((accueil_code, accueil_retour, accueil, gel_code, gel_retour, gel)):
    noeud.nodeX = comp.nodeX - 900 + 150 * i
    noeud.nodeY = comp.nodeY - 300

for noeud in (accueil, gel):
    noeud.cook(force=True)
    print(f'Shader {noeud.name} :', noeud.errors() or noeud.warnings() or 'compilé sans erreur', f'({noeud.width}×{noeud.height})')
print('Entrées comp2 :', [e.name for e in comp.inputs])
print(f'Accueil {SEUIL_BAS}-{SEUIL_HAUT}, mémoire {MEMOIRE_ACCUEIL} par image, renouveau {RENOUVEAU} par image')
print("Pour revenir en arrière : op('/project1/comp2').inputConnectors[0].connect(op('/project1/fondu'))")
print('Paramètres introuvables :', manquants or 'aucun')
