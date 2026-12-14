# Démarrage en UNE commande sur un ordinateur neuf (Windows PowerShell), sans rien cloner à la main :
#
#   irm https://raw.githubusercontent.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN/main/demarrer.ps1 | iex
#
# Le dépôt est récupéré dans %USERPROFILE%\LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN (variable
# SUPPLYCHAIN_DOSSIER pour en choisir un autre), puis lancer.ps1 fait le reste.
# Pour vérifier au lieu de lancer : $env:SUPPLYCHAIN_OPTIONS = "--verifier" avant la commande.
$ErrorActionPreference = "Stop"
$depot = "https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN"
$dossier = if ($env:SUPPLYCHAIN_DOSSIER) { $env:SUPPLYCHAIN_DOSSIER } else { Join-Path $HOME "LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN" }

if (Test-Path (Join-Path $dossier ".git")) {
    Write-Host "Dépôt déjà présent dans $dossier : mise à jour"
    git -C $dossier pull --ff-only
} elseif (Get-Command git -ErrorAction SilentlyContinue) {
    Write-Host "Téléchargement du dépôt dans $dossier"
    git clone --depth 1 "$depot.git" $dossier
} else {
    Write-Host "Git absent : téléchargement de l'archive du dépôt dans $dossier"
    $zip = Join-Path $env:TEMP "supplychain-agent.zip"
    Invoke-WebRequest "$depot/archive/refs/heads/main.zip" -OutFile $zip -UseBasicParsing
    $tmp = Join-Path $env:TEMP "supplychain-agent"
    Expand-Archive $zip -DestinationPath $tmp -Force
    Move-Item (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName $dossier
}

$options = if ($env:SUPPLYCHAIN_OPTIONS) { $env:SUPPLYCHAIN_OPTIONS.Split(" ") } else { @() }
powershell -ExecutionPolicy Bypass -File (Join-Path $dossier "lancer.ps1") @options
