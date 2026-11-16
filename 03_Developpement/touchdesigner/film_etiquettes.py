"""Fabrique pont/etiquettes.png : les titres des cinq vues du film de pont/film.sh, sur fond transparent.

Le ffmpeg installé ne sait pas écrire de texte : TouchDesigner dessine les titres une fois, film.sh les superpose.

exec(open(project.folder + '/film_etiquettes.py', encoding='utf-8').read())
"""

LARGEUR, HAUTEUR = 1280, 682
# Texte, puis position de son coin haut gauche en pixels
ETIQUETTES = [('Couleur (Kinect)', 12, 12), ('Profondeur (Kinect)', 440, 12), ('Masque des personnes', 866, 12),
              ('Mur filmé par la GoPro', 12, 334), ('Image calculée', 652, 334)]

reseau = op('/project1')
fusion = reseau.create(compositeTOP, 'etq_fusion')
fusion.par.operand = 'over'
textes = []
for rang, (texte, x, y) in enumerate(ETIQUETTES):
    titre = reseau.create(textTOP, f'etq_{rang}')
    titre.par.text = texte
    titre.par.outputresolution = 'custom'
    titre.par.resolutionw, titre.par.resolutionh = LARGEUR, HAUTEUR
    titre.par.fontsizex = 20
    titre.par.alignx, titre.par.aligny = 'left', 'top'
    titre.par.bgalpha = 0
    titre.par.positionunit = 'pixels'
    titre.par.position1, titre.par.position2 = x, -y
    fusion.inputConnectors[rang].connect(titre)
    textes.append(titre)
fusion.cook(force=True)
fusion.save(project.folder + '/pont/etiquettes.png')
for noeud in textes + [fusion]:
    noeud.destroy()
print('Étiquettes écrites dans pont/etiquettes.png')
