# Projet Reflet — Guide d'installation

Installation IA générative temps réel · Cégep de Matane · 2026  
Auteur : Philippe Verlain Ondo Effoua

---

## Matériel requis

- Ordinateur avec GPU NVIDIA (RTX 3060 ou équivalent recommandé)
- Webcam USB ou intégrée
- Projecteur (sortie HDMI)
- Câble HDMI

---

## Configuration testée

| Composant | Version |
|-----------|---------|
| OS | Windows 11 |
| GPU | NVIDIA GeForce RTX 3060 Laptop GPU (6 Go VRAM) |
| Driver NVIDIA | 560.94 |
| CUDA | 12.6 |
| Python | 3.12.10 |
| PyTorch | 2.5.1+cu121 |

---

## Installation

### 1. Prérequis

- Installer **Python 3.12** : https://www.python.org/downloads/
- Installer **TouchDesigner** (non-commercial gratuit) : https://derivative.ca/download
- Avoir un GPU NVIDIA avec les drivers à jour

### 2. Créer l'environnement Python

```powershell
python -m venv C:\Users\<ton-nom>\reflet-env
```

### 3. Activer l'environnement

```powershell
C:\Users\<ton-nom>\reflet-env\Scripts\activate
```

> Sur un autre PC, remplacer `<ton-nom>` par le nom d'utilisateur Windows.

### 4. Installer PyTorch (CUDA 12.1)

```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### 5. Vérifier l'installation

```powershell
python -c "import torch; print('CUDA:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0))"
```

Résultat attendu :
```
CUDA: True
GPU: NVIDIA GeForce RTX 3060 ...
```

### 6. Installer les dépendances du projet

```powershell
pip install -r requirements.txt
```

> Le fichier `requirements.txt` contient toutes les librairies exactes utilisées.
> Librairies principales : diffusers, accelerate, transformers, opencv-python

**Note importante :** Ne pas installer le package `streamdiffusion` via pip — il force une ancienne version de `diffusers` incompatible avec `transformers` moderne. On utilise directement `diffusers` (>=0.30.0) avec SD-Turbo.

### 7. Tester l'installation

```powershell
python Projet-Reflet\03_Developpement\python\test_gpu.py
```

Ce script vérifie :
- Que le GPU est détecté par PyTorch
- Que SD-Turbo se charge et génère une image test

Résultat attendu : un fichier `test_output.png` est créé dans le dossier courant.

---

## Pipeline technique

```
Webcam
  │
  ▼
Python / OpenCV (capture + extraction de mouvement + traînée)
  │
  ▼
SD-Turbo (diffusers, génération de végétation)
  │
  ▼
Spout (envoi "RefletOutput")
  │
  ▼
TouchDesigner (réception, sortie projecteur)
```

> Python lit la webcam directement et fait toute l'extraction de mouvement lui-même
> (pas de réception Spout côté Python — SpoutGL 0.1.1 a un bug de lecture GPU→CPU
> non résolu, voir `04_Documentation/Lecons-apprises.md`). TouchDesigner ne fait que recevoir le résultat
> final et l'envoyer au projecteur.

---

## Problèmes fréquents (webcam)

- **`cv2.VideoCapture(0)` échoue (MSMF ou DSHOW) alors que l'appli Caméra Windows fonctionne** :
  fermer complètement l'appli Caméra Windows (elle garde un verrou exclusif), et s'assurer
  que `main.py` ouvre la caméra avec `cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)`.
- **La webcam est utilisée par un autre logiciel** (TouchDesigner, Teams, Zoom, navigateur) :
  un seul programme peut y accéder à la fois sur Windows. Fermer les autres avant de lancer Python.

---

## Structure du projet

```
Projet-Reflet/
├── 01_Concept/          # CDC, moodboard, présentation
├── 02_Preproduction/    # Schémas techniques, storyboard
├── 03_Developpement/    # Code source Python + patches TD
│   ├── python/          # Scripts Python
│   └── touchdesigner/   # Fichiers .toe TouchDesigner
└── 04_Documentation/    # Documents de référence
```

---

## Lancer le projet *(à compléter au fur et à mesure)*

```powershell
C:\Users\<ton-nom>\reflet-env\Scripts\activate
python Projet-Reflet/03_Developpement/python/main.py
```

---

*Ce fichier est mis à jour à chaque nouvelle étape du développement.*
