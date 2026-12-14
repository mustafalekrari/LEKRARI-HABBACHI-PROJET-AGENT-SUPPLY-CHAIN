"""Tests du chargement des données au format SupplyGraph."""
import pandas as pd
import pytest

from supplychain_app.donnees import FICHIERS, charger_reseau, dossier_donnees
from tests.conftest import DONNEES_REELLES


def test_reseau_demo_complet(reseau_demo):
    assert len(reseau_demo.produits) == 6
    assert reseau_demo.usines == ["1001", "1002", "1003"]
    assert set(reseau_demo.groupe.values()) == {"S", "P", "A"}
    assert reseau_demo.usines_par_produit["SOS001L12P"] == ["1001", "1002"]


def test_semaines_completes_seulement(reseau_demo):
    """La première et la dernière semaine, incomplètes, sont retirées."""
    assert len(reseau_demo.ventes) == 30
    assert (reseau_demo.ventes.index.dayofweek == 6).all()  # semaines qui finissent le dimanche
    assert list(reseau_demo.ventes.columns) == list(reseau_demo.production.columns)


def test_colonne_dupliquee_additionnee(dossier_demo, tmp_path):
    """SupplyGraph contient « POP001L12P.1 » : c'est le même produit, ventes additionnées."""
    for nom in FICHIERS.values():
        (tmp_path / nom).write_bytes((dossier_demo / nom).read_bytes())
    ventes = pd.read_csv(tmp_path / FICHIERS["ventes"])
    ventes["POP001L12P.1"] = 10.0
    ventes.to_csv(tmp_path / FICHIERS["ventes"], index=False)
    avant = charger_reseau(dossier_demo).ventes["POP001L12P"]
    apres = charger_reseau(tmp_path).ventes["POP001L12P"]
    assert (apres - avant).round(6).eq(70.0).all()


def test_fichier_manquant_message_clair(tmp_path):
    with pytest.raises(FileNotFoundError, match="download_data.py"):
        charger_reseau(tmp_path)


def test_dossier_configurable(monkeypatch, tmp_path, root):
    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(tmp_path))
    assert dossier_donnees() == tmp_path
    monkeypatch.delenv("SUPPLYCHAIN_DONNEES")
    assert dossier_donnees() == root / "data" / "supplygraph"


@pytest.mark.skipif(not (DONNEES_REELLES / FICHIERS["ventes"]).exists(), reason="python src/download_data.py")
def test_donnees_reelles_supplygraph():
    reseau = charger_reseau(DONNEES_REELLES)
    assert len(reseau.produits) == 40 and len(reseau.usines) == 25
    assert len(reseau.ventes) == 31
    assert str(reseau.ventes.index[0].date()) == "2023-01-08"
