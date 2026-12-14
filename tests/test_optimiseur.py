"""Tests du moteur de planification, des indicateurs et des scénarios de perturbation."""
import pytest

from supplychain_app.indicateurs import calculer
from supplychain_app.optimiseur import optimiser, situation_initiale
from supplychain_app.scenarios import PLANS_DE_REPLI, Perturbation, appliquer, comparer


@pytest.fixture(scope="module")
def situation(reseau_demo, modele_demo):
    return situation_initiale(reseau_demo, modele_demo.demande_prevue(4))


@pytest.fixture(scope="module")
def plan(situation):
    return optimiser(situation)


def test_plan_de_reference_optimal_et_servi(plan):
    ind = calculer(plan)
    assert plan.statut == "Optimal"
    assert ind["taux_service"] == pytest.approx(1.0)
    assert ind["capacites_respectees"] is True
    assert ind["achats_secondaire"] == 0 and ind["heures_sup"] == 0  # options fermées par défaut


def test_production_dans_les_usines_autorisees(plan, reseau_demo):
    for ligne in plan.production.itertuples():
        assert ligne.usine in reseau_demo.usines_par_produit[ligne.produit]


def test_bilan_matiere(plan, situation):
    """Stock initial + production − demande = stock final − retard final, produit par produit."""
    produit_total = plan.production.groupby("produit")["quantite"].sum()
    for p in situation.reseau.produits:
        attendu = situation.stock_initial[p] + produit_total.get(p, 0.0) - situation.demande[p].sum()
        obtenu = plan.stock[p].iloc[-1] - plan.retard[p].iloc[-1]
        assert obtenu == pytest.approx(attendu, abs=1.0)


def test_appliquer_ne_modifie_pas_l_original(situation):
    usine = situation.reseau.usines[0]
    avant = list(situation.capacite_usine[usine])
    perturbee = appliquer(situation, Perturbation("greve", usine, duree=2))
    assert perturbee.capacite_usine[usine][:2] == [0.0, 0.0]
    assert perturbee.capacite_usine[usine][2:] == avant[2:]
    assert situation.capacite_usine[usine] == avant


def test_pic_de_demande_sur_un_groupe(situation):
    perturbee = appliquer(situation, Perturbation("pic_demande", "S", duree=1, intensite=1.5))
    for p in situation.demande.columns:
        facteur = 1.5 if situation.reseau.groupe[p] == "S" else 1.0
        assert perturbee.demande[p].iloc[0] == pytest.approx(situation.demande[p].iloc[0] * facteur)
        assert perturbee.demande[p].iloc[1] == pytest.approx(situation.demande[p].iloc[1])


@pytest.mark.parametrize(
    "perturbation",
    [
        Perturbation("greve", "9999"),
        Perturbation("retard_fournisseur", "Z"),
        Perturbation("pic_demande", "Z", intensite=1.2),
        Perturbation("pic_demande", "tous", intensite=0.0),
    ],
)
def test_perturbation_inapplicable(situation, perturbation):
    with pytest.raises(ValueError):
        appliquer(situation, perturbation)


def test_retard_fournisseur_recommande_le_secondaire(situation):
    c = comparer(situation, Perturbation("retard_fournisseur", "S", duree=2, intensite=1.0))
    assert set(c.plans) == set(PLANS_DE_REPLI)
    assert c.plans["attendre"]["taux_service"] < c.reference["taux_service"]
    assert c.recommandation == "fournisseur_secondaire"
    assert c.plans["fournisseur_secondaire"]["achats_secondaire"] > 0


def test_aucun_plan_suffisant_rend_la_main(situation):
    """Toutes les usines en grève : aucun repli n'atteint 95 %, la décision revient à l'humain."""
    s = situation
    for usine in s.reseau.usines:
        s = appliquer(s, Perturbation("greve", usine, duree=4))
    c = comparer(s, Perturbation("pic_demande", "tous", duree=1, intensite=1.1))
    assert c.recommandation == "A_ARBITRER"
    assert "S&OP" in c.justification


@pytest.mark.parametrize(
    ("perturbation", "attendu"),
    [
        (Perturbation("greve", "1001", 2), "grève à l'usine 1001"),
        (Perturbation("retard_fournisseur", "tous", 1, 0.5), "fournisseurs principaux : 50%"),
        (Perturbation("pic_demande", "S", 1, 1.3), "demande × 1.30 sur le groupe S"),
        (Perturbation("aucune"), "situation de référence"),
    ],
)
def test_descriptions_lisibles(perturbation, attendu):
    assert attendu in perturbation.decrire()
