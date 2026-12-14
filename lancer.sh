#!/usr/bin/env bash
# Lancement en une commande (macOS, Linux, Git Bash) :
#   bash lancer.sh              installe si besoin, puis données → modèle → API → interface
#   bash lancer.sh --verifier   installe si besoin, puis tests, ruff et mypy
#   bash lancer.sh --rag        en plus : RAG local du TP7 (PyTorch CPU, embeddings, Ollama)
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

if [[ " $* " == *" --rag "* ]]; then
  if [ ! -f .venv/.rag ]; then
    echo "Installation du RAG (PyTorch CPU, sentence-transformers, ChromaDB : environ 1 Go)"
    python -m pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
    python -m pip install --quiet -r requirements-rag.txt
    touch .venv/.rag
  fi
  EMB=$(grep -s '^EMB_MODEL=' .env | cut -d= -f2-); EMB=${EMB:-ibm-granite/granite-embedding-107m-multilingual}
  HF_HUB_OFFLINE=1 python -c "from sentence_transformers import SentenceTransformer as S; S('$EMB')" 2>/dev/null \
    || { echo "Téléchargement du modèle d'embedding $EMB (214 Mo)"; \
         python -c "from sentence_transformers import SentenceTransformer as S; print('dimension', S('$EMB').encode(['test']).shape[1])"; }
  [ -f .env ] || { cp .env.rag.example .env; echo "HF_HUB_OFFLINE=1" >> .env; echo ".env créé depuis .env.rag.example"; }
  if command -v ollama > /dev/null; then
    MODELE=$(grep -s '^LLM_MODEL=' .env | cut -d= -f2-); MODELE=${MODELE:-qwen2.5:3b}
    ollama list 2>/dev/null | grep -q "^$MODELE" || ollama pull "$MODELE"
  else
    echo "ATTENTION : Ollama absent. macOS : brew install ollama (ou https://ollama.com/download), puis ollama serve."
    echo "            Sans lui, la recherche fonctionne mais les réponses générées sont indisponibles."
  fi
fi

exec python lancer.py "$@"
