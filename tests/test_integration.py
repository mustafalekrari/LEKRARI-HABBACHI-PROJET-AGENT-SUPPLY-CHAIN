"""Tests d'intégration : démarrage réel de l'API et erreurs du solveur."""
import pytest
from fastapi.testclient import TestClient

from api import main
from api.model import load_service
from supplychain_app import prevision


def test_demarrage_charge_donnees_et_modele(monkeypatch, dossier_demo, modele_demo):
    """Le lifespan lit SUPPLYCHAIN_DONNEES et SUPPLYCHAIN_MODELE : aucun chemin codé en dur."""
    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(dossier_demo))
    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(modele_demo.chemin))
    prevision.charger_modele.cache_clear()
    with TestClient(main.app) as client:
        corps = client.get("/health").json()
    prevision.charger_modele.cache_clear()
    assert corps["donnees"] == "demo" and corps["artefact"].endswith("prevision.joblib")


def test_demarrage_sans_modele_repond_503(monkeypatch, dossier_demo, tmp_path):
    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(dossier_demo))
    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(tmp_path / "absent.joblib"))
    prevision.charger_modele.cache_clear()
    with TestClient(main.app) as client:
        r = client.get("/health")
    prevision.charger_modele.cache_clear()
    assert r.status_code == 503


def test_load_service_signale_les_donnees_absentes(monkeypatch, tmp_path):
    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(tmp_path))
    with pytest.raises(FileNotFoundError):
        load_service()


@pytest.mark.parametrize(
    ("route", "corps", "methode"),
    [
        ("/plan", {}, "planifier"),
        ("/scenario", {"type": "greve", "cible": "1001"}, "simuler"),
        ("/agent", {"question": "plan de production"}, "demander"),
    ],
)
def test_echec_du_solveur_donne_500(api, service_demo, monkeypatch, route, corps, methode):
    def panne(*_, **__):
        raise RuntimeError("statut Infeasible")

    monkeypatch.setattr(service_demo, methode, panne)
    r = api.post(route, json=corps)
    assert r.status_code == 500 and "solveur" in r.json()["detail"]


def test_agent_erreur_metier_donne_422(api, service_demo, monkeypatch):
    def refus(*_, **__):
        raise ValueError("groupe de produits inconnu : Z")

    monkeypatch.setattr(service_demo, "demander", refus)
    r = api.post("/agent", json={"question": "retard fournisseur groupe Z"})
    assert r.status_code == 422 and r.json()["detail"] == "groupe de produits inconnu : Z"


def test_refus_sans_message(api, service_demo, monkeypatch):
    def refus(*_, **__):
        raise KeyError()

    monkeypatch.setattr(service_demo, "prevoir", refus)
    assert api.post("/prevision", json={"produit": "X"}).status_code == 422
