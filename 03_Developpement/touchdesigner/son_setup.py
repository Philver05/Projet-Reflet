# Détection par la forme du son (21 oct) : un clap est bref et riche en aigus, une voix ou une musique monte plus
# lentement et reste plus grave. On garde les aigus, puis on compare chaque pic au fond sonore des dernières secondes.
# 10 000 Hz : valeur active lors du test en classe du 21 oct (claps 116 fois au-dessus du bruit, voix presque ignorées)
COUPURE = 10000
FOND = 1.5
FACTEUR = 1.5
SEUIL_BAS = 0.02
SEUIL_HAUT = 0.2
DESCENTE = 2.5
MOTS_MICRO = ('c505', 'logitech')

reseau = op('/project1')
sd = op('/project1/StreamDiffusionTD')
energie = op('/project1/energie')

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


def choisir(par, mots):
    if par is None:
        return None
    for nom, etiquette in zip(par.menuNames, par.menuLabels):
        if any(mot in (nom + ' ' + etiquette).lower() for mot in mots):
            return nom
    return None


micro = obtenir('son_micro', audiodeviceinCHOP)
regler(micro, 'active', True)
appareil = choisir(getattr(micro.par, 'device', None), MOTS_MICRO)
if appareil:
    regler(micro, 'device', appareil)


def par_par_libelle(noeud, mot, exclure=None):
    for par in noeud.pars():
        libelle = par.label.lower()
        if mot in libelle and not (exclure and exclure in libelle):
            return par
    return None


# Filtre passe-haut : les noms internes de l'Audio Filter CHOP ne sont pas vérifiés, on cherche par libellé
aigus = obtenir('son_aigus', audiofilterCHOP)
aigus.inputConnectors[0].connect(micro)
filtre = par_par_libelle(aigus, 'filter')
reglage_filtre = 'introuvable'
if filtre is not None and filtre.isMenu:
    passe_haut = next((n for n, e in zip(filtre.menuNames, filtre.menuLabels) if 'high' in e.lower() and 'shelf' not in e.lower()), None)
    if passe_haut:
        filtre.val = passe_haut
        reglage_filtre = passe_haut
# Trois paramètres ont « cutoff » dans leur libellé : le menu des unités, une valeur en 10^x et la valeur en Hz.
# Avec les unités en fréquence, c'est « Filter Cutoff (Hz) » qui agit : on le choisit en priorité
candidats = [par for par in aigus.pars() if 'cutoff' in par.label.lower()]
unites = next((par for par in candidats if par.isMenu), None)
if unites is not None:
    hertz = next((n for n, e in zip(unites.menuNames, unites.menuLabels) if 'hz' in e.lower() or 'freq' in e.lower()), None)
    if hertz:
        unites.val = hertz
en_hertz = [par for par in candidats if par.isNumber and '(hz)' in par.label.lower()]
coupure = next(iter(en_hertz), None) or next((par for par in candidats if par.isNumber and 'log' not in par.label.lower()), None)
if coupure is not None:
    coupure.val = COUPURE
    reglage_filtre += f', {coupure.label} = {coupure.eval()}'
else:
    reglage_filtre += ', coupure non réglée'
print('Paramètres « cutoff » du filtre :', [(par.label, par.eval()) for par in candidats])

# Un clap dure une dizaine de millisecondes : le pic de l'échantillon le capte, une moyenne l'écraserait
niveau = obtenir('son_niveau', analyzeCHOP)
niveau.inputConnectors[0].connect(aigus)
fonction = getattr(niveau.par, 'function', None)
pic = None
if fonction is not None:
    pic = 'maximum' if 'maximum' in fonction.menuNames else choisir(fonction, ('max',))
if pic:
    regler(niveau, 'function', pic)

# Fond sonore : le niveau lissé sur FOND secondes. Il monte avec les voix de la salle, pas avec un clap isolé
fond = obtenir('son_fond', lagCHOP)
fond.inputConnectors[0].connect(niveau)
regler(fond, 'lag1', FOND)
regler(fond, 'lag2', FOND)

# Écart au fond : seul ce qui dépasse FACTEUR fois le fond compte comme un clap
ecart = obtenir('son_ecart', constantCHOP)
regler(ecart, 'name0', 'ecart')
ecart.par.value0.expr = (f"max(0.0, abs(op('/project1/son_niveau')[0].eval()) - "
                         f"{FACTEUR} * abs(op('/project1/son_fond')[0].eval()))")
ecart.par.value0.mode = ParMode.EXPRESSION

# Montée instantanée, descente lente : l'éclat suit le clap tout de suite puis retombe en DESCENTE secondes
impulsion = obtenir('son_impulsion', lagCHOP)
impulsion.inputConnectors[0].connect(ecart)
regler(impulsion, 'lag1', 0)
regler(impulsion, 'lag2', DESCENTE)

force = obtenir('son_force', mathCHOP)
force.inputConnectors[0].connect(impulsion)
regler(force, 'fromrange1', SEUIL_BAS)
regler(force, 'fromrange2', SEUIL_HAUT)
regler(force, 'torange1', 0)
regler(force, 'torange2', 1)

for i, noeud in enumerate((micro, aigus, niveau, fond, ecart, impulsion, force)):
    noeud.nodeX = energie.nodeX - 900 + 150 * i
    noeud.nodeY = energie.nodeY - 150

# Un clap pousse l'énergie au maximum le temps de la descente : les poids des prompts basculent vers les fleurs
ANCIEN = "op('/project1/energie')[0].eval()"
NOUVEAU = "max(op('/project1/energie')[0].eval(), op('/project1/son_force')[0].eval())"
modifies = 0
for i in range(sd.seq.Promptdict.numBlocks):
    poids = getattr(sd.par, 'Promptdict%dweight' % i)
    if 'son_force' not in poids.expr and ANCIEN in poids.expr:
        poids.expr = poids.expr.replace(ANCIEN, NOUVEAU)
        modifies += 1

print('Micros vus :', list(micro.par.device.menuLabels) if getattr(micro.par, 'device', None) is not None else 'paramètre device absent')
print('Micro utilisé :', micro.par.device.eval() if getattr(micro.par, 'device', None) is not None else '?', '(à choisir dans la liste si ce n\'est pas la C505)')
print('Fonction de son_niveau :', pic or 'AUCUNE trouvée, à régler sur le maximum')
print('Filtre passe-haut :', reglage_filtre)
print(f'Force du son : 0 sous un écart de {SEUIL_BAS}, 1 dès {SEUIL_HAUT} (son_verif_setup.py recale ces seuils)')
print('Poids des prompts reliés au son :', modifies, 'sur', sd.seq.Promptdict.numBlocks, '(0 si déjà fait)')
print('Paramètres introuvables :', manquants or 'aucun')

# Le pollen lit son_force pour les pétales : on le reconstruit maintenant que son_force existe
print('--- Reconstruction du pollen ---')
exec(open(project.folder + '/pollen_setup.py', encoding='utf-8').read(), globals())
