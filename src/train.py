"""Entraînement reproductible du modèle de prévision de la demande.

Usage :
  python src/train.py           # données réelles SupplyGraph (data/supplygraph)
  python src/train.py --demo    # réseau de démonstration, hors ligne (tests, CI)

Découpage temporel, jamais aléatoire (on ne prévoit pas le passé avec le futur) :
  apprentissage : toutes les semaines sauf les 8 dernières
  validation    : semaines -8 à -5, pour choisir le prévisionniste
  test          : 4 dernières semaines, mesurées une seule fois avec le modèle retenu
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from supplychain_app.donnees import Reseau, charger_reseau  # noqa: E402
from supplychain_app.prevision import (  # noqa: E402
    ModeleDemande,
    Previsionniste,
    candidats,
    chemin_modele,
    table_apprentissage,
    wape,
)

GRAINE = 42
HORIZON = 4  # semaines évaluées en test (horizon de la fiche de cadrage)
SEUIL_ACCEPTATION = 0.25  # WAPE maximale à horizon 4 semaines sur les données réelles


def evaluer(previsionniste: Previsionniste, ventes: pd.DataFrame, debut: int, fin: int) -> float:
    """WAPE en prévision à une semaine, glissante de la semaine debut à fin (exclue)."""
    reel, prevu = [], []
    for i in range(debut, fin):
        for p in ventes.columns:
            serie = ventes[p].to_numpy(dtype=float)
            prevu.append(max(0.0, previsionniste.prevoir_suivante(serie[:i])))
            reel.append(serie[i])
    return wape(np.array(reel), np.array(prevu))


def entrainer(reseau: Reseau) -> dict[str, object]:
    ventes = reseau.ventes
    n = len(ventes)
    if n < 20:
        raise ValueError(f"{n} semaines d'historique : 20 au moins sont nécessaires")
    debut_validation, debut_test = n - 2 * HORIZON, n - HORIZON

    # Sélection : chaque candidat est ajusté sur l'apprentissage, mesuré sur la validation
    apprentissage = table_apprentissage(ventes.iloc[:debut_validation])
    scores_validation = {}
    for candidat in candidats(GRAINE):
        candidat.ajuster(apprentissage)
        scores_validation[candidat.nom] = (
            evaluer(candidat, ventes, debut_validation, debut_test), candidat
        )
    nom_retenu = min(scores_validation, key=lambda k: scores_validation[k][0])
    retenu = scores_validation[nom_retenu][1]

    # Le retenu est réajusté sur apprentissage + validation, puis mesuré une fois sur le test
    retenu.ajuster(table_apprentissage(ventes.iloc[:debut_test]))
    score_test = evaluer(retenu, ventes, debut_test, n)
    reference_naive = evaluer(candidats()[0], ventes, debut_test, n)

    # Le modèle livré est réajusté sur tout l'historique
    retenu.ajuster(table_apprentissage(ventes))
    modele = ModeleDemande(previsionniste=retenu, ventes=ventes, wape_test=score_test)
    chemin = chemin_modele()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(modele, chemin)

    metriques: dict[str, object] = {
        "source": reseau.source,
        "produits": len(reseau.produits),
        "usines": len(reseau.usines),
        "semaines": n,
        "periode": [str(ventes.index[0].date()), str(ventes.index[-1].date())],
        "decoupage": {"apprentissage": debut_validation, "validation": HORIZON, "test": HORIZON},
        "graine": GRAINE,
        "wape_validation": {k: round(v[0], 3) for k, v in scores_validation.items()},
        "modele_retenu": nom_retenu,
        "wape_test": round(score_test, 3),
        "wape_test_reference_naive": round(reference_naive, 3),
        "seuil_acceptation": SEUIL_ACCEPTATION,
        "accepte": score_test <= SEUIL_ACCEPTATION,
    }
    metriques_json = chemin.parent / "metrics.json"  # à côté du modèle
    metriques_json.write_text(json.dumps(metriques, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Source : {reseau.source}, {len(reseau.produits)} produits, {len(reseau.usines)} usines, {n} semaines")
    for nom, (score, _) in sorted(scores_validation.items(), key=lambda kv: kv[1][0]):
        print(f"  validation  WAPE {score:.3f}  {nom}")
    print(f"Retenu : {nom_retenu}")
    print(f"WAPE test (4 dernières semaines) : {score_test:.3f} (seuil {SEUIL_ACCEPTATION:.2f}, "
          f"naïf {reference_naive:.3f})")
    if not metriques["accepte"]:
        raise RuntimeError(
            f"WAPE {score_test:.3f} supérieure au seuil {SEUIL_ACCEPTATION:.2f} ; "
            "métriques sauvegardées pour analyse."
        )
    return metriques


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--demo", action="store_true", help="réseau de démonstration hors ligne")
    args = parser.parse_args(argv)
    if args.demo:
        from src.make_demo import fabriquer

        reseau = charger_reseau(fabriquer(RACINE / "data" / "demo"))
    else:
        reseau = charger_reseau()
    entrainer(reseau)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
