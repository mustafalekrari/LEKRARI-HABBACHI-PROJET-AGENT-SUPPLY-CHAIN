"""Tests du paquet (TP6) : installable, une commande, une version, modèle et données placés ailleurs."""
import json
import re
import tomllib
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]


def lire_pyproject() -> dict:
    return tomllib.loads((RACINE / "pyproject.toml").read_text(encoding="utf-8"))


def test_metadonnees_du_paquet():
    projet = lire_pyproject()["project"]
    assert projet["name"] == "supplychain-agent"
    assert projet["scripts"]["supplychain"] == "supplychain_app.cli:main"
    dependances = " ".join(projet["dependencies"])
    assert "scikit-learn>=1.5,<1.6" in dependances and "pulp" in dependances


def test_une_seule_source_pour_la_version():
    import supplychain_app

    assert re.fullmatch(r"\d+\.\d+\.\d+", supplychain_app.__version__)
    dynamique = lire_pyproject()["tool"]["setuptools"]["dynamic"]["version"]["attr"]
    assert dynamique == "supplychain_app.__version__"


def test_la_roue_ne_contient_ni_donnees_ni_tests():
    assert lire_pyproject()["tool"]["setuptools"]["packages"] == ["supplychain_app", "api", "ui", "rag", "llm"]


def test_l_api_ne_bricole_pas_le_chemin_de_python():
    for fichier in sorted((RACINE / "api").glob("*.py")):
        assert "sys.path" not in fichier.read_text(encoding="utf-8"), f"{fichier.name} modifie sys.path"


def test_le_modele_se_place_ou_l_on_veut(monkeypatch, tmp_path):
    from supplychain_app import prevision

    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(tmp_path / "ailleurs.joblib"))
    assert prevision.chemin_modele() == tmp_path / "ailleurs.joblib"
    monkeypatch.delenv("SUPPLYCHAIN_MODELE")
    assert prevision.chemin_modele() == RACINE / "models" / "prevision.joblib"


def test_commande_version(capsys):
    from supplychain_app import __version__, cli

    with pytest.raises(SystemExit) as fin:
        cli.main(["--version"])
    assert fin.value.code == 0
    assert capsys.readouterr().out.strip() == f"supplychain-agent {__version__}"


@pytest.fixture()
def cli_demo(monkeypatch, dossier_demo, modele_demo):
    from supplychain_app import cli, prevision

    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(dossier_demo))
    monkeypatch.setenv("SUPPLYCHAIN_MODELE", str(modele_demo.chemin))
    prevision.charger_modele.cache_clear()
    yield cli
    prevision.charger_modele.cache_clear()


def test_commande_demander(cli_demo, capsys):
    assert cli_demo.main(["demander", "Le", "fournisseur", "du", "groupe", "S", "est", "en", "retard"]) == 0
    assert "Recommandation" in capsys.readouterr().out


def test_commandes_json(cli_demo, capsys):
    assert cli_demo.main(["prevoir", "SOS001L12P", "--horizon", "2"]) == 0
    assert len(json.loads(capsys.readouterr().out)["previsions"]) == 2
    assert cli_demo.main(["plan", "--horizon", "2"]) == 0
    assert json.loads(capsys.readouterr().out)["capacites_respectees"] is True
    assert cli_demo.main(["scenario", "greve", "--cible", "1001", "--duree", "1"]) == 0
    assert "attendre" in json.loads(capsys.readouterr().out)["plans"]


def test_commande_refus_lisible(cli_demo, capsys):
    assert cli_demo.main(["prevoir", "INCONNU"]) == 2
    assert "produit inconnu" in capsys.readouterr().err


def test_commande_sans_modele(monkeypatch, tmp_path, capsys):
    from supplychain_app import cli

    monkeypatch.setenv("SUPPLYCHAIN_DONNEES", str(tmp_path))
    assert cli.main(["plan"]) == 1
    assert "download_data.py" in capsys.readouterr().err
