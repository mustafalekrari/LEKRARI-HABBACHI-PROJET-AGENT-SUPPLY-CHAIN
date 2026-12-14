"""Tests du client HTTP de l'interface, contre la vraie API et contre des pannes simulées."""
import httpx
import pytest

from ui import client


def test_sante_et_reseau(api):
    etat = client.sante(api)
    assert etat.ok and "3 usines" in etat.message
    assert client.reseau(api).donnees["usines"] == ["1001", "1002", "1003"]


def test_prevoir_planifier_simuler_demander(api):
    assert client.prevoir(api, "SOS001L12P", 2).donnees["horizon"] == 2
    assert client.planifier(api, 2).donnees["statut"] == "A_VALIDER"
    r = client.simuler(api, "retard_fournisseur", "S", 2, 1.0)
    assert r.ok and r.donnees["recommandation"] == "fournisseur_secondaire"
    assert client.demander(api, "plan de production").donnees["intention"] == "plan"


def test_tableau_plans_marque_la_recommandation(api):
    lignes = client.tableau_plans(client.simuler(api, "retard_fournisseur", "S", 2, 1.0))
    assert lignes[0]["plan"].startswith("Référence") and len(lignes) == 5
    assert [ligne["plan"] for ligne in lignes if ligne["recommande"]] == ["Fournisseur secondaire"]


def test_refus_affiche_le_detail(api):
    r = client.prevoir(api, "INCONNU")
    assert not r.ok and r.message.startswith(client.REFUS) and "produit inconnu" in r.message
    r = client.demander(api, "   ")
    assert not r.ok and "paramètres hors contrat" in r.message


def test_sans_service(api_sans_service):
    assert client.sante(api_sans_service).message == client.SANS_SERVICE


def _session(gestionnaire) -> httpx.Client:
    return httpx.Client(base_url="http://test", transport=httpx.MockTransport(gestionnaire))


def test_api_injoignable():
    def panne(requete):
        raise httpx.ConnectError("refus", request=requete)

    assert client.sante(_session(panne)).message == client.INJOIGNABLE


@pytest.mark.parametrize(
    ("reponse", "message"),
    [
        (httpx.Response(500, json={"detail": "x"}), "Erreur interne de l'API (HTTP 500)."),
        (httpx.Response(200, json={"status": "ok"}), client.REPONSE_INVALIDE),
        (httpx.Response(200, json=["pas", "un", "objet"]), client.REPONSE_INVALIDE),
        (httpx.Response(200, content=b"pas du json"), client.REPONSE_INVALIDE),
        (httpx.Response(422, content=b"pas du json"), f"{client.REFUS} : paramètres hors contrat."),
    ],
)
def test_reponses_hors_contrat(reponse, message):
    assert client.sante(_session(lambda _: reponse)).message == message


def test_creer_session_vise_l_url_configuree():
    with client.creer_session() as session:
        assert str(session.base_url).rstrip("/") == client.API_URL.rstrip("/")
