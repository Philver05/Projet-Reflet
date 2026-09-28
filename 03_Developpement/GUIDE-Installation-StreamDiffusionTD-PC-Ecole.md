# Guide d'installation manuelle StreamDiffusionTD (PC de l'école)

Ce guide reprend, commande par commande, tous les correctifs découverts en installant StreamDiffusionTD sur le laptop puis sur le PC de l'école. À suivre sans l'aide de Claude Code.

**Important sur le chemin d'installation** : toutes les commandes ci-dessous utilisent `C:/SD-TD/StreamDiffusion` comme exemple, mais le Base Folder choisi dans TouchDesigner peut être différent (par exemple `C:\Users\<identifiant>\Documents\StreamDiffusion` sur un poste d'école géré par profil utilisateur). Remplace ce chemin par le tien dans chaque commande.

## Avant de commencer

1. Dans TouchDesigner, charge le fichier `.tox` StreamDiffusionTD (Patreon DotSimulate).
2. Dans l'onglet "Install" du composant, définis le Base Folder (par exemple `C:/SD-TD/StreamDiffusion`).
3. Clique sur les 3 étapes d'installation fournies par le composant lui-même :
   - `1. Download StreamDiffusion`
   - `2. Install/Update [ venv + req ]`
   - `3. Install TensorRT [ optional ]`
4. Attends que les 3 aient leur coche verte.
5. Ferme complètement TouchDesigner avant de continuer (sinon certains fichiers restent verrouillés).

## Piège connu dès l'installateur officiel

Sur le PC de l'école, l'étape officielle `2. Install/Update [ venv + req ]` de l'installateur intégré à TouchDesigner a planté directement avec cette erreur :

![Erreur onnxruntime-gpu dans l'installateur officiel](../04_Documentation/erreurs-installation-streamdiffusiontd/01-erreur-onnxruntime-gpu-installateur-officiel.jpg)

```
ERROR: Could not find a version that satisfies the requirement onnxruntime-gpu==1.24.3; extra == "tensorrt"
ERROR: No matching distribution found for onnxruntime-gpu==1.24.3; extra == "tensorrt"
```

C'est le même bug documenté plus bas (version inexistante sur PyPI), sauf qu'ici c'est l'installateur intégré lui-même qui tente d'installer toutes les dépendances d'un coup et qui échoue dessus, avant même d'arriver au guide manuel ci-dessous.

**Ce n'est pas bloquant.** L'installateur a déjà créé le venv Python et cloné le dépôt StreamDiffusion avant de planter sur cette étape précise. Vérifie que le venv existe malgré l'erreur affichée :

```powershell
Test-Path "<ton_chemin>\venv\Scripts\python.exe"
```

Si la réponse est `True`, continue directement avec les étapes 2 à 9 ci-dessous : elles installent chaque dépendance séparément (avec la bonne version `onnxruntime-gpu==1.24.4`) plutôt qu'en un seul bloc, ce qui contourne le problème.

## Étape 1 — Vérifier la VRAM

Ouvre PowerShell et tape :

```powershell
nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits
```

Si le résultat est **8000 ou plus** : le PC a assez de mémoire pour garder SDXL-Turbo (meilleure qualité). Le PC de l'école a normalement 12288 (12 Go), donc c'est ce cas.

Si le résultat est **inférieur à 8000** : suis en plus les étapes marquées **[VRAM limitée]** plus bas.

## Étape 2 — Ouvrir un terminal dans le bon dossier

```powershell
cd C:\SD-TD\StreamDiffusion
```

Toutes les commandes suivantes s'exécutent depuis ce dossier, en utilisant le Python du venv qui vient d'être créé par l'installateur.

## Étape 3 — Dépendances manquantes de l'installateur officiel

L'installateur intégré de TouchDesigner ne pose pas tout. Ces deux modules manquent systématiquement au premier lancement :

```powershell
.\venv\Scripts\pip.exe install pyyaml python-osc
```

## Étape 4 — Installer le paquet StreamDiffusion lui-même

L'installateur télécharge le code mais ne l'installe pas en tant que paquet Python utilisable. Sans cette étape, `td_main.py` plante avec `ModuleNotFoundError: No module named 'streamdiffusion'`.

```powershell
.\venv\Scripts\pip.exe install -e . --no-deps
```

Le `--no-deps` est important : sans lui, pip retéléchargerait/écraserait torch et numpy déjà installés par l'étape 2 de l'installateur officiel, avec un risque de casser leur compatibilité.

## Étape 5 — Dépendances principales (versions exactes)

Ces versions sont celles listées dans le `setup.py` du projet StreamDiffusion. Les respecter évite des conflits de compatibilité.

```powershell
.\venv\Scripts\pip.exe install fire==0.7.1 omegaconf==2.3.0 transformers==4.56.0 accelerate==1.13.0 huggingface_hub==0.35.0 "protobuf>=4.25.8,<5" onnx==1.18.0 onnxruntime==1.24.3 onnxruntime-gpu==1.24.4 colored==2.3.1 polygraphy==0.49.26 onnx-graphsurgeon==0.5.8 controlnet-aux==0.0.10 "diffusers @ git+https://github.com/varshith15/diffusers.git@3e3b72f557e91546894340edabc845e894f00922"
```

**Piège connu** : le fichier `setup.py` du projet demande `onnxruntime-gpu==1.24.3`, mais cette version précise n'existe pas sur PyPI (bug de version dans leur configuration). La commande ci-dessus utilise `1.24.4` à la place, la plus proche disponible. Si jamais une erreur "Could not find a version that satisfies..." apparaît sur `onnxruntime-gpu`, c'est ce problème : vérifier les versions disponibles avec `.\venv\Scripts\pip.exe index versions onnxruntime-gpu` et prendre la plus proche de 1.24.3.

Cette commande nécessite Git installé sur la machine (pour cloner `diffusers` depuis GitHub). Vérifier avec `git --version` si une erreur de clonage apparaît.

## Étape 6 — diffusers-ipadapter (séparément, important)

```powershell
.\venv\Scripts\pip.exe install "diffusers-ipadapter @ git+https://github.com/livepeer/Diffusers_IPAdapter.git@405f87da42932e30bd55ee8dca3ce502d7834a99"
```

**Ne jamais regrouper cette commande avec l'installation de `mediapipe` ou `insightface`.** Ces deux derniers nécessitent un compilateur C++ (Visual C++ Build Tools) généralement absent, et leur échec fait annuler par pip TOUTE la transaction en cours, y compris les paquets qui avaient réussi à s'installer. C'est ce qui a fait perdre du temps sur le laptop : `diffusers-ipadapter` se construisait correctement mais n'était jamais réellement installé, à cause de cette annulation groupée.

`diffusers-ipadapter` est requis même sans utiliser la fonctionnalité IPAdapter : le code du composant l'importe sans condition, donc son absence fait planter tout démarrage avec `ModuleNotFoundError: No module named 'diffusers_ipadapter'`.

## Étape 7 — Corriger le bug d'affichage qui bloque le téléchargement du modèle

Quand TouchDesigner lance le script en arrière-plan, les barres de progression de téléchargement (tqdm) font planter le processus avec `OSError: [Errno 22] Invalid argument`, car la sortie n'est pas un vrai terminal.

Ouvre `C:\SD-TD\StreamDiffusion\Start_StreamDiffusion.bat` avec le Bloc-notes, et ajoute ces deux lignes juste après `cd /d %~dp0` :

```bat
set HF_HUB_DISABLE_PROGRESS_BARS=1
set TQDM_DISABLE=1
```

## Étape 8 — [VRAM limitée uniquement, moins de 8 Go] Réduire la taille de lot du moteur

Si l'étape 1 a donné moins de 8000, ouvre `C:\SD-TD\StreamDiffusion\src\streamdiffusion\wrapper.py` avec le Bloc-notes, cherche la ligne :

```python
max_batch_size: int = 4,
```

et change-la en :

```python
max_batch_size: int = 1,
```

Ce paramètre n'est pas accessible depuis l'interface de TouchDesigner, seule cette modification directe du code fonctionne. Sans elle, le moteur UNet réserve de la mémoire pour 4 images en parallèle alors qu'une seule est utilisée en streaming temps réel, ce qui sature une carte à 6 Go.

## Étape 9 — Lancer dans TouchDesigner

1. Rouvre TouchDesigner et le projet.
2. Dans le composant StreamDiffusionTD, champ **Model Id** :
   - VRAM ≥ 8 Go (PC de l'école normalement) : garder `stabilityai/sdxl-turbo`.
   - VRAM < 8 Go : sélectionner `stabilityai/sd-turbo` dans le menu déroulant (ne pas taper le texte à la main, le sélectionner dans la liste, sinon la valeur peut ne pas être prise en compte correctement).
3. Cliquer sur **Start Stream**.
4. Le premier lancement télécharge le modèle puis compile les moteurs TensorRT : cela peut prendre 10 à 25 minutes selon le modèle. Le champ "Status" reste sur "Not Streaming" pendant tout ce temps, c'est normal.

## Pièges à surveiller pendant l'attente

- **Téléchargement interrompu** : si TouchDesigner est fermé ou plante pendant le téléchargement du modèle, un petit fichier de configuration peut manquer même si les gros fichiers de poids sont bien là. Symptôme : erreur `Invalid pretrained_model_name_or_path`. Solution : relancer, ça reprend le téléchargement du fichier manquant.
- **Moteur corrompu** : si la compilation du moteur TensorRT est interrompue en plein milieu, le fichier `.engine` reste sur le disque mais est invalide, et le composant ne revérifie jamais son intégrité au lancement suivant, il essaie juste de le charger. Symptôme : `Invalid Engine. Please ensure the engine was built correctly`. Solution : supprimer entièrement le dossier concerné dans `C:\SD-TD\StreamDiffusion\engines\td\stabilityai\` et relancer pour forcer une reconstruction propre.
- **Processus fantômes** : après un arrêt/relance dans TouchDesigner, vérifier dans le Gestionnaire des tâches qu'aucun `python.exe` lié à `td_main.py` ne tourne encore avant de relancer "Start Stream". Deux instances actives en même temps saturent la VRAM et empêchent tout de fonctionner.

## Ce qui NE nécessite PAS de droits administrateur

Toute cette installation reste dans un dossier utilisateur classique (`C:/SD-TD/StreamDiffusion`), pas dans `Program Files`. Contrairement à l'ancien outil gratuit testé sur le laptop (TouchDiffusion), aucune dépendance n'a besoin d'être installée dans le Python interne de TouchDesigner, et aucun composant système (comme CUDA Toolkit) n'est requis séparément. Seuls Git et l'accès réseau à GitHub/HuggingFace doivent être disponibles.
