# Lancement en une commande (Windows PowerShell) :
#   powershell -ExecutionPolicy Bypass -File lancer.ps1
#   powershell -ExecutionPolicy Bypass -File lancer.ps1 --verifier
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) {
    Write-Host "Création de l'environnement virtuel (.venv)"
    py -3.11 -m venv .venv
}
& .\.venv\Scripts\Activate.ps1

$marque = ".venv\.installe"
$aJour = (Test-Path $marque) -and
    ((Get-Item requirements.txt).LastWriteTime -lt (Get-Item $marque).LastWriteTime) -and
    ((Get-Item requirements-dev.txt).LastWriteTime -lt (Get-Item $marque).LastWriteTime)
if (-not $aJour) {
    Write-Host "Installation des dépendances (première fois : quelques minutes)"
    python -m pip install --quiet --upgrade pip
    python -m pip install --quiet -r requirements.txt -r requirements-dev.txt
    New-Item -ItemType File -Force $marque | Out-Null
}

python lancer.py @args
exit $LASTEXITCODE
