reseau = op('/project1')


def obtenir(nom, type_op):
    noeud = op('/project1/' + nom)
    if noeud is not None and not isinstance(noeud, type_op):
        noeud.destroy()
        noeud = None
    return noeud or reseau.create(type_op, nom)


# Deux moyennes lues à chaque image : la sortie brute de l'IA (pour compter ses images) et comp2 (la végétation visible).
# Un Select TOP va chercher out1 à l'intérieur de StreamDiffusionTD, car un fil ne peut pas traverser un COMP.
selection = obtenir('mesure_sd_selection', selectTOP)
selection.par.top = '/project1/StreamDiffusionTD/out1'
for nom, source in (('mesure_sd', selection), ('mesure_vegetation', op('/project1/comp2'))):
    analyse = obtenir(nom + '_analyse', analyzeTOP)
    analyse.inputConnectors[0].connect(source)
    # En 8 bits, une moyenne presque noire est arrondie et ne bouge plus : même piège que pour l'énergie
    analyse.par.format = 'rgba32float'
    lecture = obtenir(nom, toptoCHOP)
    lecture.par.top = analyse.name

module = obtenir('latence_mesure', textDAT)
module.text = open(project.folder + '/latence_mesure.py', encoding='utf-8').read()

camera = op('/project1/camera_1')
for i, nom in enumerate(('mesure_sd_selection', 'mesure_sd_analyse', 'mesure_sd', 'mesure_vegetation_analyse', 'mesure_vegetation', 'latence_mesure')):
    noeud = op('/project1/' + nom)
    noeud.nodeX = camera.nodeX + 150 * i
    noeud.nodeY = camera.nodeY - 600

module.module.demarrer()
