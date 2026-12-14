#!/usr/bin/env bash
# Lancement en une commande (macOS, Linux, Git Bash) :
#   bash lancer.sh              installe si besoin, puis données → modèle → API → interface
#   bash lancer.sh --verifier   installe si besoin, puis tests, ruff et mypy
set -euo pipefail
cd "$(dirname "$0")"

PY=$(command -v python3.11 || command -v python3 || command -v python)
if [ ! -d .venv ]; then
  echo "Création de l'environnement virtuel (.venv) avec $("$PY" --version)"
  "$PY" -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate

if [ ! -f .venv/.installe ] || [ requirements.txt -nt .venv/.installe ] || [ requirements-dev.txt -nt .venv/.installe ]; then
  echo "Installation des dépendances (première fois : quelques minutes)"
  python -m pip install --quiet --upgrade pip
  python -m pip install --quiet -r requirements.txt -r requirements-dev.txt
  touch .venv/.installe
fi

exec python lancer.py "$@"
