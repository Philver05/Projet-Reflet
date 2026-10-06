DELAI_MS = 8000
OUVRIR_PROJECTEUR = False

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')
fenetre = op('/project1/window1')

manquants = []


def obtenir(nom, type_op):
    return op('/project1/' + nom) or reseau.create(type_op, nom)


def regler(noeud, nom, valeur):
    par = getattr(noeud.par, nom, None)
    if par is None:
        manquants.append(f'{noeud.name}.{nom}')
        return
    par.mode = ParMode.CONSTANT
    par.val = valeur


candidats = [p.name for p in sd.pars('*tart*') if p.isPulse]
bouton = 'Startstream' if 'Startstream' in candidats else (candidats[0] if candidats else None)

lignes = ['def onStart():']
if bouton:
    # Délai : l'extension de StreamDiffusionTD doit avoir fini de s'initialiser avant qu'on lance le stream
    lignes.append(f'    run("op(\'/project1/StreamDiffusionTD\').par.{bouton}.pulse()", delayMilliSeconds={DELAI_MS})')
if OUVRIR_PROJECTEUR and getattr(fenetre.par, 'winopen', None) is not None:
    lignes.append(f'    run("op(\'/project1/window1\').par.winopen.pulse()", delayMilliSeconds={DELAI_MS + 2000})')
lignes.append('    return')

demarrage = obtenir('demarrage', executeDAT)
demarrage.text = '\n'.join(lignes) + '\n'
regler(demarrage, 'active', True)
regler(demarrage, 'start', True)
demarrage.nodeX = sd.nodeX
demarrage.nodeY = sd.nodeY + 250

if bouton:
    getattr(sd.par, bouton).pulse()

print('Boutons de démarrage trouvés :', candidats)
print('Bouton utilisé :', bouton or 'AUCUN, à régler à la main')
print('Code au démarrage :')
print(demarrage.text)
print('Paramètres introuvables :', manquants or 'aucun')
