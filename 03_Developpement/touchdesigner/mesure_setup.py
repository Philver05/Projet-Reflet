"""Relève ce que le projet demande à la machine, pour comparer l'ancienne et la nouvelle direction.

Le script ajoute un seul nœud léger (un Perform CHOP) et écrit chaque relevé dans mesures.csv.
À lancer une fois dans le Textport :

exec(open(project.folder + '/mesure_setup.py', encoding='utf-8').read())

Puis, pour chaque situation à comparer, attendre dix secondes et taper par exemple :

relever('ancien rendu, IA en marche')
relever('ancien rendu, IA arretee')
relever('nouveau rendu, IA arretee')
"""

import csv
import datetime
import os
import subprocess

import td

FICHIER_MESURES = project.folder + '/mesures.csv'
COLONNES = ['date', 'situation', 'memoire_utilisee_mo', 'memoire_totale_mo', 'charge_carte_pourcent',
            'puissance_watts', 'images_par_seconde', 'image_affichee']

reseau = op('/project1')
compteur = op('/project1/mesure_cadence') or reseau.create(td.performCHOP, 'mesure_cadence')


def lire_carte_graphique():
    """Renvoie la mémoire utilisée, la mémoire totale, la charge et la puissance de la carte graphique."""
    commande = ['nvidia-smi', '--query-gpu=memory.used,memory.total,utilization.gpu,power.draw',
                '--format=csv,noheader,nounits']
    reponse = subprocess.run(commande, capture_output=True, text=True, timeout=8).stdout.strip()
    return [valeur.strip() for valeur in reponse.split(',')]


def lire_cadence():
    canal = compteur.chan('fps')
    return round(canal.eval(), 1) if canal is not None else 'inconnue'


def relever(situation):
    """Ajoute une ligne à mesures.csv avec l'état de la machine à cet instant."""
    fenetre = op('/project1/window1')
    ligne = [datetime.datetime.now().isoformat(timespec='seconds'), situation, *lire_carte_graphique(),
             lire_cadence(), fenetre.par.winop.eval() if fenetre is not None else 'inconnue']
    nouveau = not os.path.exists(FICHIER_MESURES)
    with open(FICHIER_MESURES, 'a', newline='', encoding='utf-8') as fichier:
        ecrivain = csv.writer(fichier, delimiter=';')
        if nouveau:
            ecrivain.writerow(COLONNES)
        ecrivain.writerow(ligne)
    print(dict(zip(COLONNES, ligne)))


print("Prêt. Tape relever('description de la situation') pour chaque relevé.")
