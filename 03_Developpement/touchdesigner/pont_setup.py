"""Le pont : TouchDesigner exécute les commandes déposées dans pont/commande.py et écrit la réponse dans pont/sortie.txt.

Claude pilote ainsi TouchDesigner sans que personne ne colle de commande (pont/td.sh < commande.py).
reflet_mac.toe contient déjà ce pont. Ce script sert à le réparer, dans le Textport :

exec(open(project.folder + '/pont_setup.py', encoding='utf-8').read())
"""

DOSSIER_DU_PONT = project.folder + '/pont/'

CODE_DU_GUETTEUR = '''import os, io, traceback, contextlib

DOSSIER = %r


def onFrameStart(frame):
    if absTime.frame %% 15:
        return
    chemin = DOSSIER + 'commande.py'
    if not os.path.exists(chemin):
        return
    code = open(chemin, encoding='utf-8').read()
    os.remove(chemin)
    tampon = io.StringIO()
    try:
        with contextlib.redirect_stdout(tampon):
            # Copie des globales : une commande ne peut pas écraser DOSSIER
            exec(code, dict(globals()))
    except BaseException:
        tampon.write(traceback.format_exc())
    with open(DOSSIER + 'sortie.txt', 'w', encoding='utf-8') as fichier:
        fichier.write(tampon.getvalue() or '(aucune sortie)')
    return
''' % DOSSIER_DU_PONT

racine = op('/project1')
ancien = racine.op('pont')
if ancien is not None:
    ancien.destroy()
boite = racine.create(baseCOMP, 'pont')
boite.nodeX, boite.nodeY = 300, -500
guetteur = boite.create(executeDAT, 'guetteur')
guetteur.text = CODE_DU_GUETTEUR
guetteur.par.framestart = True
guetteur.par.active = True
print('Pont ouvert sur', DOSSIER_DU_PONT)
