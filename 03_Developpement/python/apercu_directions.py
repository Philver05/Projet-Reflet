# Aperçus des directions visuelles avec SD-Turbo, sur le laptop, sans toucher au PC de l'école.
# Lancer avec le Python de StreamDiffusion : C:\SD-TD\StreamDiffusion\venv\Scripts\python.exe apercu_directions.py
import os

os.environ['HF_HUB_OFFLINE'] = '1'

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from diffusers import AutoPipelineForImage2Image
from diffusers.models.attention_processor import AttnProcessor

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '04_Documentation', 'exploration-visuelle')
TAILLE = 512
STYLE = ', top down view, seen from directly above, flat lay, intricate details, soft glowing light, vibrant saturated colors, black background'
DIRECTIONS = {
    'Actuelle (tiges)': ("lush green leaves and delicate ferns, fresh foliage",
                         "closed flower buds on green stems, unopened blue and white blossoms, young sprouts",
                         "explosion of blooming wildflowers, blue cornflowers, white daisies with yellow centers, purple bellflowers, pink cosmos"),
    'A. Tapis de pétales': ("carpet of small round leaves and clover, no stems",
                            "scattered closed flower buds and loose petals, no stems",
                            "dense carpet of open flower heads, daisies, cosmos and anemones, loose petals, no stems"),
    'B. Bassin de nénuphars': ("floating round lily pads on dark still water",
                               "lily pads with closed water lily buds on dark water",
                               "blooming water lilies and lotus flowers on lily pads, dark water"),
    'C. Sous-bois bioluminescent': ("glowing bioluminescent moss and lichen, teal light",
                                    "bioluminescent mushrooms and glowing mycelium threads, cyan light",
                                    "glowing bioluminescent flowers, neon cyan and magenta petals"),
    'D. Herbier cyanotype': ("cyanotype print of pressed fern fronds, white silhouettes on prussian blue paper",
                             "cyanotype print of pressed seaweed and algae, white silhouettes on prussian blue paper",
                             "cyanotype print of pressed flowers, delicate white silhouettes on prussian blue paper"),
}


def entree(graine=0):
    """Imite org_entree : une traînée de blobs arrondis, remplie de bruit coloré, sur fond noir."""
    r = np.random.default_rng(graine)
    masque = Image.new('L', (TAILLE, TAILLE), 0)
    dessin = ImageDraw.Draw(masque)
    x, y = TAILLE * 0.2, TAILLE * 0.75
    for _ in range(14):
        x += r.uniform(-0.02, 0.09) * TAILLE
        y -= r.uniform(0.0, 0.07) * TAILLE
        rayon = r.uniform(0.07, 0.13) * TAILLE
        dessin.ellipse((x - rayon, y - rayon, x + rayon, y + rayon), fill=255)
    m = np.asarray(masque.filter(ImageFilter.GaussianBlur(TAILLE * 0.03)), float) / 255
    m = np.clip((m - 0.3) / 0.4, 0, 1)
    bruit = Image.fromarray((r.random((TAILLE // 8, TAILLE // 8, 3)) * 255).astype(np.uint8)).resize((TAILLE, TAILLE), Image.BICUBIC)
    return Image.fromarray((m[..., None] * np.asarray(bruit, float)).astype(np.uint8)), m[..., None]


def main():
    os.makedirs(SORTIE, exist_ok=True)
    pipe = AutoPipelineForImage2Image.from_pretrained('stabilityai/sd-turbo', torch_dtype=torch.float16, variant='fp16').to('cuda')
    pipe.set_progress_bar_config(disable=True)
    # Le fork de diffusers de StreamDiffusion renvoie (image, cache) dans son processeur d'attention : le VAE standard n'en veut pas
    pipe.vae.set_attn_processor(AttnProcessor())

    image, masque = entree()
    rendus = {}
    for nom, prompts in DIRECTIONS.items():
        rendus[nom] = []
        for prompt in prompts:
            rendu = pipe(prompt + STYLE, image=image, strength=0.85, num_inference_steps=4, guidance_scale=0.0,
                         generator=torch.Generator('cuda').manual_seed(42)).images[0]
            # Même masquage que comp2 : seule la zone parcourue est projetée
            rendus[nom].append(Image.fromarray((np.asarray(rendu, float) * masque).astype(np.uint8)))

    cote, marge, haut = 300, 230, 40
    planche = Image.new('RGB', (marge + 3 * (cote + 10) + 10, haut + len(rendus) * (cote + 10) + 10), (18, 18, 20))
    dessin = ImageDraw.Draw(planche)
    try:
        police = ImageFont.truetype('arial.ttf', 18)
    except OSError:
        police = ImageFont.load_default()
    for j, titre in enumerate(('1. calme', '2. moyen', '3. intense')):
        dessin.text((marge + 10 + j * (cote + 10) + cote // 2 - 40, 10), titre, fill=(220, 220, 220), font=police)
    for i, (nom, images) in enumerate(rendus.items()):
        y = haut + i * (cote + 10)
        dessin.text((12, y + cote // 2 - 10), nom, fill=(240, 240, 240), font=police)
        for j, rendu in enumerate(images):
            planche.paste(rendu.resize((cote, cote)), (marge + 10 + j * (cote + 10), y))
    chemin = os.path.join(SORTIE, 'planche-directions.jpg')
    planche.save(chemin, quality=90)
    print('Planche enregistrée :', os.path.abspath(chemin))


if __name__ == '__main__':
    main()
