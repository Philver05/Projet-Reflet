# Lancer avec le Python de TouchDesigner, qui contient numpy :
# Depuis le dossier touchdesigner : "C:\Program Files\Derivative\TouchDesigner\bin\python.exe" tests\test_alignement.py
import importlib.util, numpy as np, sys
import pathlib
spec = importlib.util.spec_from_file_location('cal', pathlib.Path(__file__).resolve().parent.parent / 'alignement_calibrage.py')
cal = importlib.util.module_from_spec(spec); spec.loader.exec_module(cal)
rng = np.random.default_rng(1)
H_IMG, W_IMG = 720, 1280

def motif(mode, u, v):
    dedans = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    if mode == 0: m = np.zeros_like(u)
    elif mode == 1: m = np.ones_like(u)
    elif mode == 2: m = ((u <= 0.5) & (v >= 0.5)).astype(float)
    else: m = ((u >= 0.5) & (v >= 0.5)).astype(float)
    return m * dedans

def simuler(G, mode, ambiant):
    lignes, colonnes = np.mgrid[0:H_IMG, 0:W_IMG]
    cam = np.stack(((colonnes + 0.5) / W_IMG, (lignes + 0.5) / H_IMG), -1).reshape(-1, 2)
    proj = cal.projeter(np.linalg.inv(G), cam)
    val = ambiant + 0.6 * motif(mode, proj[:, 0], proj[:, 1]) + rng.normal(0, 0.03, len(cam))
    img = np.zeros((H_IMG, W_IMG, 4), np.float32)
    img[..., :3] = val.reshape(H_IMG, W_IMG)[..., None]
    img[..., 3] = 1
    return img

vrais = {'normal': [(0.22, 0.80), (0.81, 0.84), (0.86, 0.17), (0.15, 0.12)]}
vrais['tourne_180'] = [vrais['normal'][2], vrais['normal'][3], vrais['normal'][0], vrais['normal'][1]]
vrais['miroir'] = [vrais['normal'][1], vrais['normal'][0], vrais['normal'][3], vrais['normal'][2]]
ok = True
for nom, coins in vrais.items():
    G = cal.homographie(cal.COINS_PROJECTEUR, coins)
    captures = {n: cal.blocs(simuler(G, m, 0.15 if n == 'noir' else 0.12)) for n, m in cal.MIRES}
    H, trouves, couverture, orientation, contraste = cal.calibrer(captures)
    erreur = np.abs(cal.projeter(H, np.array(cal.COINS_PROJECTEUR)) - np.array(coins)).max()
    milieu = np.abs(cal.projeter(H, np.array([[0.5, 0.5], [0.25, 0.75]])) - cal.projeter(G, np.array([[0.5, 0.5], [0.25, 0.75]]))).max()
    print(f'{nom:11s} erreur coins {erreur:.4f}  erreur intérieur {milieu:.4f}  couverture {couverture:.0%}  orientation {orientation}  contraste {contraste:.2f}')
    ok &= erreur < 0.02 and milieu < 0.02 and couverture > 0.9 and orientation

captures_vides = {n: cal.blocs(simuler(cal.homographie(cal.COINS_PROJECTEUR, vrais['normal']), 0, 0.15)) for n, _ in cal.MIRES}
try:
    cal.calibrer(captures_vides); print('projection invisible : NON détectée'); ok = False
except ValueError as e:
    print('projection invisible détectée :', e)
print('TOUS LES TESTS PASSENT' if ok else 'ÉCHEC')
sys.exit(0 if ok else 1)
