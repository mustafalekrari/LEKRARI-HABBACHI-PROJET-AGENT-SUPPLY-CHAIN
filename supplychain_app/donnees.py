"""Chargement du réseau supply chain à partir des fichiers SupplyGraph.

SupplyGraph (Wasi et al., AAAI 2024) : données réelles de planification de production
d'une grande entreprise FMCG du Bangladesh, 2023-01-01 → 2023-08-09.
Source : https://github.com/CIOL-SUST/SupplyGraph (aussi sur Kaggle).

Seuls quatre fichiers sont utilisés, rangés dans data/supplygraph/ :

- Nodes Type (Plant & Storage).csv        quelles usines fabriquent quel produit
- Node Types (Product Group and Subgroup).csv   groupe de chaque produit
- Sales Order.csv                         commandes clients journalières (unités)
- Production .csv                         production journalière (unités)
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
FICHIERS = {
    "usines": "Nodes Type (Plant & Storage).csv",
    "groupes": "Node Types (Product Group and Subgroup).csv",
    "ventes": "Sales Order.csv",
    "production": "Production .csv",
}


# Périmètre réduit retenu pour le projet : 3 usines réelles de SupplyGraph et les 10 produits
# qu'elles fabriquent le plus. L'usine 2111 est la seule à fabriquer 7 d'entre eux, ce qui rend
# les scénarios (grève, retard fournisseur) parlants. SUPPLYCHAIN_PERIMETRE=complet garde tout.
PERIMETRE_REDUIT = {
    "usines": ["1921", "1922", "2111"],
    "produits": [
        "SOS001L12P", "SOS005L04P", "SOS002L09P", "ATN01K24P", "SOS500M24P",
        "POV001L24P", "SOS003L04P", "AT5X5K", "POP001L12P", "MAR01K24P",
    ],
}


def perimetre_demande() -> str:
    """« reduit » (par défaut) ou « complet », par la variable SUPPLYCHAIN_PERIMETRE."""
    valeur = os.environ.get("SUPPLYCHAIN_PERIMETRE", "reduit").strip().lower()
    if valeur not in {"reduit", "complet"}:
        raise ValueError("SUPPLYCHAIN_PERIMETRE vaut « reduit » ou « complet »")
    return valeur


def dossier_donnees() -> Path:
    """Emplacement des données : la variable SUPPLYCHAIN_DONNEES, sinon data/supplygraph."""
    return Path(
        os.environ.get("SUPPLYCHAIN_DONNEES") or RACINE / "data" / "supplygraph"
    )


@dataclass
class Reseau:
    """Le réseau tel que l'optimiseur le voit : produits, groupes, usines, historiques."""

    produits: list[str]
    groupe: dict[str, str]
    usines_par_produit: dict[str, list[str]]
    ventes: pd.DataFrame  # index = semaine, colonnes = produits
    production: pd.DataFrame  # index = semaine, colonnes = produits
    source: str = "supplygraph"
    perimetre: str = "complet"
    usines: list[str] = field(init=False)

    def __post_init__(self) -> None:
        self.usines = sorted({u for us in self.usines_par_produit.values() for u in us})


def _hebdo(chemin: Path) -> pd.DataFrame:
    """Journalier → hebdomadaire ; on retire la première et la dernière semaine, incomplètes."""
    jour = pd.read_csv(chemin, parse_dates=["Date"]).set_index("Date").sort_index()
    jour = jour.apply(pd.to_numeric, errors="coerce").fillna(0.0).clip(lower=0.0)
    semaine = jour.resample("W-SUN").sum()
    debut_complet = jour.index.min() + pd.Timedelta(days=6)
    fin_complete = jour.index.max()
    garde = (semaine.index >= debut_complet) & (semaine.index <= fin_complete)
    return semaine.loc[garde]


def _nom_produit(colonne: str) -> str:
    """Les fichiers temporels dupliquent une colonne (« POP001L12P.1 ») : même produit."""
    return colonne.split(".", 1)[0]


def charger_reseau(dossier: Path | None = None, perimetre: str | None = None) -> Reseau:
    dossier = dossier or dossier_donnees()
    perimetre = perimetre or perimetre_demande()
    manquants = [nom for nom in FICHIERS.values() if not (dossier / nom).is_file()]
    if manquants:
        raise FileNotFoundError(
            f"données introuvables dans {dossier} : {', '.join(manquants)}. "
            "Lancez python src/download_data.py (ou python src/make_demo.py hors ligne)"
        )
    ventes = _hebdo(dossier / FICHIERS["ventes"])
    production = _hebdo(dossier / FICHIERS["production"])
    # colonnes dupliquées : on additionne sous le même nom de produit
    ventes = ventes.T.groupby(_nom_produit).sum().T
    production = production.T.groupby(_nom_produit).sum().T.reindex(
        columns=ventes.columns, fill_value=0.0
    )

    usines = pd.read_csv(dossier / FICHIERS["usines"]).dropna(subset=["Node", "Plant"])
    usines["Plant"] = usines["Plant"].astype(int).astype(str)
    usines_par_produit = {
        str(p): sorted(set(g["Plant"]))
        for p, g in usines.groupby("Node")
    }
    groupes = pd.read_csv(dossier / FICHIERS["groupes"])
    groupe = {str(n): str(g) for n, g in zip(groupes["Node"], groupes["Group"], strict=True)}

    # Périmètre réduit : seulement si ses usines existent dans ces données (pas dans le réseau de démo)
    retenu = "complet"
    toutes = {u for us in usines_par_produit.values() for u in us}
    if perimetre == "reduit" and set(PERIMETRE_REDUIT["usines"]) <= toutes:
        garder = set(PERIMETRE_REDUIT["usines"])
        usines_par_produit = {
            p: sorted(set(us) & garder)
            for p, us in usines_par_produit.items()
            if p in PERIMETRE_REDUIT["produits"] and set(us) & garder
        }
        retenu = "reduit"

    # Un produit sans usine connue ou sans vente ne peut pas être planifié
    produits = [
        p for p in ventes.columns
        if p in usines_par_produit and p in groupe and ventes[p].sum() > 0
    ]
    if not produits:
        raise ValueError("aucun produit exploitable : vérifiez les fichiers de données")
    return Reseau(
        produits=produits,
        groupe={p: groupe[p] for p in produits},
        usines_par_produit={p: usines_par_produit[p] for p in produits},
        ventes=ventes[produits],
        production=production[produits],
        source=dossier.name,
        perimetre=retenu,
    )
