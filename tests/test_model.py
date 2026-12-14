"""Tests du modèle de prévision et de son entraînement."""
import json

import numpy as np
import pytest

from supplychain_app import prevision
from supplychain_app.prevision import (
    HISTORIQUE_MINIMUM,
    MoyenneMobile,
    Naif,
    candidats,
    caracteristiques,
    table_apprentissage,
    wape,
)


def test_wape():
    assert wape([100, 100], [90, 110]) == pytest.approx(0.10)
    with pytest.raises(ValueError):
        wape([0, 0], [1, 1])


def test_caracteristiques_exigent_assez_d_historique():
    with pytest.raises(ValueError):
        caracteristiques(np.ones(HISTORIQUE_MINIMUM - 1))
    x = caracteristiques(np.arange(1, 11, dtype=float))
    assert x[:4] == [10.0, 9.0, 8.0, 7.0]  # retards 1 à 4
    assert x[-1] == pytest.approx(np.mean(np.arange(3, 11)))  # moyenne 8 semaines


def test_table_sans_fuite_du_futur(reseau_demo):
    """Chaque ligne n'utilise que les semaines strictement antérieures."""
    table = table_apprentissage(reseau_demo.ventes)
    produit = reseau_demo.produits[0]
    ligne = table[table["produit"] == produit].iloc[0]
    serie = reseau_demo.ventes[produit]
    assert ligne["semaine"] == serie.index[HISTORIQUE_MINIMUM]
    assert ligne["retard1"] == serie.iloc[HISTORIQUE_MINIMUM - 1]
    assert ligne["demande"] == serie.iloc[HISTORIQUE_MINIMUM]


def test_prevision_recursive_et_positive():
    assert Naif().prevoir(np.array([5.0, 7.0]), 3) == [7.0, 7.0, 7.0]
    assert MoyenneMobile(2).prevoir(np.array([0.0, 4.0]), 2) == [2.0, 3.0]
    with pytest.raises(ValueError):
        Naif().prevoir(np.array([1.0]), 0)


@pytest.mark.parametrize("candidat", candidats(), ids=lambda c: c.nom)
def test_chaque_candidat_prevoit(candidat, reseau_demo):
    candidat.ajuster(table_apprentissage(reseau_demo.ventes))
    valeurs = candidat.prevoir(reseau_demo.ventes.iloc[:, 0].to_numpy(), 4)
    assert len(valeurs) == 4 and all(v >= 0 for v in valeurs)


def test_entrainement_demo_accepte(modele_demo):
    m = modele_demo.metriques
    assert m["accepte"] is True
    assert m["decoupage"] == {"apprentissage": 22, "validation": 4, "test": 4}
    assert m["modele_retenu"] in m["wape_validation"]
    sur_disque = json.loads((modele_demo.chemin.parent / "metrics.json").read_text(encoding="utf-8"))
    assert sur_disque["wape_test"] == m["wape_test"]


def test_prevoir_un_produit(modele_demo):
    r = modele_demo.prevoir("SOS001L12P", 3)
    assert r["horizon"] == 3 and len(r["previsions"]) == 3
    assert r["incertain"] is False  # demande régulière dans le réseau de démonstration
    with pytest.raises(KeyError):
        modele_demo.prevoir("INCONNU", 3)


def test_demande_prevue_pour_l_optimiseur(modele_demo, reseau_demo):
    d = modele_demo.demande_prevue(4)
    assert list(d.index) == ["S+1", "S+2", "S+3", "S+4"]
    assert list(d.columns) == reseau_demo.produits


def test_modele_introuvable(monkeypatch, tmp_path):
    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(tmp_path / "absent.joblib"))
    prevision.charger_modele.cache_clear()
    with pytest.raises(FileNotFoundError, match="src/train.py"):
        prevision.charger_modele()
    prevision.charger_modele.cache_clear()


def test_modele_invalide(monkeypatch, tmp_path):
    import joblib

    chemin = tmp_path / "faux.joblib"
    joblib.dump({"pas": "un modèle"}, chemin)
    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(chemin))
    prevision.charger_modele.cache_clear()
    with pytest.raises(TypeError):
        prevision.charger_modele()
    prevision.charger_modele.cache_clear()


def test_metriques_reelles_versionnees(root):
    """models/metrics.json est versionné : il doit refléter un entraînement accepté."""
    chemin = root / "models" / "metrics.json"
    if not chemin.exists():
        pytest.skip("python src/train.py")
    m = json.loads(chemin.read_text(encoding="utf-8"))
    assert m["wape_test"] <= m["seuil_acceptation"] and m["accepte"] is True
