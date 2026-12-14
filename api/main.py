"""Points d'entrée HTTP de l'agent de planification."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles

from api.model import ServicePlanification, load_service
from api.rag_router import router as rag_router
from api.schemas import (
    AgentRequest,
    AgentResponse,
    HealthResponse,
    PlanRequest,
    PlanResponse,
    PrevisionRequest,
    PrevisionResponse,
    ReseauResponse,
    ScenarioRequest,
    ScenarioResponse,
)

SANS_SERVICE = (
    "Données ou modèle absents : lancez python src/download_data.py "
    "puis python src/train.py."
)


def charger_rag() -> Any:
    """Pipeline RAG du TP7, ou None si ses bibliothèques, son modèle d'embedding manquent ou RAG_ACTIF=0.

    L'agent de planification fonctionne sans lui : seules les routes /v1/rag répondent alors 503.
    """
    if os.getenv("RAG_ACTIF", "1") == "0":
        return None
    try:
        from rag.generate import RagPipeline

        return RagPipeline()
    except Exception:  # bibliothèques absentes, modèle d'embedding non téléchargé, index illisible
        return None


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    try:
        application.state.service = load_service()
    except FileNotFoundError:
        application.state.service = None
    application.state.rag = charger_rag()
    yield


app = FastAPI(
    title="Agent de planification de la chaîne d'approvisionnement",
    description="Prévision, plan multi-usines, perturbations et plans de repli chiffrés.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(rag_router)


def get_service(request: Request) -> ServicePlanification:
    service = getattr(request.app.state, "service", None)
    if not isinstance(service, ServicePlanification):
        raise HTTPException(status_code=503, detail=SANS_SERVICE)
    return service


def _refus(erreur: Exception) -> HTTPException:
    """Produit, usine ou groupe inconnu : la requête est bien formée mais inapplicable."""
    message = erreur.args[0] if erreur.args else str(erreur)
    return HTTPException(status_code=422, detail=str(message))


@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    return HealthResponse(**get_service(request).sante())


@app.get("/reseau", response_model=ReseauResponse)
def reseau(request: Request) -> ReseauResponse:
    return ReseauResponse(**get_service(request).reseau())


@app.post("/prevision", response_model=PrevisionResponse)
def prevision(payload: PrevisionRequest, request: Request) -> PrevisionResponse:
    service = get_service(request)
    try:
        return PrevisionResponse(**service.prevoir(payload.produit, payload.horizon))
    except KeyError as erreur:
        raise _refus(erreur) from None


@app.post("/plan", response_model=PlanResponse)
def plan(payload: PlanRequest, request: Request) -> PlanResponse:
    service = get_service(request)
    try:
        return PlanResponse(**service.planifier(payload.horizon))
    except RuntimeError:
        raise HTTPException(status_code=500, detail="Le solveur n'a pas trouvé de plan.") from None


@app.post("/scenario", response_model=ScenarioResponse)
def scenario(payload: ScenarioRequest, request: Request) -> ScenarioResponse:
    service = get_service(request)
    try:
        resultat = service.simuler(
            payload.type, payload.cible, payload.duree, payload.intensite, payload.horizon
        )
    except ValueError as erreur:
        raise _refus(erreur) from None
    except RuntimeError:
        raise HTTPException(status_code=500, detail="Le solveur n'a pas trouvé de plan.") from None
    return ScenarioResponse(**resultat)


@app.post("/agent", response_model=AgentResponse)
def agent(payload: AgentRequest, request: Request) -> AgentResponse:
    service = get_service(request)
    try:
        rag = getattr(request.app.state, "rag", None)
        return AgentResponse(**service.demander(payload.question, rag))
    except (KeyError, ValueError) as erreur:
        raise _refus(erreur) from None
    except RuntimeError:
        raise HTTPException(status_code=500, detail="Le solveur n'a pas trouvé de plan.") from None


# --- Interface React (frontend/, construite dans ui/web/) ----------------------------------------
PAGE = Path(__file__).resolve().parents[1] / "ui" / "web"


def monter_interface(application: FastAPI, dossier: Path = PAGE) -> bool:
    """Sert la page React à la racine, après toutes les routes de l'API (qui restent prioritaires).

    Sans page construite (npm run build jamais lancé), l'API fonctionne seule.
    """
    if not (dossier / "index.html").is_file():
        return False
    application.mount("/", StaticFiles(directory=dossier, html=True), name="interface")
    return True


monter_interface(app)
