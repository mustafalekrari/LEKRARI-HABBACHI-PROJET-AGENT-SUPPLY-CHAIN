# TP7 — RAG local : la documentation qui répond, avec ses sources

Le TP7 ajoute un second moteur à l'agent. Les outils de calcul (prévision, solveur,
scénarios) répondent aux questions chiffrées ; un **RAG local** répond aux questions sur
la méthode, les hypothèses et l'utilisation du projet, en citant ses sources. Rien ne
quitte la machine : modèle de langage servi par Ollama (`qwen2.5:3b`), embeddings
`granite-embedding-107m-multilingual`, index ChromaDB dans `data/chroma/`.

## Le corpus

| Fichier | Origine |
| --- | --- |
| `Chapitre4_support.md`, `TP7_prerequis.md` | kit du cours (inchangés) |
| `TP1_cadrage_supply_chain.md` à `TP6_paquet.md` | documentation du projet, copiée par `scripts/preparer_corpus.py` |

Le numéro de TP dans le nom devient la métadonnée `tp` : `t5_recherche.py "question" TP3`
limite la recherche à la planification.

## Le relais entre l'agent et le RAG

Une question que l'agent ne sait pas traiter avec ses outils (`INDETERMINE`) est
transmise au RAG. Si le RAG trouve une réponse citée, l'API la renvoie avec l'intention
`documentation` et ses citations, que la page affiche sous la réponse. Si le RAG
s'abstient aussi, l'agent garde `INDETERMINE`. Les questions de calcul ne passent jamais
par le RAG : un chiffre de plan vient toujours du solveur.

| Question | Qui répond |
| --- | --- |
| « Le fournisseur du groupe S a 2 semaines de retard » | outils : scénario chiffré |
| « Comment la capacité d'une usine est-elle calculée ? » | RAG : réponse citée de `TP3_planification.md` |
| « Quelle est la capitale de l'Australie ? » | personne : `INDETERMINE` |

## Les trois barrières de l'abstention (kit)

1. le **seuil** `RAG_SEUIL` : sous ce score, abstention sans appel au modèle ;
2. la **consigne** (règle 3 du prompt) : s'abstenir si les passages ne suffisent pas ;
3. le **code** (`verifier_citations`) : une citation absente des passages est retirée ;
   sans citation valable, la réponse devient une abstention.

## Lancer et mesurer

```bash
bash lancer.sh --rag            # installe PyTorch CPU et le RAG, télécharge les modèles, indexe, lance tout
bash scripts/tp7_mesures.sh     # rejoue T0 à T8 et range les sorties dans docs/tp7-sorties/
```

Sans le RAG installé, l'application fonctionne comme au TP6 : `/v1/rag/*` répond 503 et
les tests du kit (`tests/test_rag.py`) sont ignorés au lieu d'échouer. Le branchement est
testé sans bibliothèques lourdes par `tests/test_rag_integration.py` (faux pipeline).

Les mesures (latences, rappel@k, seuil, injections) se relèvent sur le poste du binôme
et se reportent dans `docs/RAPPORT_TP7.md`.
