"""Le RAG du TP7 branché dans l'API de planification, testé sans ses bibliothèques lourdes.

Un faux pipeline remplace RagPipeline : ces tests tournent partout, CI comprise. Le vrai
pipeline (embeddings, ChromaDB) est testé par tests/test_rag.py quand il est installé.
"""
from __future__ import annotations

import sys
import types

import pytest

from api import main

HIT = {"texte": "…", "source": "TP3_planification.md", "section": "Les hypothèses", "tp": "TP3", "score": 0.8123}


class FauxRag:
    """Même interface que rag.generate.RagPipeline."""

    def __init__(self, hors_corpus: bool = False) -> None:
        self.hors_corpus = hors_corpus
        self.questions: list[str] = []
        self.llm = types.SimpleNamespace(config=types.SimpleNamespace(model="qwen2.5:3b", is_local=True))
        col = types.SimpleNamespace(name="cours", count=lambda: 42)
        self.retriever = types.SimpleNamespace(col=col, emb=object())

    def ask(self, question: str, k: int = 4, tp: str | None = None) -> dict:
        self.questions.append(question)
        if self.hors_corpus:
            answer = {"reponse": "Le cours ne traite pas cette question.", "citations": [],
                      "confiance": 0.0, "hors_corpus": True}
        else:
            answer = {"reponse": "La capacité vaut 110 % du 3e quartile de la charge.", "confiance": 0.8,
                      "hors_corpus": False,
                      "citations": [{"source": "TP3_planification.md", "section": "Les hypothèses",
                                     "extrait": "110 % du 3e quartile"}]}
        return {"answer": answer, "hits": [HIT], "llm_appele": not self.hors_corpus,
                "citations_rejetees": 0, "latence_s": 1.5}


@pytest.fixture()
def api_rag(api):
    main.app.state.rag = FauxRag()
    yield api
    main.app.state.rag = None


def test_routes_rag_sans_rag_repondent_503(api):
    main.app.state.rag = None
    for methode, route, corps in [("post", "/v1/rag/ask", {"question": "capacité ?"}),
                                  ("get", "/v1/rag/stats", None), ("post", "/v1/rag/ingest", None)]:
        r = getattr(api, methode)(route, **({"json": corps} if corps else {}))
        assert r.status_code == 503 and "lancer.sh --rag" in r.json()["detail"]


def test_ask_et_stats(api_rag):
    r = api_rag.post("/v1/rag/ask", json={"question": "Comment est calculée la capacité ?", "tp": "TP3"})
    corps = r.json()
    assert r.status_code == 200 and corps["sources"][0]["score"] == 0.81
    assert corps["answer"]["citations"][0]["source"] == "TP3_planification.md"
    assert api_rag.get("/v1/rag/stats").json() == {"collection": "cours", "chunks": 42,
                                                   "modele_llm": "qwen2.5:3b", "local": True}


@pytest.mark.parametrize("corps", [{"question": "ok"}, {"question": "une question", "tp": "cinq"},
                                   {"question": "une question", "k": 0}])
def test_ask_refuse_les_entrees_invalides(api_rag, corps):
    assert api_rag.post("/v1/rag/ask", json=corps).status_code == 422


def test_ingest(api_rag, monkeypatch):
    faux = types.ModuleType("rag.ingest")
    faux.ingerer = lambda col, emb: {"TP3_planification.md": {"chunks": 5, "tronques": 0}}
    monkeypatch.setitem(sys.modules, "rag.ingest", faux)
    corps = api_rag.post("/v1/rag/ingest").json()
    assert corps["total"] == 42 and corps["fichiers"]["TP3_planification.md"]["chunks"] == 5


def test_agent_passe_la_main_a_la_documentation(api_rag):
    """Hors de ses outils de calcul, l'agent répond depuis la documentation, avec citations."""
    corps = api_rag.post("/agent", json={"question": "Pourquoi la capacité vaut-elle 110 % ?"}).json()
    assert corps["intention"] == "documentation"
    assert corps["donnees"]["citations"][0]["extrait"] == "110 % du 3e quartile"


def test_agent_garde_ses_outils_pour_le_calcul(api_rag):
    corps = api_rag.post("/agent", json={"question": "grève à l'usine 1002"}).json()
    assert corps["intention"] == "scenario" and main.app.state.rag.questions == []


def test_agent_reste_indetermine_si_le_rag_s_abstient(api_rag):
    main.app.state.rag = FauxRag(hors_corpus=True)
    corps = api_rag.post("/agent", json={"question": "Quel temps fait-il ?"}).json()
    assert corps["intention"] == "INDETERMINE" and "Je ne sais pas" in corps["texte"]


def test_question_trop_courte_pas_envoyee_au_rag(service_demo):
    rag = FauxRag()
    assert service_demo.demander("ok", rag)["intention"] == "INDETERMINE" and rag.questions == []


def test_charger_rag(monkeypatch):
    monkeypatch.setenv("RAG_ACTIF", "0")
    assert main.charger_rag() is None
    monkeypatch.setenv("RAG_ACTIF", "1")
    monkeypatch.setitem(sys.modules, "rag.generate", None)  # import impossible
    assert main.charger_rag() is None
    faux = types.ModuleType("rag.generate")
    faux.RagPipeline = FauxRag
    monkeypatch.setitem(sys.modules, "rag.generate", faux)
    assert isinstance(main.charger_rag(), FauxRag)


def test_application_de_secours_rag_main(monkeypatch):
    """api.rag_main n'expose que le RAG : utile si l'API complète pose problème (T6)."""
    import importlib

    from fastapi.testclient import TestClient

    faux = types.ModuleType("rag.generate")
    faux.RagPipeline = FauxRag
    monkeypatch.setitem(sys.modules, "rag.generate", faux)
    monkeypatch.delitem(sys.modules, "api.rag_main", raising=False)
    rag_main = importlib.import_module("api.rag_main")
    with TestClient(rag_main.app) as client:
        assert client.get("/health").json() == {"status": "ok", "rag": True}
        assert client.get("/v1/rag/stats").json()["chunks"] == 42
