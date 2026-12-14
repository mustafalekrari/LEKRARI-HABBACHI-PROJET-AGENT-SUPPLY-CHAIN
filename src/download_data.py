"""Télécharge les fichiers réels de SupplyGraph dans data/supplygraph/.

Usage : python src/download_data.py [--dossier data/supplygraph]

Source : dépôt public https://github.com/CIOL-SUST/SupplyGraph (licence LGPL-2.1),
le même jeu que sur Kaggle : azminetoushikwasi/supplygraph-supply-chain-planning-using-gnns.
Alternative avec la CLI Kaggle (kaggle.json requis) :
  kaggle datasets download -d azminetoushikwasi/supplygraph-supply-chain-planning-using-gnns --unzip
puis copier les quatre fichiers ci-dessous dans data/supplygraph/.
"""
from __future__ import annotations

import argparse
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DEPOT = "https://raw.githubusercontent.com/CIOL-SUST/SupplyGraph/main/Raw%20Dataset/Homogenoeus/"
CHEMINS = {
    "Nodes Type (Plant & Storage).csv": "Nodes/Nodes Type (Plant & Storage).csv",
    "Node Types (Product Group and Subgroup).csv": "Nodes/Node Types (Product Group and Subgroup).csv",
    "Sales Order.csv": "Temporal Data/Unit/Sales Order.csv",
    "Production .csv": "Temporal Data/Unit/Production .csv",
}


def telecharger(dossier: Path) -> list[Path]:
    dossier.mkdir(parents=True, exist_ok=True)
    ecrits = []
    for nom, chemin in CHEMINS.items():
        url = DEPOT + urllib.parse.quote(chemin)
        cible = dossier / nom
        with urllib.request.urlopen(url, timeout=60) as reponse:  # noqa: S310 (URL fixe)
            cible.write_bytes(reponse.read())
        print(f"{cible.relative_to(RACINE) if cible.is_relative_to(RACINE) else cible}"
              f" ({cible.stat().st_size // 1024} Ko)")
        ecrits.append(cible)
    return ecrits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dossier", type=Path, default=RACINE / "data" / "supplygraph")
    args = parser.parse_args(argv)
    try:
        telecharger(args.dossier)
    except OSError as erreur:
        print(f"Téléchargement impossible : {erreur}", file=sys.stderr)
        return 1
    print("Données SupplyGraph prêtes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
