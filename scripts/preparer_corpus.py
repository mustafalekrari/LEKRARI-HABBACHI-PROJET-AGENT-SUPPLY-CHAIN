#!/usr/bin/env python
"""Copie la documentation du projet dans le corpus du RAG (TP7).

Usage : python scripts/preparer_corpus.py

Chaque fichier reçoit le numéro de son TP dans le nom (TP3_planification.md…) : rag.ingest
en fait la métadonnée « tp », qui permet de filtrer la recherche. À relancer après toute
modification de docs/, puis python -m rag.ingest.
"""
from __future__ import annotations

from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
CORPUS = RACINE / "data" / "corpus"
SOURCES = {
    "TP1_cadrage_supply_chain.md": "docs/cadrage/cas4-agent-supply-chain.md",
    "TP2_prevision.md": "docs/semaine2.md",
    "TP3_planification.md": "docs/semaine3.md",
    "TP4_qualite.md": "docs/semaine4.md",
    "TP5_interface.md": "docs/semaine5.md",
    "TP6_paquet.md": "docs/semaine6.md",
    "TP7_rag_projet.md": "docs/semaine7.md",
}


def preparer() -> list[Path]:
    CORPUS.mkdir(parents=True, exist_ok=True)
    ecrits = []
    for nom, source in SOURCES.items():
        cible = CORPUS / nom
        cible.write_text((RACINE / source).read_text(encoding="utf-8"), encoding="utf-8")
        ecrits.append(cible)
        print(f"{source} → data/corpus/{nom}")
    return ecrits


if __name__ == "__main__":
    preparer()
