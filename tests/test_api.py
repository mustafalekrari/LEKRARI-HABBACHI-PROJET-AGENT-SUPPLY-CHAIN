"""Tests du contrat de l'API : entrées refusées, réponses conformes, erreurs lisibles."""
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

ROUTES_POST = ["/prevision", "/plan", "/scenario", "/agent"]


def test_health(api):
    r = api.get("/health")
    assert r.status_code == 200
    corps = r.json()
    assert corps["status"] == "ok" and corps["produits"] == 6 and corps["usines"] == 3


def test_reseau(api):
    corps = api.get("/reseau").json()
    assert corps["groupes"] == ["A", "P", "S"]
    assert "SOS001L12P" in corps["produits"]


def test_prevision(api):
    corps = api.post("/prevision", json={"produit": "SOS001L12P", "horizon": 3}).json()
    assert len(corps["previsions"]) == 3 and corps["incertain"] is False


def test_prevision_produit_inconnu(api):
    r = api.post("/prevision", json={"produit": "INCONNU"})
    assert r.status_code == 422 and "produit inconnu" in r.json()["detail"]


def test_plan(api):
    corps = api.post("/plan", json={"horizon": 2}).json()
    assert corps["statut"] == "A_VALIDER"
    assert corps["indicateurs"]["capacites_respectees"] is True
    assert {ligne["semaine"] for ligne in corps["production"]} <= {"S+1", "S+2"}


def test_scenario(api):
    corps = api.post("/scenario", json={"type": "retard_fournisseur", "cible": "S"}).json()
    assert corps["recommandation"] == "fournisseur_secondaire"
    assert set(corps["plans"]) == {"attendre", "fournisseur_secondaire", "heures_sup", "secondaire_et_heures_sup"}


def test_scenario_usine_inconnue(api):
    r = api.post("/scenario", json={"type": "greve", "cible": "9999"})
    assert r.status_code == 422 and "usine inconnue" in r.json()["detail"]


def test_agent(api):
    corps = api.post("/agent", json={"question": "grève à l'usine 1002"}).json()
    assert corps["intention"] == "scenario" and corps["reformule_par_llm"] is False


@pytest.mark.parametrize(
    ("route", "corps"),
    [
        ("/prevision", {"produit": ""}),
        ("/prevision", {"produit": "SOS001L12P", "horizon": 0}),
        ("/prevision", {"produit": "SOS001L12P", "horizon": 13}),
        ("/plan", {"horizon": 99}),
        ("/scenario", {"type": "meteo"}),
        ("/scenario", {"type": "greve", "duree": 0}),
        ("/scenario", {"type": "pic_demande", "intensite": 0}),
        ("/scenario", {"type": "pic_demande", "intensite": 5}),
        ("/agent", {"question": ""}),
        ("/agent", {"question": "   "}),
        ("/agent", {"question": "x" * 501}),
        ("/agent", {"question": "plan", "champ_inconnu": 1}),
    ],
)
def test_entrees_refusees(api, route, corps):
    assert api.post(route, json=corps).status_code == 422


@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(question=st.text(min_size=1, max_size=500).filter(lambda q: q.strip()))
def test_agent_repond_toujours_dans_le_contrat(api, question):
    """Quelle que soit la question, l'agent répond ou s'abstient : jamais d'erreur 500."""
    r = api.post("/agent", json={"question": question})
    assert r.status_code in (200, 422)
    if r.status_code == 200:
        assert r.json()["intention"] in {"prevision", "plan", "scenario", "INDETERMINE"}


@pytest.mark.parametrize("route", ["/health", "/reseau"])
def test_sans_service_get(api_sans_service, route):
    r = api_sans_service.get(route)
    assert r.status_code == 503 and "download_data" in r.json()["detail"]


@pytest.mark.parametrize(
    ("route", "corps"),
    [
        ("/prevision", {"produit": "SOS001L12P"}),
        ("/plan", {}),
        ("/scenario", {"type": "greve"}),
        ("/agent", {"question": "plan"}),
    ],
)
def test_sans_service_post(api_sans_service, route, corps):
    assert api_sans_service.post(route, json=corps).status_code == 503
