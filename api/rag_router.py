"""Routes /v1/rag : poser une question, réingérer, consulter l'état de l'index (TP7)."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from rag.schemas import RagAnswer

router = APIRouter(prefix="/v1/rag", tags=["rag"])
SANS_RAG = (
    "RAG non initialisé : bash lancer.sh --rag (bibliothèques, modèle d'embedding, Ollama), "
    "puis python -m rag.ingest."
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    k: int = Field(default=4, ge=1, le=10)
    tp: str | None = Field(default=None, pattern=r"^TP\d+$")


class AskResponse(BaseModel):
    answer: RagAnswer
    sources: list[dict[str, Any]]
    llm_appele: bool
    citations_rejetees: int = 0
    latence_s: float | None = None


def get_rag(request: Request) -> Any:
    rag = getattr(request.app.state, "rag", None)
    if rag is None:
        raise HTTPException(status_code=503, detail=SANS_RAG)
    return rag


def sources(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"source": h["source"], "section": h["section"], "score": round(h["score"], 2)} for h in hits]


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest, request: Request) -> AskResponse:
    r = get_rag(request).ask(req.question, k=req.k, tp=req.tp)
    return AskResponse(
        answer=r["answer"],
        sources=sources(r["hits"]),
        llm_appele=r["llm_appele"],
        citations_rejetees=r.get("citations_rejetees", 0),
        latence_s=r.get("latence_s"),
    )


@router.post("/ingest")
def ingest(request: Request) -> dict[str, Any]:
    rag = get_rag(request)
    from rag.ingest import ingerer

    bilan = ingerer(col=rag.retriever.col, emb=rag.retriever.emb)
    return {"fichiers": bilan, "total": rag.retriever.col.count()}


@router.get("/stats")
def stats(request: Request) -> dict[str, Any]:
    rag = get_rag(request)
    col = rag.retriever.col
    return {
        "collection": col.name,
        "chunks": col.count(),
        "modele_llm": rag.llm.config.model,
        "local": rag.llm.config.is_local,
    }
