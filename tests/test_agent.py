"""Tests de l'agent : compréhension, réponses chiffrées, abstention, garde-fou du LLM."""
import io
import json

import pandas as pd
import pytest

from supplychain_app import agent as module_agent
from supplychain_app.agent import Intention, Reponse, reformuler
from tests.conftest import DONNEES_REELLES


@pytest.mark.parametrize(
    ("question", "type_", "perturbation", "cible", "duree", "intensite"),
    [
        ("Prévision de demande pour SOS001L12P", "prevision", None, None, None, None),
        ("Plan de production sur un horizon de 6 semaines", "plan", None, None, None, None),
        ("Grève à l'usine 1002 pendant 3 semaines", "scenario", "greve", "1002", 3, 1.0),
        ("Arrêt de l'usine 1003 pendant une semaine", "scenario", "greve", "1003", 1, 1.0),
        ("Le fournisseur du groupe P livre 50 % seulement", "scenario", "retard_fournisseur", "P", 2, 0.5),
        ("Retard de livraison matière pour ATN01K24P", "scenario", "retard_fournisseur", "A", 2, 1.0),
        ("Pic de demande de 40 % sur le groupe S", "scenario", "pic_demande", "S", 2, 1.4),
        ("La demande augmente", "scenario", "pic_demande", "tous", 2, 1.3),
    ],
)
def test_comprendre(agent_demo, question, type_, perturbation, cible, duree, intensite):
    intention = agent_demo.comprendre(question)
    assert intention.type == type_
    if perturbation is None:
        assert intention.perturbation is None
    else:
        p = intention.perturbation
        assert (p.type, p.cible, p.duree) == (perturbation, cible, duree)
        assert p.intensite == pytest.approx(intensite)


def test_horizon_borne(agent_demo):
    assert agent_demo.comprendre("plan de production horizon 40").horizon == 12
    assert agent_demo.comprendre("plan de production sur un horizon de 6 semaines").horizon == 6


def test_greve_sans_usine_vise_la_plus_chargee(agent_demo):
    p = agent_demo.comprendre("Et s'il y a une grève ?").perturbation
    assert p.cible == agent_demo.usine_critique()


@pytest.mark.parametrize("question", ["Quel temps fait-il ?", "Écris un poème", "bonjour"])
def test_abstention_hors_perimetre(agent_demo, question):
    r = agent_demo.repondre(question)
    assert r.intention.type == "INDETERMINE"
    assert "Je ne sais pas" in r.texte and r.donnees == {}


def test_reponse_prevision(agent_demo):
    r = agent_demo.repondre("Combien allons-nous vendre de POP001L12P ?")
    assert r.intention.produit == "POP001L12P"
    assert len(r.donnees["prevision"]["previsions"]) == 4
    assert "POP001L12P" in r.texte


def test_reponse_plan_rappelle_la_validation_humaine(agent_demo):
    r = agent_demo.repondre("Donne-moi le plan de production")
    assert "S&OP" in r.texte
    assert r.donnees["indicateurs"]["capacites_respectees"] is True


def test_reponse_scenario_chiffree(agent_demo):
    r = agent_demo.repondre("Le fournisseur du groupe S a 2 semaines de retard")
    assert r.donnees["recommandation"] == "fournisseur_secondaire"
    assert "Recommandation : basculer sur le fournisseur secondaire" in r.texte
    assert len(r.donnees["plans"]) == 4


def test_reponse_greve_absorbee(agent_demo):
    r = agent_demo.repondre("grève à l'usine 1001 pendant 1 semaine")
    assert r.intention.perturbation.cible == "1001"
    assert "Scénario : grève à l'usine 1001" in r.texte


# -------------------------------------------------------------- reformulation LLM
@pytest.fixture()
def llm(monkeypatch):
    """Simule un LLM compatible OpenAI ; renvoie le texte fourni par le test."""
    monkeypatch.setenv("SUPPLYCHAIN_LLM_URL", "https://llm.exemple")
    monkeypatch.setenv("SUPPLYCHAIN_LLM_CLE", "cle")
    etat = {"texte": ""}

    def urlopen(requete, timeout):
        corps = json.loads(requete.data)
        assert corps["temperature"] == 0
        reponse = {"choices": [{"message": {"content": etat["texte"]}}]}
        return io.BytesIO(json.dumps(reponse).encode())

    monkeypatch.setattr(module_agent.urllib.request, "urlopen", urlopen)
    return etat


BASE = Reponse(Intention("plan"), "Coût 678 037, service 98.5%.")


def test_llm_garde_si_memes_chiffres(llm):
    llm["texte"] = "Le plan coûte 678 037 pour un service de 98.5%."
    r = reformuler(BASE)
    assert r.reformule_par_llm is True and r.texte == llm["texte"]


def test_llm_rejete_si_chiffre_invente(llm):
    llm["texte"] = "Le plan coûte 600 000 pour un service de 99%."
    r = reformuler(BASE)
    assert r.reformule_par_llm is False and r.texte == BASE.texte


def test_llm_injoignable(monkeypatch):
    monkeypatch.setenv("SUPPLYCHAIN_LLM_URL", "https://llm.exemple")
    monkeypatch.setenv("SUPPLYCHAIN_LLM_CLE", "cle")

    def panne(*_, **__):
        raise OSError("réseau")

    monkeypatch.setattr(module_agent.urllib.request, "urlopen", panne)
    assert reformuler(BASE) is BASE


def test_sans_configuration_pas_d_appel(monkeypatch):
    monkeypatch.delenv("SUPPLYCHAIN_LLM_URL", raising=False)
    assert reformuler(BASE) is BASE


# -------------------------------------------------------------------- jeu d'or
MODELE_REEL = DONNEES_REELLES.parents[1] / "models" / "prevision.joblib"


@pytest.mark.skipif(
    not (DONNEES_REELLES / "Sales Order.csv").exists() or not MODELE_REEL.exists(),
    reason="python src/download_data.py puis python src/train.py",
)
def test_jeu_or_sur_donnees_reelles(root):
    """Les questions du jeu d'or citent des produits et usines réels de SupplyGraph."""
    import joblib

    from src.evaluate import bilan
    from supplychain_app.agent import Agent
    from supplychain_app.donnees import charger_reseau

    agent = Agent(charger_reseau(DONNEES_REELLES), joblib.load(MODELE_REEL))
    resultat = bilan(agent, pd.read_csv(root / "data" / "questions_or.csv"))
    erreurs = resultat[~resultat["correct"]]
    assert resultat["correct"].mean() >= 0.9, erreurs.to_string()
