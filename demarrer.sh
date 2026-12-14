#!/usr/bin/env bash
# Démarrage en UNE commande sur un ordinateur neuf (macOS, Linux), sans rien cloner à la main :
#
#   curl -fsSL https://raw.githubusercontent.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN/main/demarrer.sh | bash
#
# Options (après « bash -s -- ») : --verifier, --sans-ui, --rag. Exemple :
#   curl -fsSL .../demarrer.sh | bash -s -- --verifier
#
# Le dépôt est récupéré dans ~/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN (variable SUPPLYCHAIN_DOSSIER
# pour en choisir un autre), puis lancer.sh fait le reste : Python, dépendances, données, modèle, API, page.
set -euo pipefail
DEPOT="https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN"
DOSSIER="${SUPPLYCHAIN_DOSSIER:-$HOME/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN}"

if [ -d "$DOSSIER/.git" ]; then
  echo "Dépôt déjà présent dans $DOSSIER : mise à jour"
  git -C "$DOSSIER" pull --ff-only || echo "(mise à jour impossible, on garde la version locale)"
elif command -v git > /dev/null; then
  echo "Téléchargement du dépôt dans $DOSSIER"
  git clone --depth 1 "$DEPOT.git" "$DOSSIER"
else
  echo "Git absent : téléchargement de l'archive du dépôt dans $DOSSIER"
  mkdir -p "$DOSSIER"
  curl -fsSL "$DEPOT/archive/refs/heads/main.tar.gz" | tar xz --strip-components=1 -C "$DOSSIER"
fi

cd "$DOSSIER"
exec bash lancer.sh "$@" < /dev/null
