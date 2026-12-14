"""Moteur de planification (APS) : programme linéaire multi-usines, résolu par CBC (PuLP).

Décisions, pour chaque semaine t de l'horizon :
  production[p, u, t]  unités du produit p fabriquées à l'usine u
  stock[p, t]          stock de fin de semaine
  retard[p, t]         demande cumulée non servie (backlog)
  achat[g, f, t]       matière du groupe g achetée au fournisseur f (principal / secondaire)
  heures_sup[u, t]     capacité supplémentaire utilisée (si l'option est ouverte)

Objectif : minimiser production + stockage + pénalité de retard + surcoûts de repli.

Ce que SupplyGraph fournit : produits, groupes, usines autorisées, ventes et production
réelles. Ce qu'il ne publie pas (coûts, fournisseurs, capacités nominales) est déduit
de l'historique par les hypothèses ci-dessous, toutes regroupées dans Parametres.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import pandas as pd
import pulp

from supplychain_app.donnees import Reseau

FOURNISSEURS = ("principal", "secondaire")


@dataclass
class Parametres:
    """Hypothèses de coûts et de capacités (unités monétaires par unité produite)."""

    marge_capacite: float = 1.10  # capacité = 110 % de la charge hebdomadaire habituelle
    quantile_charge: float = 0.75  # « habituelle » = 3e quartile des semaines observées
    cout_stockage: float = 0.02  # par unité et par semaine
    penalite_retard: float = 5.0  # par unité en retard et par semaine
    cout_secondaire: float = 0.15  # surcoût matière chez le fournisseur secondaire
    part_secondaire: float = 0.40  # capacité du secondaire / capacité du principal
    cout_heures_sup: float = 0.30  # surcoût par unité produite en heures supplémentaires
    part_heures_sup: float = 0.20  # capacité ajoutée par les heures supplémentaires
    couverture_initiale: float = 1.0  # stock initial = n semaines de demande moyenne


@dataclass
class Situation:
    """Données d'une résolution : réseau, demande prévue, capacités, options de repli."""

    reseau: Reseau
    demande: pd.DataFrame  # index = semaines de l'horizon, colonnes = produits
    capacite_usine: dict[str, list[float]]
    capacite_fournisseur: dict[str, dict[str, list[float]]]
    stock_initial: dict[str, float]
    cout_usine: dict[str, float]
    parametres: Parametres = field(default_factory=Parametres)
    secondaire_autorise: bool = False
    heures_sup_autorisees: bool = False

    @property
    def semaines(self) -> list[str]:
        return [str(s) for s in self.demande.index]


def _cout_usine(usine: str) -> float:
    """Coût unitaire de production entre 1,00 et 1,30, stable d'une exécution à l'autre."""
    empreinte = int(hashlib.sha256(usine.encode()).hexdigest(), 16)
    return round(1.0 + (empreinte % 31) / 100, 2)


def situation_initiale(
    reseau: Reseau, demande: pd.DataFrame, parametres: Parametres | None = None
) -> Situation:
    """Déduit capacités, approvisionnements et stocks de l'historique réel."""
    parametres = parametres or Parametres()
    horizon = len(demande)
    production = reseau.production

    # Charge d'une usine : production de chaque produit répartie entre ses usines autorisées
    charge = pd.DataFrame(0.0, index=production.index, columns=reseau.usines)
    for p in reseau.produits:
        usines = reseau.usines_par_produit[p]
        for u in usines:
            charge[u] += production[p] / len(usines)
    plancher = float(demande.to_numpy().sum()) / max(horizon, 1) / max(len(reseau.usines), 1)
    capacite_usine = {
        u: [
            round(
                float(max(charge[u].quantile(parametres.quantile_charge), plancher * 0.1))
                * parametres.marge_capacite,
                1,
            )
        ]
        * horizon
        for u in reseau.usines
    }

    # Fournisseur principal par groupe de produits : 110 % du besoin hebdomadaire maximal
    groupes = sorted(set(reseau.groupe.values()))
    capacite_fournisseur: dict[str, dict[str, list[float]]] = {}
    for g in groupes:
        membres = [p for p in reseau.produits if reseau.groupe[p] == g]
        besoin = max(
            float(production[membres].sum(axis=1).max()),
            float(demande[membres].sum(axis=1).max()),
        )
        principal = round(float(besoin) * 1.10, 1)
        capacite_fournisseur[g] = {
            "principal": [principal] * horizon,
            "secondaire": [round(principal * parametres.part_secondaire, 1)] * horizon,
        }

    moyenne = reseau.ventes.tail(8).mean()
    stock_initial = {
        p: round(float(moyenne[p]) * parametres.couverture_initiale, 1)
        for p in reseau.produits
    }
    return Situation(
        reseau=reseau,
        demande=demande[reseau.produits],
        capacite_usine=capacite_usine,
        capacite_fournisseur=capacite_fournisseur,
        stock_initial=stock_initial,
        cout_usine={u: _cout_usine(u) for u in reseau.usines},
        parametres=parametres,
    )


@dataclass
class Plan:
    statut: str
    cout_total: float
    production: pd.DataFrame  # colonnes : produit, usine, semaine, quantite
    stock: pd.DataFrame  # index = semaines, colonnes = produits
    retard: pd.DataFrame  # idem
    achats: pd.DataFrame  # colonnes : groupe, fournisseur, semaine, quantite
    heures_sup: pd.DataFrame  # colonnes : usine, semaine, quantite
    situation: Situation


def _valeur(variable: pulp.LpVariable) -> float:
    """Valeur d'une variable résolue, arrondie à 0,1 unité, jamais négative."""
    return max(0.0, round(float(variable.value() or 0.0), 1))


def optimiser(situation: Situation, limite_secondes: int = 60) -> Plan:
    s = situation
    r = s.reseau
    prm = s.parametres
    semaines = range(len(s.demande))
    groupes = list(s.capacite_fournisseur)
    paires = [(p, u) for p in r.produits for u in r.usines_par_produit[p]]

    pb = pulp.LpProblem("plan_supply_chain", pulp.LpMinimize)
    x = pulp.LpVariable.dicts("prod", [(p, u, t) for p, u in paires for t in semaines], lowBound=0)
    stock = pulp.LpVariable.dicts("stock", [(p, t) for p in r.produits for t in semaines], lowBound=0)
    retard = pulp.LpVariable.dicts("retard", [(p, t) for p in r.produits for t in semaines], lowBound=0)
    achat = pulp.LpVariable.dicts(
        "achat", [(g, f, t) for g in groupes for f in FOURNISSEURS for t in semaines], lowBound=0
    )
    hs = pulp.LpVariable.dicts("hs", [(u, t) for u in r.usines for t in semaines], lowBound=0)

    pb += (
        pulp.lpSum(s.cout_usine[u] * x[p, u, t] for p, u in paires for t in semaines)
        + pulp.lpSum(prm.cout_stockage * stock[p, t] for p in r.produits for t in semaines)
        + pulp.lpSum(prm.penalite_retard * retard[p, t] for p in r.produits for t in semaines)
        + pulp.lpSum(prm.cout_secondaire * achat[g, "secondaire", t] for g in groupes for t in semaines)
        + pulp.lpSum(prm.cout_heures_sup * hs[u, t] for u in r.usines for t in semaines)
    )

    for p in r.produits:
        for t in semaines:
            avant = s.stock_initial[p] if t == 0 else stock[p, t - 1] - retard[p, t - 1]
            produit = pulp.lpSum(x[p, u, t] for u in r.usines_par_produit[p])
            pb += stock[p, t] - retard[p, t] == avant + produit - float(s.demande.iloc[t][p])

    for u in r.usines:
        produits_u = [p for p in r.produits if u in r.usines_par_produit[p]]
        for t in semaines:
            pb += pulp.lpSum(x[p, u, t] for p in produits_u) <= s.capacite_usine[u][t] + hs[u, t]
            limite_hs = s.capacite_usine[u][t] * prm.part_heures_sup if s.heures_sup_autorisees else 0.0
            pb += hs[u, t] <= limite_hs

    for g in groupes:
        membres = [p for p in r.produits if r.groupe[p] == g]
        for t in semaines:
            pb += pulp.lpSum(x[p, u, t] for p in membres for u in r.usines_par_produit[p]) <= (
                achat[g, "principal", t] + achat[g, "secondaire", t]
            )
            pb += achat[g, "principal", t] <= s.capacite_fournisseur[g]["principal"][t]
            plafond = s.capacite_fournisseur[g]["secondaire"][t] if s.secondaire_autorise else 0.0
            pb += achat[g, "secondaire", t] <= plafond

    pb.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=limite_secondes))
    statut = pulp.LpStatus[pb.status]
    if statut != "Optimal":
        raise RuntimeError(f"le solveur n'a pas trouvé de plan optimal (statut {statut})")

    noms = s.semaines
    production = pd.DataFrame(
        [
            {"produit": p, "usine": u, "semaine": noms[t], "quantite": _valeur(x[p, u, t])}
            for p, u in paires for t in semaines
        ]
    )
    production = production[production["quantite"] > 0].reset_index(drop=True)
    return Plan(
        statut=statut,
        cout_total=round(float(pulp.value(pb.objective)), 1),
        production=production,
        stock=pd.DataFrame({p: [_valeur(stock[p, t]) for t in semaines] for p in r.produits}, index=noms),
        retard=pd.DataFrame({p: [_valeur(retard[p, t]) for t in semaines] for p in r.produits}, index=noms),
        achats=pd.DataFrame(
            [
                {"groupe": g, "fournisseur": f, "semaine": noms[t], "quantite": _valeur(achat[g, f, t])}
                for g in groupes for f in FOURNISSEURS for t in semaines
            ]
        ),
        heures_sup=pd.DataFrame(
            [{"usine": u, "semaine": noms[t], "quantite": _valeur(hs[u, t])} for u in r.usines for t in semaines]
        ),
        situation=s,
    )
