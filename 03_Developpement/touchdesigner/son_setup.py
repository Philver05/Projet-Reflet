SEUIL_MIN = 0.05
ECART_CLAP = 0.3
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

# Un clap dure une dizaine de millisecondes : le pic de l'échantillon le capte, une moyenne l'écraserait
niveau = obtenir('son_niveau', analyzeCHOP)
niveau.inputConnectors[0].connect(micro)
fonction = getattr(niveau.par, 'function', None)
pic = None
if fonction is not None:
    pic = 'maximum' if 'maximum' in fonction.menuNames else choisir(fonction, ('max',))
if pic:
    regler(niveau, 'function', pic)

# Montée instantanée, descente lente : l'éclat suit le clap tout de suite puis retombe en DESCENTE secondes
impulsion = obtenir('son_impulsion', lagCHOP)
impulsion.inputConnectors[0].connect(niveau)
regler(impulsion, 'lag1', 0)
regler(impulsion, 'lag2', DESCENTE)

# Le seuil part du bruit ambiant mesuré au lancement : rester silencieux pendant que le script tourne
niveau.cook(force=True)
bruit = abs(float(niveau[0].eval())) if niveau.numChans else 0.0
SEUIL_BAS = max(3 * bruit, SEUIL_MIN)
SEUIL_HAUT = SEUIL_BAS + ECART_CLAP

force = obtenir('son_force', mathCHOP)
force.inputConnectors[0].connect(impulsion)
regler(force, 'fromrange1', SEUIL_BAS)
regler(force, 'fromrange2', SEUIL_HAUT)
regler(force, 'torange1', 0)
regler(force, 'torange2', 1)

for i, noeud in enumerate((micro, niveau, impulsion, force)):
    noeud.nodeX = energie.nodeX - 450 + 150 * i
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
print(f'Bruit ambiant {bruit:.3f} : force du son de 0 à {SEUIL_BAS:.2f} jusqu\'à 1 à {SEUIL_HAUT:.2f}')
print('Poids des prompts reliés au son :', modifies, 'sur', sd.seq.Promptdict.numBlocks, '(0 si déjà fait)')
print('Paramètres introuvables :', manquants or 'aucun')

# Le pollen lit son_force pour les pétales : on le reconstruit maintenant que son_force existe
print('--- Reconstruction du pollen ---')
exec(open(project.folder + '/pollen_setup.py', encoding='utf-8').read(), globals())
