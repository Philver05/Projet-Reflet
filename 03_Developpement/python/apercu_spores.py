# Prototype numpy des spores du pollen (mêmes formules que le shader pol_pollen), pour régler la taille,
# la densité et le scintillement sur le laptop. Écrit une animation comparative à côté du script.
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
W, H = 640, 360
CELLULES, DENSITE, DERIVE = 26.0, 0.35, 0.15
TEINTE = np.array([0.35, 1.0, 0.85]); INTENSITE = 1.1

def hash2(px, py):
    a = np.sin(px * 127.1 + py * 311.7) * 43758.5453
    b = np.sin(px * 269.5 + py * 183.3) * 43758.5453
    return a - np.floor(a), b - np.floor(b)

def couche(u, v, ratio, cellules, t, graine):
    px = u * ratio * cellules + graine
    py = v * cellules + t * DERIVE + graine
    cx, cy = np.floor(px), np.floor(py)
    lx, ly = px - cx, py - cy
    lumiere = np.zeros_like(u); coeur = np.zeros_like(u)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            vx, vy = cx + i, cy + j
            hx, hy = hash2(vx, vy)
            h2x, h2y = hash2(vx + 17.3, vy + 17.3)
            present = h2x <= DENSITE
            centre_x = i + 0.5 + 0.3 * np.sin(t * (0.4 + 0.6 * hx) + 6.2831 * hy)
            centre_y = j + 0.5 + 0.3 * np.sin(t * (0.4 + 0.6 * hy) + 6.2831 * hx)
            rayon = 0.08 + (0.22 - 0.08) * h2y
            d = np.hypot(lx - centre_x, ly - centre_y)
            rythme = 0.55 + 0.45 * np.sin(t * (1.5 + 2.5 * hx) + 6.2831 * hy)
            lumiere += present * rythme * np.exp(-d * d / (rayon * rayon))
            coeur += present * rythme * np.clip((rayon * 0.35 - d) / (rayon * 0.35), 0, 1) ** 2 * (3 - 2 * np.clip((rayon * 0.35 - d) / (rayon * 0.35), 0, 1))
    return lumiere, coeur

v, u = np.mgrid[0:H, 0:W]
u = (u + 0.5) / W; v = 1 - (v + 0.5) / H
ratio = W / H
# Trace synthétique : une traînée dont le bout récent (à droite) vaut 1 et la partie ancienne passe aux plantes
masque = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(masque)
for k in range(9):
    x = 80 + k * 55; y = 230 - k * 14
    dd.ellipse((x - 45, y - 45, x + 45, y + 45), fill=255)
m = np.asarray(masque.filter(ImageFilter.GaussianBlur(14)), float) / 255
age = np.clip((u - 0.15) / 0.75, 0, 1)
attente = m * age
passe = m * (1 - age)
fleur = np.stack([0.2 + 0.8 * passe, 0.9 * passe, 0.8 * passe], -1)

def ancien(t):
    r = np.random.default_rng(int(t * 30)).random((H, W))
    grain = np.clip((r - 0.96) / 0.03, 0, 1)
    gold = np.array([1.0, 0.85, 0.45]) * 0.45
    img = gold * (attente * grain)[..., None]
    lueur = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), float) / 255
    return np.clip(img + lueur, 0, 1)

def nouveau(t):
    fl, fc = couche(u, v, ratio, CELLULES, t, 0.0)
    gl, gc = couche(u, v, ratio, CELLULES * 0.45, t * 0.7, 41.0)
    spores = 0.7 * fl + 1.0 * fc + 0.9 * gl + 0.8 * gc
    couleur = (TEINTE * (1 - passe[..., None]) + fleur * 1.6 * passe[..., None]) * INTENSITE
    img = couleur * (attente * spores)[..., None]
    lueur = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), float) / 255
    return np.clip(img + lueur, 0, 1)

f = ImageFont.truetype('arial.ttf', 16)
images = []
for n in range(36):
    t = n / 12
    a = Image.fromarray((ancien(t) * 255).astype(np.uint8)); b = Image.fromarray((nouveau(t) * 255).astype(np.uint8))
    cadre = Image.new('RGB', (W, 2 * H + 30), (0, 0, 0)); cadre.paste(a, (0, 0)); cadre.paste(b, (0, H + 30))
    dr = ImageDraw.Draw(cadre); dr.text((8, 6), 'ancien pollen (bruit seuillé)', fill=(200, 200, 200), font=f); dr.text((8, H + 36), 'spores (nouveau)', fill=(200, 200, 200), font=f)
    images.append(cadre)
images[0].save(os.path.join(D, 'spores.gif'), save_all=True, append_images=images[1:], duration=83, loop=0)
images[12].save(os.path.join(D, 'spores.png'))
print('ok')
