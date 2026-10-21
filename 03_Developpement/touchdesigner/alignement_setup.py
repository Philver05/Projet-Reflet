reseau = op('/project1')
camera = op('/project1/camera_1')
cache = op('/project1/cache1')
difference = op('/project1/sub1')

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


# Le calcul vit dans un vrai fichier .py du dépôt, copié dans un Text DAT : le .toe reste autonome
# et le module garde son état (captures en cours) entre les étapes du calibrage
module = obtenir('aligne_calibrage', textDAT)
module.text = open(project.folder + '/alignement_calibrage.py', encoding='utf-8').read()
calibrage = module.module

# Un calibrage déjà fait est conservé quand on relance ce script
code = obtenir('aligne_code', textDAT)
deja_calibre = code.text.startswith('#define H') and 'mat3(1.00000000, 0.00000000' not in code.text
if not code.text.startswith('#define H'):
    calibrage.ecrire_alignement(calibrage.np.eye(3))

aligne = obtenir('aligne', glslTOP)
regler(aligne, 'pixeldat', code.path)
# Un GLSL TOP créé par script sort en 256×256 par défaut : on lui impose la taille de son entrée 0
regler(aligne, 'outputresolution', 'useinput')
aligne.inputConnectors[0].connect(camera)

mire_code = obtenir('aligne_mire_code', textDAT)
calibrage.afficher_mire(0)
mire = obtenir('aligne_mire', glslTOP)
regler(mire, 'pixeldat', mire_code.path)
regler(mire, 'outputresolution', 'custom')
regler(mire, 'resolutionw', 1024)
regler(mire, 'resolutionh', 832)

obtenir('aligne_coins', tableDAT)

# Redresser la caméra avant toute la chaîne : la traînée, l'énergie, la génération et le pollen
# travaillent alors tous dans l'espace du projecteur
cache.inputConnectors[0].connect(aligne)
difference.inputConnectors[0].connect(aligne)

aligne.nodeX = camera.nodeX + 150
aligne.nodeY = camera.nodeY - 150
for i, nom in enumerate(('aligne_code', 'aligne_mire', 'aligne_mire_code', 'aligne_calibrage', 'aligne_coins')):
    noeud = op('/project1/' + nom)
    noeud.nodeX = camera.nodeX + 150 * i
    noeud.nodeY = camera.nodeY - 300

for noeud in (aligne, mire):
    noeud.cook(force=True)
    print('Shader', noeud.name, ':', noeud.errors() or noeud.warnings() or 'compilé sans erreur')
print('Entrée cache1 :', [e.name for e in cache.inputs], '/ entrées sub1 :', [e.name for e in difference.inputs])
print('Alignement :', 'calibrage existant conservé' if deja_calibre else 'aucun pour l\'instant (la caméra passe sans transformation)')
print('Paramètres introuvables :', manquants or 'aucun')
print('Pour calibrer : window1 ouverte sur le projecteur, personne dans le champ, puis dans le Textport :')
print("op('/project1/aligne_calibrage').module.lancer()")
