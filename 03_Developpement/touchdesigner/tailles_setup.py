# Fixe la taille de chaque maillon de l'image au lieu de compter sur l'héritage :
# - un GLSL TOP créé par script sort en 256×256 par défaut ;
# - un Composite TOP prend la taille de sa DERNIÈRE entrée : comp2 (out1 × revele_affiche) était tombé en 256×256
#   le 7 octobre, et sortie (halo + pol_eclat) aussi ;
# - la licence Non-Commercial de TouchDesigner limite toute image à 1280 pixels de côté.
LIMITE = 1280

manquants = []


def regler(noeud, nom, valeur=None, expr=None):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    if expr is not None:
        par.expr = expr
        par.mode = ParMode.EXPRESSION
    else:
        par.mode = ParMode.CONSTANT
        try:
            par.val = valeur
        except Exception:
            manquants.append(f'{noeud.name}.{nom}={valeur}')


def taille_projection():
    """Taille de l'écran de window1, ramenée sous la limite de la licence en gardant ses proportions."""
    fenetre = op('/project1/window1')
    ecran = int(fenetre.par.display.eval()) if getattr(fenetre.par, 'display', None) is not None else 0
    moniteur = monitors[ecran] if ecran < len(monitors) else monitors[0]
    echelle = min(1.0, LIMITE / max(moniteur.width, moniteur.height))
    return int(moniteur.width * echelle), int(moniteur.height * echelle)


largeur, hauteur = taille_projection()

# La silhouette garde la taille de la caméra : inv_graine_ponderee prenait celle de son Constant TOP (256×256),
# et inv_forme, l'image envoyée à l'IA et au masque de révélation, en héritait depuis le 6 octobre
for nom in ('inv_graine_ponderee', 'inv_forme'):
    noeud = op('/project1/' + nom)
    if noeud is not None:
        regler(noeud, 'outputresolution', 'custom')
        regler(noeud, 'resolutionw', expr="op('/project1/org_forme').width")
        regler(noeud, 'resolutionh', expr="op('/project1/org_forme').height")
for nom in ('org_entree', 'revele'):
    noeud = op('/project1/' + nom)
    if noeud is not None and noeud.OPType == 'glslTOP':
        regler(noeud, 'outputresolution', 'useinput')

# La végétation garde la taille de la génération
comp = op('/project1/comp2')
regler(comp, 'outputresolution', 'custom')
regler(comp, 'resolutionw', expr="op('/project1/StreamDiffusionTD/out1').width")
regler(comp, 'resolutionh', expr="op('/project1/StreamDiffusionTD/out1').height")
for nom in ('revele_affiche', 'fondu', 'aligne'):
    noeud = op('/project1/' + nom)
    if noeud is not None:
        regler(noeud, 'outputresolution', 'useinput')

# Tout ce qui part vers le projecteur est à la taille de projection
for nom in ('halo', 'pol_pollen', 'pol_eclat', 'sortie'):
    noeud = op('/project1/' + nom)
    if noeud is not None:
        regler(noeud, 'outputresolution', 'custom')
        regler(noeud, 'resolutionw', largeur)
        regler(noeud, 'resolutionh', hauteur)

sd = op('/project1/StreamDiffusionTD')
print(f'Génération demandée (Width × Height) : {int(sd.par.Width.eval())}×{int(sd.par.Height.eval())}')
print(f'Projection : {largeur}×{hauteur} (limite de la licence : {LIMITE} pixels de côté)')
for nom in ('org_forme', 'inv_forme', 'org_entree', 'revele', 'StreamDiffusionTD/out1', 'fondu', 'revele_affiche', 'comp2', 'halo',
            'pol_pollen', 'pol_eclat', 'sortie', 'aligne'):
    noeud = op('/project1/' + nom)
    if noeud is not None:
        noeud.cook(force=True)
        print(f'  {nom} : {noeud.width}×{noeud.height}')
print('Paramètres introuvables :', manquants or 'aucun')
