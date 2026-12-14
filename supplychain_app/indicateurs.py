"""Indicateurs de service d'un plan : ce que le planificateur regarde en premier."""
from __future__ import annotations

from typing import TypedDict

from supplychain_app.optimiseur import Plan

SEUIL_SERVICE = 0.95  # taux de service à l'heure visé (fiche de cadrage)


class Indicateurs(TypedDict):
    cout_total: float
    taux_service: float
    unites_en_retard_fin: float
    stock_final: float
    utilisation_usines: float
    usine_la_plus_chargee: str
    achats_secondaire: float
    heures_sup: float
    capacites_respectees: bool


def calculer(plan: Plan) -> Indicateurs:
    s = plan.situation
    demande_totale = float(s.demande.to_numpy().sum())
    # Unités qui passent en retard chaque semaine = hausse du backlog
    hausse = plan.retard.diff().fillna(plan.retard).clip(lower=0.0)
    servi_a_l_heure = max(0.0, demande_totale - float(hausse.to_numpy().sum()))
    taux = servi_a_l_heure / demande_totale if demande_totale > 0 else 1.0

    charge = plan.production.groupby(["usine", "semaine"])["quantite"].sum()
    capacite_totale = sum(sum(c) for c in s.capacite_usine.values())
    utilisation = float(charge.sum()) / capacite_totale if capacite_totale else 0.0
    taux_par_usine = {
        u: float(charge.loc[u].sum()) / sum(s.capacite_usine[u])
        for u in s.capacite_usine
        if u in charge.index.get_level_values(0) and sum(s.capacite_usine[u]) > 0
    }
    plus_chargee = max(taux_par_usine, key=lambda u: taux_par_usine[u], default="")

    hs = plan.heures_sup.set_index(["usine", "semaine"])["quantite"]
    respectees = all(
        charge.get((u, sem), 0.0)
        <= s.capacite_usine[u][i] + float(hs.get((u, sem), 0.0)) + 1.0  # arrondis à 0,1 unité
        for u in s.capacite_usine
        for i, sem in enumerate(s.semaines)
    )
    secondaire = plan.achats[plan.achats["fournisseur"] == "secondaire"]["quantite"].sum()
    return {
        "cout_total": plan.cout_total,
        "taux_service": round(taux, 4),
        "unites_en_retard_fin": round(float(plan.retard.iloc[-1].sum()), 1),
        "stock_final": round(float(plan.stock.iloc[-1].sum()), 1),
        "utilisation_usines": round(float(utilisation), 4),
        "usine_la_plus_chargee": plus_chargee,
        "achats_secondaire": round(float(secondaire), 1),
        "heures_sup": round(float(plan.heures_sup["quantite"].sum()), 1),
        "capacites_respectees": respectees,
    }
