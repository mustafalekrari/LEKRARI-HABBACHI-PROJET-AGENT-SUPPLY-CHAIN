"""Tests de la page Streamlit, branchée sur l'API de démonstration."""
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from ui import client

APP_PATH = Path(__file__).resolve().parents[1] / "ui" / "app.py"


@pytest.fixture()
def page(api, monkeypatch):
    monkeypatch.setattr(client, "creer_session", lambda: api)
    monkeypatch.setattr(api, "close", lambda: None)  # la page ferme sa session à chaque exécution
    return executer_page()


def executer_page() -> AppTest:
    """AppTest de Streamlit 1.39 perd parfois l'état client au premier run : on réessaie une fois."""
    for essai in range(2):
        try:
            return AppTest.from_file(str(APP_PATH), default_timeout=120).run()
        except KeyError:
            if essai:
                raise
    raise AssertionError("inaccessible")


def test_page_affiche_l_etat_et_les_onglets(page):
    assert not page.exception
    assert any("API prête" in c.value for c in page.caption)
    assert [t.label for t in page.tabs] == ["Agent", "Prévisions", "Plan de production", "Perturbations"]


def test_question_a_l_agent(page):
    page.text_input[0].set_value("Le fournisseur du groupe S a 2 semaines de retard").run()
    page.button[0].click().run()
    assert not page.exception
    assert any("fournisseur secondaire" in m.value for m in page.markdown)


def test_question_hors_perimetre(page):
    page.text_input[0].set_value("Quel temps fait-il ?").run()
    page.button[0].click().run()
    assert any("Je ne sais pas" in i.value for i in page.info)


def test_plan_affiche_les_indicateurs(page):
    page.button[2].click().run()
    assert not page.exception
    assert [m.label for m in page.metric] == [
        "Coût total", "Taux de service", "Utilisation usines", "Usine la plus chargée"
    ]


def test_scenario_affiche_la_recommandation(page):
    page.button[3].click().run()  # retard fournisseur, tous les groupes, 100 % perdu, 2 semaines
    assert not page.exception
    assert page.success or page.warning


def test_api_injoignable(monkeypatch):
    def panne(requete):
        raise httpx.ConnectError("refus", request=requete)

    monkeypatch.setattr(
        client, "creer_session",
        lambda: httpx.Client(base_url="http://test", transport=httpx.MockTransport(panne)),
    )
    page = executer_page()
    assert any("API injoignable" in e.value for e in page.error)
