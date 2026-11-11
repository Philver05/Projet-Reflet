"""Vérifications de la première séance du portage « lignes » (plan de portage, section 6).

Le script ne modifie rien dans le réseau : il lit, copie le fichier du projet et écrit un rapport.
À lancer dans le Textport APRÈS avoir enregistré le projet (Ctrl+S) :

exec(open(project.folder + '/verif_setup.py', encoding='utf-8').read())
"""

import datetime
import hashlib
import os
import shutil
import subprocess
import sys

import td

COPIER_LE_PROJET = True
DOSSIER_SAUVEGARDES = project.folder + '/sauvegardes'
FICHIER_RAPPORT = project.folder + '/verif_resultat.txt'
NOEUDS_ATTENDUS = ['camera_1', 'aligne', 'sub1', 'null1', 'MotionMask', 'StreamDiffusionTD', 'gel', 'comp2', 'halo', 'sortie', 'window1']
TYPES_UTILES = ['blobtrackTOP', 'glslTOP', 'feedbackTOP', 'scriptCHOP', 'choptoTOP', 'renderTOP', 'constantMAT', 'glslMAT']

DOSSIER_PERSONNEL = os.path.expanduser('~').replace('\\', '/')

reseau = op('/project1')
rapport = []


def masquer_le_dossier_personnel(texte):
    """Le dossier de l'utilisateur porte son identifiant : il ne doit pas partir dans le rapport."""
    return texte.replace(DOSSIER_PERSONNEL, '~')


def noter(titre, valeur):
    rapport.append(masquer_le_dossier_personnel(f'{titre} : {valeur}'))


def essayer(titre, lecture):
    """Note le résultat d'une lecture, ou l'erreur, sans jamais arrêter le script."""
    try:
        noter(titre, lecture())
    except Exception as erreur:
        noter(titre, f'ERREUR ({type(erreur).__name__} : {erreur})')


def lire_version_de(module):
    return __import__(module).__version__


def lire_carte_graphique():
    commande = ['nvidia-smi', '--query-gpu=name,memory.total,memory.used', '--format=csv,noheader']
    return subprocess.run(commande, capture_output=True, text=True, timeout=8).stdout.strip() or 'aucune réponse'


def decrire_moniteurs():
    return [f'{m.index} : {m.width}x{m.height}' + (' (principal)' if m.isPrimary else '') for m in monitors]


def decrire_noeud(nom):
    noeud = op('/project1/' + nom)
    if noeud is None:
        return 'ABSENT'
    taille = f', {noeud.width}x{noeud.height}' if noeud.isTOP else ''
    return f'{noeud.OPType}{taille}'


def lister_parametres(noeud, motifs):
    noms = []
    for motif in motifs:
        noms.extend(p.name for p in noeud.pars(motif))
    return sorted(set(noms))


def examiner_type(nom_type, motifs):
    """Crée un nœud d'essai, relève les noms de paramètres qui nous intéressent, puis le détruit."""
    essai = reseau.create(getattr(td, nom_type), 'verif_essai')
    try:
        return lister_parametres(essai, motifs)
    finally:
        essai.destroy()


def lire_formats_glsl():
    essai = reseau.create(td.glslTOP, 'verif_essai')
    try:
        return list(essai.par.format.menuNames)
    finally:
        essai.destroy()


def calculer_empreinte(chemin):
    with open(chemin, 'rb') as fichier:
        return hashlib.md5(fichier.read()).hexdigest()


def copier_le_projet():
    """Copie le .toe tel qu'il est sur le disque, sous un nom que git n'ignore pas."""
    origine = project.folder + '/' + project.name
    os.makedirs(DOSSIER_SAUVEGARDES, exist_ok=True)
    date = datetime.date.today().isoformat()
    copie = f'{DOSSIER_SAUVEGARDES}/avant-lignes-{project.name.replace(".", "-")}-{date}.toe'
    shutil.copy2(origine, copie)
    identique = calculer_empreinte(origine) == calculer_empreinte(copie)
    return f'{copie} ({os.path.getsize(copie) // 1024} Ko, {"identique" if identique else "DIFFÉRENTE"} de l\'original)'


rapport.append('=== Logiciels ===')
essayer('Projet ouvert', lambda: f'{project.name} dans {project.folder}')
essayer('TouchDesigner', lambda: f'{app.version} build {app.build} sur {app.osName}')
essayer('Python', lambda: sys.version.split()[0])
essayer('NumPy (attendu 2.1.2)', lambda: lire_version_de('numpy'))
essayer('OpenCV (cv2)', lambda: lire_version_de('cv2'))
essayer('Cadence du projet (attendu 60)', lambda: project.cookRate)

rapport.append('=== Matériel ===')
essayer('Carte graphique', lire_carte_graphique)
essayer('Moniteurs', decrire_moniteurs)

rapport.append('=== Réseau existant ===')
for nom in NOEUDS_ATTENDUS:
    essayer(nom, lambda nom=nom: decrire_noeud(nom))
essayer('Image envoyée au projecteur (window1.winop)', lambda: op('/project1/window1').par.winop.eval())
essayer('Paramètres de version de StreamDiffusionTD',
        lambda: {p.name: p.eval() for p in op('/project1/StreamDiffusionTD').pars('*ersion*')})

rapport.append('=== Opérateurs disponibles ===')
for nom_type in TYPES_UTILES:
    noter(nom_type, 'présent' if hasattr(td, nom_type) else 'ABSENT')

rapport.append('=== Noms de paramètres à confirmer pour les prochains scripts ===')
essayer('GLSL TOP, formats de pixels', lire_formats_glsl)
essayer('GLSL TOP, vecteurs et uniformes', lambda: examiner_type('glslTOP', ['vec0*', 'uniname0*', 'value0*', 'const0*']))
essayer('GLSL TOP, filtre et bords des entrées', lambda: examiner_type('glslTOP', ['*extend*', '*filter*', '*resolution*', 'outputaspect']))
essayer('Feedback TOP, remise à zéro', lambda: examiner_type('feedbackTOP', ['*reset*', '*top*']))
essayer('Constant MAT, mélange', lambda: examiner_type('constantMAT', ['*blend*', '*depth*']))
essayer('Script CHOP, cuisson', lambda: examiner_type('scriptCHOP', ['*cook*', '*time*', 'callbacks']))

rapport.append('=== Sauvegarde ===')
if COPIER_LE_PROJET:
    essayer('Copie du projet', copier_le_projet)

with open(FICHIER_RAPPORT, 'w', encoding='utf-8') as fichier:
    fichier.write('\n'.join(rapport) + '\n')

print('\n'.join(rapport))
print('Rapport écrit dans :', masquer_le_dossier_personnel(FICHIER_RAPPORT))
