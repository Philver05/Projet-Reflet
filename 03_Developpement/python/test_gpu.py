# Test 1 - Verification GPU + StreamDiffusion
# Projet Reflet - Cegep de Matane
# Lancer avec : reflet-env\Scripts\python.exe test_gpu.py

import torch
from diffusers import AutoPipelineForImage2Image
from PIL import Image
import numpy as np

def test_gpu():
    print("=== TEST GPU ===")
    print(f"PyTorch : {torch.__version__}")
    print(f"CUDA disponible : {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU : {torch.cuda.get_device_name(0)}")
        print(f"VRAM : {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} Go")
    print()

def test_streamdiffusion():
    print("=== TEST STREAMDIFFUSION ===")
    print("Chargement du modèle SD-Turbo... (première fois = téléchargement ~700 Mo)")

    pipe = AutoPipelineForImage2Image.from_pretrained(
        "stabilityai/sd-turbo",
        torch_dtype=torch.float16,
        variant="fp16"
    )
    pipe = pipe.to("cuda")
    print("Modèle chargé sur GPU.")

    # Image de test : bruit aléatoire 512x512
    img_array = np.random.randint(0, 255, (512, 512, 3), dtype=np.uint8)
    test_image = Image.fromarray(img_array)

    print("Génération d'une image test...")
    result = pipe(
        prompt="jungle leaves, green plants, organic shapes",
        image=test_image,
        num_inference_steps=2,
        strength=0.8,
        guidance_scale=0.0,
    ).images[0]

    output_path = "test_output.png"
    result.save(output_path)
    print(f"Image générée : {output_path}")
    print("StreamDiffusion fonctionne correctement.")

if __name__ == "__main__":
    test_gpu()
    test_streamdiffusion()
