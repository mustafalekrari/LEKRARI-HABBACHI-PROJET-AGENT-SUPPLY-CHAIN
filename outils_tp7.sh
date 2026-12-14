# Fonctions du TP7 pour macOS et Linux (équivalent de outils_tp7.ps1).
# Chargement, dans chaque terminal : source outils_tp7.sh
#   ask_llm "question"                 appel direct du modèle (Ollama)
#   ask_rag "question" [k] [TP3]       POST /v1/rag/ask, réponse mise en forme
#   ask_rag_brut "question"            JSON complet (citations_rejetees, sources…)
#   rag_stats                          GET /v1/rag/stats
#   test_ollama                        modèles disponibles sur le serveur
API_URL=${SUPPLYCHAIN_API_URL:-http://127.0.0.1:8000}
OLLAMA_URL=${LLM_BASE_URL:-http://localhost:11434/v1}

_corps_rag() {
  python3 -c 'import json,sys; q,k,tp=sys.argv[1],int(sys.argv[2]),sys.argv[3]
c={"question":q,"k":k}
if tp: c["tp"]=tp
print(json.dumps(c, ensure_ascii=False))' "$1" "${2:-4}" "${3:-}"
}

ask_rag_brut() {
  curl -s -X POST "$API_URL/v1/rag/ask" -H "Content-Type: application/json" \
       -d "$(_corps_rag "$@")" | python3 -m json.tool --no-ensure-ascii
}

ask_rag() {
  curl -s -X POST "$API_URL/v1/rag/ask" -H "Content-Type: application/json" -d "$(_corps_rag "$@")" \
  | python3 "$(dirname "${BASH_SOURCE[0]:-$0}")/scripts/afficher_rag.py"
}

rag_stats() { curl -s "$API_URL/v1/rag/stats" | python3 -m json.tool --no-ensure-ascii; }

test_ollama() { curl -s "${OLLAMA_URL%/v1}/api/tags" | python3 -c 'import json,sys; print([m["name"] for m in json.load(sys.stdin)["models"]])'; }

ask_llm() {
  python3 - "$1" <<'PY'
import sys
from llm.client import LLMClient
llm = LLMClient()
print(llm.chat("Tu réponds en français, en une phrase.", sys.argv[1]).strip())
print(f"latence {llm.last_latency_s:.1f} s, tokens {llm.last_usage}")
PY
}

echo "Fonctions du TP7 chargées : ask_llm, ask_rag, ask_rag_brut, rag_stats, test_ollama"
