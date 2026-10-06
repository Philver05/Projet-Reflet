$ErrorActionPreference = 'Stop'
$depot = Split-Path -Parent $PSScriptRoot
Set-Location $depot

$machine = if ($env:USERNAME -eq 'phili') { 'Laptop maison' } else { 'PC école' }
Write-Host "Début de séance sur : $machine" -ForegroundColor Cyan

git pull --ff-only
if ($LASTEXITCODE -ne 0) {
    Write-Host "La récupération depuis GitHub a échoué. Vérifie la connexion ou les changements locaux non sauvegardés." -ForegroundColor Red
    Read-Host "Appuie sur Entrée pour fermer"
    exit 1
}

Write-Host "`nDerniers changements :" -ForegroundColor Cyan
git log --oneline -5

Get-Date -Format 'yyyy-MM-dd HH:mm' | Set-Content -Encoding utf8 (Join-Path $depot '.seance_debut')
Write-Host "`nHeure de début notée : $(Get-Date -Format 'HH:mm')" -ForegroundColor Green

$dossierTd = Join-Path $depot '03_Developpement\touchdesigner'
$toe = (Get-ChildItem $dossierTd -Filter 'reflet*.toe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
Write-Host "Ouverture de $toe" -ForegroundColor Cyan
Start-Process $toe

Write-Host "`nSi les réglages manquent, lance dans le Textport : energie_setup.py, revele_setup.py puis organique_setup.py." -ForegroundColor Yellow
Read-Host "Appuie sur Entrée pour fermer"
