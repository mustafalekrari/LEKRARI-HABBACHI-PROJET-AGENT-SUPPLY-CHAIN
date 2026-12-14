"""Petit réseau de démonstration au format SupplyGraph, pour travailler hors ligne.

Usage : python src/make_demo.py [--dossier data/demo]

Il ne remplace pas les données réelles : il sert aux tests et à la CI, qui doivent
tourner sans réseau et en quelques secondes. 6 produits, 3 usines, 2 groupes, 30 semaines.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
GRAINE = 42
PRODUITS = {
    # produit : (groupe, sous-groupe, usines autorisées, demande moyenne par jour)
    "SOS001L12P": ("S", "SOS", ["1001", "1002"], 900.0),
    "SOS002L09P": ("S", "SOS", ["1001"], 600.0),
    "SOP001L12P": ("S", "SOP", ["1002", "1003"], 300.0),
    "POP001L12P": ("P", "POP", ["1002", "1003"], 500.0),
    "POV001L24P": ("P", "POV", ["1003"], 250.0),
    "ATN01K24P": ("A", "ATN", ["1001", "1003"], 400.0),
}


def fabriquer(dossier: Path, jours: int = 30 * 7 + 3) -> Path:
    rng = np.random.default_rng(GRAINE)
    dossier.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range("2023-01-01", periods=jours, freq="D")
    ventes, production = {}, {}
    for i, (produit, (_, _, _, moyenne)) in enumerate(PRODUITS.items()):
        saison = 1 + 0.15 * np.sin(np.arange(jours) * 2 * np.pi / 28 + i)
        tendance = 1 + 0.002 * np.arange(jours)
        bruit = rng.normal(1.0, 0.08, jours).clip(0.6, 1.4)
        ventes[produit] = (moyenne * saison * tendance * bruit).round(0)
        production[produit] = (ventes[produit] * rng.normal(1.0, 0.05, jours)).round(0)
    for nom, table in (("Sales Order.csv", ventes), ("Production .csv", production)):
        frame = pd.DataFrame(table, index=dates)
        frame.index.name = "Date"
        frame.to_csv(dossier / nom)
    pd.DataFrame(
        [(p, u, 2000 + j) for p, (_, _, usines, _) in PRODUITS.items() for j, u in enumerate(usines)],
        columns=["Node", "Plant", "Storage Location"],
    ).to_csv(dossier / "Nodes Type (Plant & Storage).csv", index=False)
    pd.DataFrame(
        [(p, g, sg) for p, (g, sg, _, _) in PRODUITS.items()],
        columns=["Node", "Group", "Sub-Group"],
    ).to_csv(dossier / "Node Types (Product Group and Subgroup).csv", index=False)
    return dossier


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dossier", type=Path, default=RACINE / "data" / "demo")
    args = parser.parse_args(argv)
    print(f"Réseau de démonstration écrit dans {fabriquer(args.dossier)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
