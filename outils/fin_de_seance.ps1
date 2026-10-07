$ErrorActionPreference = 'Stop'
$depot = Split-Path -Parent $PSScriptRoot
Set-Location $depot

$machine = if ($env:USERNAME -eq 'phili') { 'Laptop maison' } else { 'PC école' }

if (Get-Process -Name 'TouchDesigner*' -ErrorAction SilentlyContinue) {
    Write-Host "TouchDesigner est encore ouvert. Fais Ctrl+S dans TouchDesigner avant de continuer." -ForegroundColor Yellow
    Read-Host "Appuie sur Entrée une fois le projet sauvegardé"
}

$dossierTd = Join-Path $depot '03_Developpement\touchdesigner'
$dernier = Get-ChildItem $dossierTd -Filter 'reflet*.toe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($dernier -and $dernier.Name -ne 'reflet.toe') {
    Copy-Item $dernier.FullName (Join-Path $dossierTd 'reflet.toe') -Force
    Get-ChildItem $dossierTd -Filter 'reflet*.toe' | Where-Object { $_.Name -match '^reflet\.\d+\.toe$' } | Remove-Item -Force
}
$restants = Get-ChildItem $dossierTd -Filter 'reflet*.toe' | Where-Object { $_.Name -match '^reflet\.\d+\.toe$' }
if ($restants) {
    Write-Host "Sauvegardes numérotées restées sur ce PC (ignorées par Git, donc pas envoyées) : $($restants.Name -join ', ')" -ForegroundColor Yellow
}

$fichierDebut = Join-Path $depot '.seance_debut'
$fin = Get-Date
if (Test-Path $fichierDebut) {
    $debut = [datetime]::ParseExact((Get-Content $fichierDebut -Raw).Trim(), 'yyyy-MM-dd HH:mm', $null)
} else {
    $saisie = Read-Host "Heure de début introuvable. Tape l'heure de début (HH:mm)"
    $debut = [datetime]::ParseExact("$(Get-Date -Format 'yyyy-MM-dd') $saisie", 'yyyy-MM-dd HH:mm', $null)
}
$heures = [math]::Round(($fin - $debut).TotalHours, 2)
Write-Host "Séance : $($debut.ToString('HH:mm')) à $($fin.ToString('HH:mm')), soit $heures h sur $machine" -ForegroundColor Cyan

$resume = Read-Host "En une phrase, qu'as-tu fait pendant cette séance ?"
$resume = $resume -replace ';', ','

$suivi = Join-Path $depot '04_Documentation\suivi-heures.csv'
if (-not (Test-Path $suivi)) {
    'date;debut;fin;heures;machine;resume' | Set-Content -Encoding utf8 $suivi
}
"$($debut.ToString('yyyy-MM-dd'));$($debut.ToString('HH:mm'));$($fin.ToString('HH:mm'));$heures;$machine;$resume" | Add-Content -Encoding utf8 $suivi
Remove-Item $fichierDebut -ErrorAction SilentlyContinue

git add -A
git commit -m "Séance du $($debut.ToString('yyyy-MM-dd')) ($machine, $heures h) : $resume"
git pull --rebase
git push
if ($LASTEXITCODE -ne 0) {
    Write-Host "L'envoi vers GitHub a échoué. Le travail est sauvegardé localement, relance ce script plus tard." -ForegroundColor Red
} else {
    Write-Host "Séance enregistrée et envoyée sur GitHub." -ForegroundColor Green
}
Read-Host "Appuie sur Entrée pour fermer"
