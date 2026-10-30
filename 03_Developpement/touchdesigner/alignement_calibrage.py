import numpy as np

ATTENTE = 45
BLOC = 8
CONTRASTE_MIN = 0.08
MODULE = '/project1/aligne_calibrage'

MIRES = (('noir', 0), ('blanc', 1), ('haut_gauche', 2), ('haut_droit', 3))
NOMS_COINS = ('haut_gauche', 'haut_droit', 'bas_droit', 'bas_gauche')
COINS_PROJECTEUR = ((0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))

CORPS_MIRE = '''out vec4 fragColor;
void main()
{
    vec2 uv = vUV.st;
    float valeur = 0.0;
    if (MODE == 1) valeur = 1.0;
    if (MODE == 2) valeur = step(uv.x, 0.5) * step(0.5, uv.y);
    if (MODE == 3) valeur = step(0.5, uv.x) * step(0.5, uv.y);
    fragColor = TDOutputSwizzle(vec4(vec3(valeur), 1.0));
}
'''

CORPS_ALIGNE = '''out vec4 fragColor;
void main()
{
    vec3 p = H * vec3(vUV.st, 1.0);
    vec2 camera = p.xy / p.z;
    float dedans = step(0.0, camera.x) * step(camera.x, 1.0) * step(0.0, camera.y) * step(camera.y, 1.0);
    vec3 couleur = texture(sTD2DInputs[0], clamp(camera, 0.0, 1.0)).rgb * dedans;
    fragColor = TDOutputSwizzle(vec4(couleur, 1.0));
}
'''


# Calcul pur, sans TouchDesigner : testable hors du logiciel. Les tableaux ont leur ligne 0 en bas, comme vUV.

def blocs(image):
    luminance = image[..., :3].mean(axis=2)
    h = luminance.shape[0] // BLOC * BLOC
    w = luminance.shape[1] // BLOC * BLOC
    return luminance[:h, :w].reshape(h // BLOC, BLOC, w // BLOC, BLOC).mean(axis=(1, 3))


def points_uv(masque):
    lignes, colonnes = np.nonzero(masque)
    h, w = masque.shape
    return np.stack(((colonnes + 0.5) / w, (lignes + 0.5) / h), axis=1)


def coins_extremes(points):
    u, v = points[:, 0], points[:, 1]
    return [points[np.argmin(u + v)], points[np.argmax(u - v)], points[np.argmax(u + v)], points[np.argmax(v - u)]]


def associer(coins, centre_haut_gauche, centre_haut_droit):
    distances = lambda centre: [float(np.hypot(*(coin - centre))) for coin in coins]
    i_hg = int(np.argmin(distances(centre_haut_gauche)))
    i_hd = int(np.argmin(distances(centre_haut_droit)))
    pas = (i_hd - i_hg) % 4
    if pas not in (1, 3):
        raise ValueError('les deux mires de coin ne tombent pas sur deux coins voisins de la projection')
    return [coins[(i_hg + k * pas) % 4] for k in range(4)]


def homographie(source, cible):
    lignes, valeurs = [], []
    for (x, y), (u, v) in zip(source, cible):
        lignes.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        valeurs.append(u)
        lignes.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        valeurs.append(v)
    h = np.linalg.solve(np.array(lignes, float), np.array(valeurs, float))
    return np.append(h, 1.0).reshape(3, 3)


def projeter(H, uv):
    p = np.c_[uv, np.ones(len(uv))] @ H.T
    return p[:, :2] / p[:, 2:3]


def echantillonner(carte, uv):
    h, w = carte.shape
    colonnes = np.floor(uv[:, 0] * w).astype(int)
    lignes = np.floor(uv[:, 1] * h).astype(int)
    dedans = (colonnes >= 0) & (colonnes < w) & (lignes >= 0) & (lignes < h)
    valeurs = np.zeros(len(uv))
    valeurs[dedans] = carte[lignes[dedans], colonnes[dedans]]
    return valeurs


def calibrer(captures):
    blanc = captures['blanc'] - captures['noir']
    contraste = float(np.percentile(blanc, 99.5))
    if contraste < CONTRASTE_MIN:
        raise ValueError(f'contraste trop faible ({contraste:.3f}) : la caméra ne voit pas assez la projection')
    # Seuil à mi-hauteur du contraste mesuré : indépendant de la puissance du projecteur et de la lumière ambiante
    seuil = 0.5 * contraste
    zone = blanc > seuil
    centres = []
    for nom in ('haut_gauche', 'haut_droit'):
        marque = points_uv((captures[nom] - captures['noir']) > seuil)
        if len(marque) == 0:
            raise ValueError(f'mire {nom} introuvable dans l\'image de la caméra')
        centres.append(marque.mean(axis=0))
    coins_camera = associer(coins_extremes(points_uv(zone)), *centres)
    H = homographie(COINS_PROJECTEUR, coins_camera)

    grille = np.stack(np.meshgrid(np.linspace(0.05, 0.95, 18), np.linspace(0.05, 0.95, 18)), -1).reshape(-1, 2)
    couverture = float(echantillonner(zone.astype(float), projeter(H, grille)).mean())
    marque_hg = ((captures['haut_gauche'] - captures['noir']) > seuil).astype(float)
    dans_hg = (grille[:, 0] < 0.5) & (grille[:, 1] > 0.5)
    orientation = bool(echantillonner(marque_hg, projeter(H, grille[dans_hg])).mean() > 0.8
                       and echantillonner(marque_hg, projeter(H, grille[~dans_hg])).mean() < 0.2)
    return H, coins_camera, couverture, orientation, contraste


# Partie TouchDesigner : affichage des mires, captures espacées de ATTENTE images, écriture du shader

etat = {'captures': {}, 'fenetre': None}


def _op(nom):
    return op('/project1/' + nom)


def ecrire_alignement(H):
    valeurs = ', '.join(f'{H[ligne, colonne]:.8f}' for colonne in range(3) for ligne in range(3))
    _op('aligne_code').text = f'#define H mat3({valeurs})\n' + CORPS_ALIGNE


def afficher_mire(mode):
    _op('aligne_mire_code').text = f'#define MODE {mode}\n' + CORPS_MIRE


def lancer():
    etat['captures'] = {}
    fenetre = _op('window1')
    etat['fenetre'] = fenetre.par.winop.eval()
    fenetre.par.winop = 'aligne_mire'
    print('Calibrage lancé : reste hors du champ de la caméra pendant une quinzaine de secondes')
    _afficher(0)


def _afficher(i):
    afficher_mire(MIRES[i][1])
    run(f"op('{MODULE}').module.capturer({i})", delayFrames=ATTENTE)


def capturer(i):
    etat['captures'][MIRES[i][0]] = blocs(_op('camera_1').numpyArray())
    if i + 1 < len(MIRES):
        _afficher(i + 1)
    else:
        terminer()


def terminer():
    _op('window1').par.winop = etat['fenetre'] or 'sortie'
    # Les 4 captures (réduites par blocs, quelques Ko) partent avec Fin de seance.bat : un échec s'analyse hors de l'école
    np.savez(project.folder + '/calibrage_captures.npz', **etat['captures'])
    try:
        H, coins, couverture, orientation, contraste = calibrer(etat['captures'])
    except ValueError as erreur:
        print('Calibrage annulé :', erreur, '. L\'alignement précédent est conservé.')
        return
    ecrire_alignement(H)
    table = _op('aligne_coins')
    table.clear()
    table.appendRow(['coin', 'u', 'v'])
    for nom, (u, v) in zip(NOMS_COINS, coins):
        table.appendRow([nom, f'{u:.4f}', f'{v:.4f}'])
    print(f'Calibrage terminé : contraste {contraste:.2f}, couverture {couverture:.0%}, orientation',
          'vérifiée' if orientation else 'DOUTEUSE (mires de coin mal vues, relancer le calibrage)')
    for nom, (u, v) in zip(NOMS_COINS, coins):
        print(f'  {nom} : u {u:.3f}, v {v:.3f}')
    print('Fais Ctrl+S pour garder ce calibrage dans le projet.')


def reinitialiser():
    ecrire_alignement(np.eye(3))
    print('Alignement remis à zéro : la caméra passe sans transformation')
