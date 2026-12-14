"""Évaluation de l'agent sur le jeu d'or (data/questions_or.csv) et bilan des scénarios.

Usage : python src/evaluate.py

Le jeu d'or n'a servi à régler aucun paramètre : il vérifie que l'agent comprend les
questions types des planificateurs et qu'il s'abstient (INDETERMINE) hors périmètre.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from supplychain_app.agent import Agent  # noqa: E402
from supplychain_app.donnees import charger_reseau  # noqa: E402
from supplychain_app.prevision import charger_modele  # noqa: E402

JEU_OR = RACINE / "data" / "questions_or.csv"


def bilan(agent: Agent, jeu: pd.DataFrame) -> pd.DataFrame:
    lignes = []
    for q in jeu.itertuples(index=False):
        intention = agent.comprendre(str(q.question))
        p = intention.perturbation
        attendu_type = "" if pd.isna(q.perturbation) else str(q.perturbation)
        attendu_cible = "" if pd.isna(q.cible) else str(q.cible)
        ok = intention.type == q.intention
        if attendu_type:
            ok = ok and p is not None and p.type == attendu_type and p.cible == attendu_cible
        lignes.append(
            {
                "question": q.question,
                "attendu": f"{q.intention} {attendu_type} {attendu_cible}".strip(),
                "obtenu": f"{intention.type} {p.type if p else ''} {p.cible if p else ''}".strip(),
                "correct": ok,
            }
        )
    return pd.DataFrame(lignes)


def main() -> int:
    agent = Agent(charger_reseau(), charger_modele())
    resultat = bilan(agent, pd.read_csv(JEU_OR))
    pd.set_option("display.width", 160)
    print(resultat.to_string(index=False))
    exactitude = resultat["correct"].mean()
    print(f"\nIntentions comprises : {resultat['correct'].sum()}/{len(resultat)} ({exactitude:.0%})")
    return 0 if exactitude >= 0.9 else 1


if __name__ == "__main__":
    raise SystemExit(main())
