# La cohérence V2V réutilise l'attention des Cattmaxframes dernières images : à 3 ou 4 images par seconde,
# 4 images de mémoire font qu'une nouvelle forme met plus d'une seconde à s'imposer. 1 image garde la cohérence
# entre deux images voisines avec le moins d'inertie possible. Depuis l'entrée stable (entree_setup.py, 21 oct),
# 2 images lissent le rendu sans trop d'inertie. Pour revenir : MEMOIRE = 4.
MEMOIRE = globals().get('MEMOIRE', 2)

sd = op('/project1/StreamDiffusionTD')
reglages = {'Cattmaxframes': MEMOIRE, 'Cattinterval': 1, 'Debugmode': False}

for nom, valeur in reglages.items():
    par = getattr(sd.par, nom, None)
    if par is None:
        print(nom, ': paramètre introuvable')
        continue
    avant = par.eval()
    par.mode = ParMode.CONSTANT
    par.val = valeur
    print(f'{nom} : {avant} -> {par.eval()}')

print('Cattmaxframes et Cattinterval s\'appliquent tout de suite. Debugmode prend effet au prochain Start Stream.')
