#!/usr/bin/env bash
# Recompile les comptes rendus et les place à la racine du dépôt (noms du fil rouge du module).
# Usage : bash docs/comptes-rendus/compiler.sh   (pdflatex requis)
set -euo pipefail
cd "$(dirname "$0")"
declare -A NOMS=(
  [tp1]="compte_rendu_yazid_habbachi_et_mustapha_lekrari.pdf"
  [tp2_et_3]="compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp2_et_3.pdf"
  [tp4]="compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp4.pdf"
  [tp5]="compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp5.pdf"
  [tp6]="compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp6.pdf"
)
for source in tp1 tp2_et_3 tp4 tp5 tp6; do
  pdflatex -interaction=nonstopmode -halt-on-error "$source.tex" > /dev/null
  pdflatex -interaction=nonstopmode -halt-on-error "$source.tex" > /dev/null
  cp "$source.pdf" "../../${NOMS[$source]}"
  echo "${NOMS[$source]}"
done
rm -f ./*.aux ./*.log ./*.out ./*.pdf
