import sys
import time
import threading
import numpy as np
import torch
import cv2

sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image
from diffusers import AutoPipelineForImage2Image

try:
    import SpoutGL
    SPOUT_AVAILABLE = True
except ImportError:
    SPOUT_AVAILABLE = False
    print("[WARN] SpoutGL non disponible — mode simulation activé")

GL_RGBA = 0x1908

STYLE_ANCHOR = "painterly organic texture, soft brushstrokes, "

SEASON_PROMPTS = [
    STYLE_ANCHOR + "scattered frosted leaf pattern, icy leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, white winter leaf motif",
    STYLE_ANCHOR + "scattered budding leaf pattern, pale green leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, early spring leaf motif",
    STYLE_ANCHOR + "scattered fresh green leaf pattern, vivid leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, spring leaf motif",
    STYLE_ANCHOR + "dense scattered green leaf pattern, bold leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, summer leaf motif",
    STYLE_ANCHOR + "scattered tropical leaf pattern, large leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, jungle leaf motif",
    STYLE_ANCHOR + "scattered orange and red leaf pattern, autumn leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, warm leaf motif",
    STYLE_ANCHOR + "scattered fallen leaf pattern, crisp red and brown leaf silhouettes, sharp focus, detailed leaf veins, autumn leaf motif",
    STYLE_ANCHOR + "scattered dry curling leaf pattern, faded leaf silhouettes, sharp focus, crisp leaf edges, detailed leaf veins, late autumn leaf motif",
]

SEASON_DURATION = 20  # TEMPORAIRE pour test visuel rapide — remettre à 150 avant l'installation finale
IMG_SIZE        = 512
TARGET_FPS      = 12
CAMERA_INDEX    = 0     # changer si la webcam n'est pas le device 0
FADE            = 0.85  # même valeur que levelfade1 dans TD

current_prompt_index = 0
prompt_lock = threading.Lock()


def load_model():
    print("Chargement de SD-Turbo...")
    pipe = AutoPipelineForImage2Image.from_pretrained(
        "stabilityai/sd-turbo",
        torch_dtype=torch.float16,
        variant="fp16",
    )
    pipe = pipe.to("cuda")
    pipe.set_progress_bar_config(disable=True)
    print("Modèle prêt.")
    return pipe


def season_cycle():
    global current_prompt_index
    while True:
        time.sleep(SEASON_DURATION)
        with prompt_lock:
            current_prompt_index = (current_prompt_index + 1) % len(SEASON_PROMPTS)
            print(f"\n[Saison] → {SEASON_PROMPTS[current_prompt_index][:50]}...")


def motion_intensity(gray):
    fraction = np.sum(gray > 60) / gray.size
    return min(fraction, 1.0) ** 1.5


def procedural_noise(h, w, scale=16, octaves=3):
    """Bruit organique multi-octaves (upscale de bruit aléatoire basse résolution),
    sans dépendance externe. Sert de matière visuelle supplémentaire pour SD-Turbo,
    comme le 'compositing procedural noise' de la référence Media Workshop."""
    noise_img = np.zeros((h, w), dtype=np.float32)
    amplitude, total_amp, cur_scale = 1.0, 0.0, scale
    for _ in range(octaves):
        cur_scale = max(cur_scale, 2)
        small = np.random.rand(cur_scale, cur_scale).astype(np.float32)
        noise_img += cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC) * amplitude
        total_amp += amplitude
        amplitude *= 0.5
        cur_scale //= 2
    return noise_img / total_amp


def run():
    pipe = load_model()
    threading.Thread(target=season_cycle, daemon=True).start()

    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise RuntimeError(f"Impossible d'ouvrir la caméra {CAMERA_INDEX}")
    print(f"Caméra {CAMERA_INDEX} ouverte.")

    if SPOUT_AVAILABLE:
        spout_sender = SpoutGL.SpoutSender()
        spout_sender.createOpenGL()
        spout_sender.setSenderName("RefletOutput")
    else:
        spout_sender = None

    # Traînée de mouvement (feedback loop en numpy, équivalent TD)
    trail = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.float32)
    prev_gray = None
    warmup = 0            # ignore les premières frames (webcam encore froide)
    frame_interval = 1.0 / TARGET_FPS

    print("Démarrage de la boucle principale...")

    while True:
        t_start = time.time()

        ret, frame = cap.read()
        if not ret or frame is None or frame.size == 0:
            time.sleep(0.05)
            continue

        frame = cv2.resize(frame, (IMG_SIZE, IMG_SIZE))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Extraction du mouvement (équivalent sub1 + level1 de TD)
        if prev_gray is None or warmup < 5:
            prev_gray = gray
            warmup += 1
            continue

        diff = cv2.absdiff(gray, prev_gray).astype(np.float32)
        diff = np.clip(diff * 3.0, 0, 255)            # level1 Brightness x3
        prev_gray = gray

        diff_bgr = cv2.cvtColor(diff.astype(np.uint8), cv2.COLOR_GRAY2BGR).astype(np.float32)

        # Feedback loop (équivalent comp1 + levelfade1 de TD)
        trail = np.clip(trail * FADE + diff_bgr, 0, 255)

        motion_frame = trail.astype(np.uint8)
        intensity = motion_intensity(cv2.cvtColor(motion_frame, cv2.COLOR_BGR2GRAY))
        # strength doit rester >= 0.5 ici : avec num_inference_steps=4, diffusers calcule
        # int(4 * strength) étapes réelles. En dessous de 0.25 ça donnerait 0 étape -> crash VAE.
        strength  = 0.5 + intensity * 0.5

        with prompt_lock:
            prompt = SEASON_PROMPTS[current_prompt_index]

        # Bruit procédural composé uniquement dans la zone de mouvement : donne à SD-Turbo
        # une texture organique de départ plutôt qu'une traînée plate (cf. Reference-Video.md).
        noise = procedural_noise(IMG_SIZE, IMG_SIZE, scale=24, octaves=3)
        noise_rgb = np.repeat(noise[:, :, None], 3, axis=2) * 255.0
        motion_norm = (cv2.cvtColor(motion_frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0)
        noise_mask = np.repeat(motion_norm[:, :, None], 3, axis=2)
        textured_frame = np.clip(motion_frame.astype(np.float32) + noise_rgb * noise_mask * 0.6, 0, 255)
        textured_frame = textured_frame.astype(np.uint8)

        pil_input = Image.fromarray(cv2.cvtColor(textured_frame, cv2.COLOR_BGR2RGB))

        t_pipe = time.time()
        result = pipe(
            prompt=prompt,
            image=pil_input,
            num_inference_steps=4,
            strength=strength,
            guidance_scale=0.0,
        ).images[0]
        dt_pipe = time.time() - t_pipe

        # SD-Turbo génère sur toute l'image, y compris les zones sans mouvement.
        # On remasque avec la traînée pour que seule la trace du passage reste visible
        # (comme dans la référence Media Workshop) : le reste retombe à noir/vide.
        motion_mask = cv2.cvtColor(motion_frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        motion_mask = np.clip(motion_mask * 1.6, 0.0, 1.0)
        mask_3ch = np.repeat(motion_mask[:, :, None], 3, axis=2)
        result_rgb = np.array(result).astype(np.float32)
        masked_rgb = (result_rgb * mask_3ch).astype(np.uint8)

        t_spout = time.time()
        if SPOUT_AVAILABLE and spout_sender:
            out_rgba = np.ascontiguousarray(
                np.dstack([masked_rgb, np.full((IMG_SIZE, IMG_SIZE), 255, dtype=np.uint8)]),
                dtype=np.uint8,
            )
            spout_sender.sendImage(out_rgba, IMG_SIZE, IMG_SIZE, GL_RGBA, False, 0)
        dt_spout = time.time() - t_spout

        elapsed = time.time() - t_start
        time.sleep(max(0, frame_interval - elapsed))

        fps = 1.0 / max(time.time() - t_start, 0.001)
        print(f"FPS: {fps:.1f} | pipe: {dt_pipe:.2f}s | spout: {dt_spout:.2f}s | total: {elapsed:.2f}s | strength: {strength:.2f}")


if __name__ == "__main__":
    run()
