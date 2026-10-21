import glob
import os

# Compromis par défaut : 1,7 fois moins de pixels que 1024×832, deux fois plus de détail que 512×512.
# Pour une autre taille (multiples de 64), écrire dans le Textport avant le exec : RESOLUTION = (1024, 832)
LARGEUR, HAUTEUR = globals().get('RESOLUTION', (768, 640))

sd = op('/project1/StreamDiffusionTD')
dossier_moteurs = sd.par.Enginefolder.eval()
actuelle = (int(sd.par.Width.eval()), int(sd.par.Height.eval()))
cible = (LARGEUR, HAUTEUR)


def archive(dossier, taille):
    return f'{dossier}@{taille[0]}x{taille[1]}'


# Le nom du dossier d'un moteur ne contient pas la résolution : changer de taille forçait une recompilation
# et écrasait l'ancien moteur. Ici, chaque moteur est archivé avec sa résolution, et le retour en arrière
# remet simplement l'archive en place, sans recompiler.
configs = [d for d in glob.glob(os.path.join(dossier_moteurs, '**', 'sd-turbo--*'), recursive=True)
           if os.path.isdir(d) and '@' not in os.path.basename(d)]
faits = []
if actuelle == cible:
    print(f'StreamDiffusionTD est déjà en {LARGEUR}×{HAUTEUR}.')
else:
    try:
        for dossier in configs:
            if os.path.exists(archive(dossier, actuelle)):
                raise FileExistsError(f'une archive {actuelle[0]}×{actuelle[1]} existe déjà pour {os.path.basename(dossier)}')
            os.rename(dossier, archive(dossier, actuelle))
            faits.append((archive(dossier, actuelle), dossier))
            if os.path.isdir(archive(dossier, cible)):
                os.rename(archive(dossier, cible), dossier)
                faits.append((dossier, archive(dossier, cible)))
    except OSError as erreur:
        for source, destination in reversed(faits):
            os.rename(source, destination)
        faits = []
        print('Changement annulé :', erreur)
        print('Clique sur Stop Stream dans StreamDiffusionTD, puis relance ce script.')
    else:
        for par, valeur in (('Width', LARGEUR), ('Height', HAUTEUR)):
            getattr(sd.par, par).mode = ParMode.CONSTANT
            getattr(sd.par, par).val = valeur
        print(f'Résolution : {actuelle[0]}×{actuelle[1]} -> {LARGEUR}×{HAUTEUR}')
        for dossier in configs:
            pret = os.path.isfile(os.path.join(dossier, 'unet.engine'))
            print(' ', os.path.basename(dossier), ':', 'moteur déjà prêt' if pret else 'moteur à construire au prochain Start Stream (environ 8 min)')
        print(f'Ancien moteur gardé sous « @{actuelle[0]}x{actuelle[1]} ». Pour y revenir sans recompiler, écrire RESOLUTION = ({actuelle[0]}, {actuelle[1]}) dans le Textport, puis relancer ce script.')
print('Moteurs trouvés dans', dossier_moteurs, ':', [os.path.basename(d) for d in configs] or 'aucun')
