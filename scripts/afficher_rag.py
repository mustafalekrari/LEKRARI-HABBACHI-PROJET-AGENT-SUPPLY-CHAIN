"""Met en forme la réponse JSON de /v1/rag/ask lue sur l'entrée standard (utilisé par ask_rag)."""
import json
import sys

r = json.load(sys.stdin)
if "answer" not in r:
    print(r)
    raise SystemExit(1)
a = r["answer"]
print(a["reponse"])
print(f"hors_corpus : {a['hors_corpus']}   confiance : {a['confiance']}   "
      f"llm_appele : {r['llm_appele']}   latence : {r.get('latence_s')} s")
print("Citations :")
for c in a["citations"]:
    print(f"  [{c['source']} | {c['section']}] {c['extrait']}")
print("Passages retrouves :")
for s in r["sources"]:
    print(f"  {s['score']:.2f}  {s['source']}  {s['section']}")
