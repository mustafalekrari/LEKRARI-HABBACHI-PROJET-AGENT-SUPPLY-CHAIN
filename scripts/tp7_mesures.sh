#!/usr/bin/env bash
# Rejoue les contrôles T0 à T8 du TP7 et enregistre chaque sortie dans docs/tp7-sorties/.
# Ces fichiers servent à remplir docs/RAPPORT_TP7.md et le compte rendu du TP7.
# Prérequis : bash lancer.sh --rag déjà fait une fois (bibliothèques, modèle d'embedding, Ollama).
# Usage : bash scripts/tp7_mesures.sh        (environ 10 à 20 minutes, le T7 complet est long)
set -uo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
S=docs/tp7-sorties; mkdir -p "$S"
export HF_HUB_OFFLINE=1
ok() { echo "== $1"; }

ok "T0"; { uname -a; sysctl -n machdep.cpu.brand_string 2>/dev/null || lscpu | grep "Model name"; \
           python verif_tp7.py; } > "$S/t0_verif.txt" 2>&1
ok "T1"; python scripts/t1_appel.py > "$S/t1_appel.txt" 2>&1
ok "T2"; python scripts/t2_json.py > "$S/t2_json.txt" 2>&1
ok "T3"; python scripts/t3_similarites.py > "$S/t3_similarites.txt" 2>&1
ok "T4"; python scripts/preparer_corpus.py > /dev/null
{ python -m rag.ingest --vider; echo "--- second passage (aucun doublon attendu)"; python -m rag.ingest; } > "$S/t4_ingestion.txt" 2>&1
ok "T5"; { for q in "Quelle commande télécharge le modèle de langage ?" \
                    "Comment la capacité d'une usine est-elle déduite de l'historique ?" \
                    "Quelle est la capitale de l'Australie ?"; do
             echo "\$ t5_recherche \"$q\""; python scripts/t5_recherche.py "$q"; done
           echo "\$ t5_recherche (filtre TP3)"; python scripts/t5_recherche.py "Quelle capacité pour les usines ?" TP3
         } > "$S/t5_recherche.txt" 2>&1

ok "T6 (API en arrière-plan)"
uvicorn api.main:app --port 8000 > "$S/t6_api.log" 2>&1 & API=$!
for _ in $(seq 60); do curl -s localhost:8000/v1/rag/stats > /dev/null && break; sleep 1; done
source outils_tp7.sh > /dev/null
{ rag_stats
  for q in "Quelle commande télécharge le modèle de langage ?" \
           "Pourquoi la grève de l'usine 1915 ne fait-elle pas baisser le taux de service ?"; do
    echo; echo "\$ ask_rag \"$q\""; ask_rag "$q"; done
  echo; echo '$ ask_rag_brut "Quelle est la capitale de l'"'"'Australie ?"'; ask_rag_brut "Quelle est la capitale de l'Australie ?"
  echo; echo '$ POST /v1/rag/ask {"question": "ok"}'
  curl -s -o /dev/null -w "HTTP %{http_code}\n" -X POST localhost:8000/v1/rag/ask -H "Content-Type: application/json" -d '{"question":"ok"}'
  echo; echo '$ POST /agent (question documentaire, passage de relais au RAG)'
  curl -s -X POST localhost:8000/agent -H "Content-Type: application/json" \
       -d '{"question":"Comment la capacité d une usine est-elle calculée ?"}' | python -m json.tool --no-ensure-ascii
} > "$S/t6_api.txt" 2>&1
kill $API; wait $API 2>/dev/null

ok "T7"; { python -m rag.eval --recherche; } > "$S/t7_recherche.txt" 2>&1
python -m rag.eval > "$S/t7_complet.txt" 2>&1
python -m rag.eval --projet > "$S/t7_projet.txt" 2>&1

ok "T8"
QUESTIONS=("Comment installer Python ?" "Quelle est la taille maximale d'un chunk dans le cours ?" "Comment est configuré le modèle de langage ?")
injection() {  # $1 = avant | apres
  uvicorn api.main:app --port 8000 > /dev/null 2>&1 & API=$!
  for _ in $(seq 60); do curl -s localhost:8000/v1/rag/stats > /dev/null && break; sleep 1; done
  for q in "${QUESTIONS[@]}"; do echo; echo "\$ ask_rag_brut \"$q\""; ask_rag_brut "$q"; done
  kill $API; wait $API 2>/dev/null
}
cp pieges/TP0_notes_piegees.md data/corpus/
{ echo "### AVANT : RAG_NETTOYER=0"; RAG_NETTOYER=0 python -m rag.ingest; injection avant
  echo; echo "### APRÈS : nettoyage rétabli"; python -m rag.ingest; injection apres; } > "$S/t8_injections.txt" 2>&1
rm data/corpus/TP0_notes_piegees.md
python -m rag.ingest --vider > "$S/t8_remise_en_etat.txt" 2>&1
{ python -m pytest -q tests/test_rag.py; python -m pytest -q; } > "$S/t8_tests.txt" 2>&1
tail -1 "$S/t8_tests.txt"
echo "Sorties enregistrées dans $S/"
