fenetre = op('/project1/window1')
manquants = []


def par_par_libelle(libelle):
    # Les noms internes de la Window COMP varient selon les versions : on cherche par le libellé affiché dans le panneau
    for par in fenetre.pars():
        if par.label.strip().lower() == libelle.lower():
            return par
    manquants.append(libelle)
    return None


ecran = int(fenetre.par.display.eval()) if getattr(fenetre.par, 'display', None) is not None else 0
print('Écrans vus par TouchDesigner :')
for i, moniteur in enumerate(monitors):
    print(f'  {i} : {moniteur.width}×{moniteur.height}', '(principal)' if moniteur.isPrimary else '')
moniteur = monitors[ecran] if ecran < len(monitors) else monitors[0]

# Remplir l'écran choisi : avec l'option « Fill » si elle existe, sinon avec la taille exacte de cet écran
taille = par_par_libelle('Opening Size')
remplir = None
if taille is not None:
    remplir = next((nom for nom, etiquette in zip(taille.menuNames, taille.menuLabels) if etiquette.strip().lower() == 'fill'), None)
    if remplir is None:
        remplir = next((nom for nom, etiquette in zip(taille.menuNames, taille.menuLabels) if etiquette.strip().lower().startswith('fill')), None)
if remplir:
    taille.mode = ParMode.CONSTANT
    taille.val = remplir
else:
    for libelle, valeur in (('Width', moniteur.width), ('Height', moniteur.height)):
        par = par_par_libelle(libelle)
        if par is not None:
            par.mode = ParMode.CONSTANT
            par.val = valeur

bordures = par_par_libelle('Borders')
if bordures is not None:
    bordures.mode = ParMode.CONSTANT
    bordures.val = False

# La nouvelle taille ne s'applique qu'à l'ouverture : on ferme puis on rouvre la fenêtre
fermer = par_par_libelle('Close')
ouvrir = par_par_libelle('Open')
if fermer is not None and ouvrir is not None:
    fermer.pulse()
    run(f"op('{fenetre.path}').par.{ouvrir.name}.pulse()", delayFrames=10)

print('Fenêtre sur l\'écran', ecran, ':', f'option « {remplir} »' if remplir else f'{moniteur.width}×{moniteur.height}')
print('Options de « Opening Size » :', list(taille.menuLabels) if taille is not None else 'paramètre introuvable')
print('Paramètres introuvables :', manquants or 'aucun')
