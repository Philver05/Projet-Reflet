# Installation StreamDiffusionTD - applique automatiquement tous les correctifs
# decouverts lors de l'installation sur le laptop (VRAM 6 Go).
#
# PREREQUIS avant de lancer ce script :
#   1. Dans TouchDesigner, charger le fichier .tox StreamDiffusionTD (Patreon DotSimulate)
#   2. Dans l'onglet "Install" du composant, definir le Base Folder (ex: C:/SD-TD/StreamDiffusion)
#   3. Cliquer sur les 3 etapes d'installation fournies par le composant lui-meme :
#        1. Download StreamDiffusion
#        2. Install/Update [ venv + req ]
#        3. Install TensorRT [ optional ]
#      Attendre que les 3 aient leur coche verte.
#   4. Fermer TouchDesigner avant de lancer ce script (evite les fichiers verrouilles).
#
# Ce script comble ensuite tout ce que l'installateur officiel ne fait PAS.

param(
    [string]$InstallPath = "C:/SD-TD/StreamDiffusion"
)

$ErrorActionPreference = "Stop"
$venvPython = Join-Path $InstallPath "venv/Scripts/python.exe"
$venvPip = Join-Path $InstallPath "venv/Scripts/pip.exe"

function Write-Step($msg) {
    Write-Host ""
    Write-Host "=== $msg ===" -ForegroundColor Cyan
}

if (-not (Test-Path $venvPython)) {
    Write-Host "ERREUR : venv introuvable a $venvPython" -ForegroundColor Red
    Write-Host "As-tu bien fait les 3 etapes d'installation dans TouchDesigner d'abord ?" -ForegroundColor Red
    exit 1
}

# --- Etape 1 : detecter la VRAM pour choisir la bonne config ---
Write-Step "Detection de la VRAM disponible"
$vramMiB = 0
try {
    $vramMiB = [int](nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits).Trim()
    Write-Host "VRAM detectee : $vramMiB MiB"
} catch {
    Write-Host "Impossible de detecter la VRAM (nvidia-smi introuvable). On suppose >= 10 Go." -ForegroundColor Yellow
    $vramMiB = 12000
}

$useSmallModel = $vramMiB -lt 8000
if ($useSmallModel) {
    Write-Host "VRAM limitee (< 8 Go) : utilisation de SD-Turbo + batch reduit (comme sur le laptop)." -ForegroundColor Yellow
} else {
    Write-Host "VRAM suffisante (>= 8 Go) : SDXL-Turbo garde sa configuration par defaut (meilleure qualite)." -ForegroundColor Green
}

# --- Etape 2 : dependances manquantes de l'installateur officiel ---
Write-Step "Installation des dependances manquantes (pyyaml, python-osc)"
& $venvPip install pyyaml python-osc

Write-Step "Installation du paquet streamdiffusion (editable, sans toucher aux deps deja posees)"
& $venvPip install -e $InstallPath --no-deps

Write-Step "Installation des dependances principales (versions exactes requises)"
& $venvPip install `
    fire==0.7.1 `
    omegaconf==2.3.0 `
    transformers==4.56.0 `
    accelerate==1.13.0 `
    huggingface_hub==0.35.0 `
    "protobuf>=4.25.8,<5" `
    onnx==1.18.0 `
    onnxruntime==1.24.3 `
    onnxruntime-gpu==1.24.4 `
    colored==2.3.1 `
    polygraphy==0.49.26 `
    onnx-graphsurgeon==0.5.8 `
    controlnet-aux==0.0.10 `
    "diffusers @ git+https://github.com/varshith15/diffusers.git@3e3b72f557e91546894340edabc845e894f00922"

# diffusers-ipadapter DOIT etre installe seul : si on le mele a mediapipe/insightface
# (qui echouent a compiler sans Visual C++ Build Tools), pip annule TOUTE la transaction,
# meme les paquets qui avaient reussi.
Write-Step "Installation de diffusers-ipadapter (requis meme sans IPAdapter, importe sans condition)"
& $venvPip install "diffusers-ipadapter @ git+https://github.com/livepeer/Diffusers_IPAdapter.git@405f87da42932e30bd55ee8dca3ce502d7834a99"

# --- Etape 3 : corriger le bug tqdm qui plante quand TD lance le script en sous-processus ---
Write-Step "Correction du bug tqdm (crash au telechargement du modele quand lance depuis TD)"
$batPath = Join-Path $InstallPath "Start_StreamDiffusion.bat"
if (Test-Path $batPath) {
    $content = Get-Content $batPath -Raw
    if ($content -notmatch "HF_HUB_DISABLE_PROGRESS_BARS") {
        $content = $content -replace "(@echo off\s*\r?\n\s*cd /d %~dp0)", "`$1`r`nset HF_HUB_DISABLE_PROGRESS_BARS=1`r`nset TQDM_DISABLE=1"
        Set-Content -Path $batPath -Value $content
        Write-Host "Patch applique a Start_StreamDiffusion.bat"
    } else {
        Write-Host "Deja patche."
    }
} else {
    Write-Host "Start_StreamDiffusion.bat introuvable, a verifier manuellement." -ForegroundColor Yellow
}

# --- Etape 4 : reduire max_batch_size si VRAM limitee ---
if ($useSmallModel) {
    Write-Step "Reduction de max_batch_size (4 -> 1) pour economiser la VRAM"
    $wrapperPath = Join-Path $InstallPath "src/streamdiffusion/wrapper.py"
    if (Test-Path $wrapperPath) {
        $content = Get-Content $wrapperPath -Raw
        $content = $content -replace "max_batch_size: int = 4", "max_batch_size: int = 1"
        Set-Content -Path $wrapperPath -Value $content
        Write-Host "wrapper.py patche (max_batch_size = 1)."
    }
}

Write-Step "Installation terminee"
Write-Host "Prochaines etapes manuelles dans TouchDesigner :" -ForegroundColor Cyan
if ($useSmallModel) {
    Write-Host "  1. Dans le composant, champ 'Model Id' : choisir stabilityai/sd-turbo (menu deroulant, pas de saisie manuelle)."
} else {
    Write-Host "  1. Dans le composant, champ 'Model Id' : garder stabilityai/sdxl-turbo (VRAM suffisante)."
}
Write-Host "  2. Cliquer 'Start Stream'. Premier lancement = telechargement du modele + compilation TensorRT (peut prendre 10-25 min)."
Write-Host "  3. Si le telechargement est interrompu (fermeture de TD en plein milieu), il faut relancer : un fichier"
Write-Host "     de config peut manquer meme si les gros poids sont deja la (erreur 'Invalid pretrained_model_name_or_path')."
Write-Host "  4. Si erreur 'Invalid Engine' au chargement : supprimer le dossier correspondant dans engines/td/ et relancer"
Write-Host "     (un build de moteur interrompu laisse un fichier .engine corrompu, jamais revalide)."
Write-Host "  5. Avant de relancer 'Start Stream' apres un arret, verifier qu'aucun python.exe avec 'td_main.py' ne tourne"
Write-Host "     encore (Gestionnaire des taches), sinon deux instances se battent pour la VRAM."
