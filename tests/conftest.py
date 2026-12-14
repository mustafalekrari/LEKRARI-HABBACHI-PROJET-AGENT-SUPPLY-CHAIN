"""Fixtures partagées.

Les tests tournent hors ligne sur le réseau de démonstration (src/make_demo.py), entraîné
dans un dossier temporaire : ils n'écrasent jamais models/ ni data/ du dépôt. Les tests
marqués « donnees_reelles » utilisent data/supplygraph/ s'il a été téléchargé.
"""
from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Le RAG du TP7 (modèle d'embedding, index) n'est jamais chargé par les tests de l'API :
# ses propres tests sont dans tests/test_rag.py et tests/test_rag_integration.py.
os.environ["RAG_ACTIF"] = "0"

ROOT = Path(__file__).resolve().parents[1]
DONNEES_REELLES = ROOT / "data" / "supplygraph"


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def cadrage_dir(root: Path) -> Path:
    return root / "docs" / "cadrage"


@pytest.fixture(scope="session")
def dossier_demo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from src.make_demo import fabriquer

    return fabriquer(tmp_path_factory.mktemp("demo") / "demo")


@pytest.fixture(scope="session")
def reseau_demo(dossier_demo: Path):
    from supplychain_app.donnees import charger_reseau

    return charger_reseau(dossier_demo)


@pytest.fixture(scope="session")
def modele_demo(reseau_demo, tmp_path_factory: pytest.TempPathFactory):
    """Entraîne une fois, dans un dossier temporaire, le modèle du réseau de démonstration."""
    import joblib

    from src import train
    from supplychain_app import prevision

    chemin = tmp_path_factory.mktemp("modele") / "prevision.joblib"
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SUPPLYCHAIN_MODELE", str(chemin))
        metriques = train.entrainer(reseau_demo)
    prevision.charger_modele.cache_clear()
    modele = joblib.load(chemin)
    modele.chemin = chemin
    modele.metriques = metriques
    return modele


@pytest.fixture(scope="session")
def agent_demo(reseau_demo, modele_demo):
    from supplychain_app.agent import Agent

    return Agent(reseau_demo, modele_demo)


@pytest.fixture(scope="session")
def service_demo(agent_demo):
    from api.model import ServicePlanification

    return ServicePlanification(agent_demo, artefact="prevision.joblib")


@pytest.fixture()
def api(service_demo) -> Iterator[TestClient]:
    """Client HTTP sur l'API, avec le service de démonstration déjà chargé."""
    from api.main import app

    with TestClient(app) as client:
        app.state.service = service_demo
        yield client


@pytest.fixture()
def api_sans_service() -> Iterator[TestClient]:
    from api.main import app

    with TestClient(app) as client:
        app.state.service = None
        yield client
