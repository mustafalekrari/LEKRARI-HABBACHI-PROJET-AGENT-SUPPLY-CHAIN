# Lancement en une commande (Windows PowerShell), depuis le dossier du dépôt :
#   powershell -ExecutionPolicy Bypass -File lancer.ps1
#   powershell -ExecutionPolicy Bypass -File lancer.ps1 --verifier
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Un Python 3.11 à 3.13 (les roues de numpy, scikit-learn et PuLP existent pour ces versions)
function Test-Python([string[]]$Commande) {
    try {
        & $Commande[0] $Commande[1..9] -c "import sys; sys.exit(0 if (3, 11) <= sys.version_info[:2] <= (3, 13) else 1)" 2>$null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

function Find-Python {
    foreach ($c in @(@("py", "-3.11"), @("py", "-3.12"), @("py", "-3.13"), @("python"), @("python3"))) {
        if ((Get-Command $c[0] -ErrorAction SilentlyContinue) -and (Test-Python $c)) {
            return (& $c[0] $c[1..9] -c "import sys; print(sys.executable)")
        }
    }
    # Aucun Python compatible : uv télécharge un Python 3.11 isolé, sans droits administrateur
    $uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
    if (-not $uv) {
        Write-Host "Aucun Python 3.11 à 3.13 trouvé : installation de uv (gestionnaire de Python, astral.sh)"
        powershell -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
        $uv = Join-Path $HOME ".local\bin\uv.exe"
    }
    & $uv python install 3.11 | Out-Host
    return (& $uv python find 3.11)
}

if (-not (Test-Path ".venv")) {
    $py = Find-Python
    Write-Host "Création de l'environnement virtuel (.venv) avec $py"
    & $py -m venv .venv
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

if ($args -contains "--rag") {
    if (-not (Test-Path ".venv\.rag")) {
        Write-Host "Installation du RAG (PyTorch CPU, sentence-transformers, ChromaDB : environ 1 Go)"
        python -m pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
        python -m pip install --quiet -r requirements-rag.txt
        New-Item -ItemType File -Force ".venv\.rag" | Out-Null
    }
    if (-not (Test-Path ".env")) {
        Copy-Item .env.rag.example .env
        Write-Host ".env créé depuis .env.rag.example"
    }
    python -c "from sentence_transformers import SentenceTransformer as S; print('embeddings : dimension', S('ibm-granite/granite-embedding-107m-multilingual').encode(['test']).shape[1])"
    if (Get-Command ollama -ErrorAction SilentlyContinue) {
        if (-not ((ollama list) -match "^qwen2.5:3b")) { ollama pull qwen2.5:3b }
    } else {
        Write-Host "ATTENTION : Ollama absent (https://ollama.com/download). Sans lui, les réponses générées sont indisponibles."
    }
}

python lancer.py @args
exit $LASTEXITCODE
