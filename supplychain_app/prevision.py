"""Prévision hebdomadaire de la demande par produit, et chargement du modèle entraîné.

Plusieurs prévisionnistes sont comparés à l'entraînement (src/train.py) ; le meilleur sur
la fenêtre de validation est sauvegardé. Tous partagent la même interface : à partir de
l'historique d'un produit, ils prévoient la semaine suivante ; l'horizon de plusieurs
semaines s'obtient en réinjectant chaque prévision (prévision récursive).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import numpy.typing as npt
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

RACINE = Path(__file__).resolve().parents[1]
RETARDS = (1, 2, 3, 4)
FENETRES = (4, 8)
HISTORIQUE_MINIMUM = max(max(RETARDS), max(FENETRES))
Tableau = npt.NDArray[np.float64]
SEUIL_INCERTITUDE = 0.5  # coefficient de variation au-delà duquel la prévision est fragile


def chemin_modele() -> Path:
    """Emplacement du modèle : la variable SUPPLYCHAIN_MODELE, sinon models/ à la racine."""
    return Path(
        os.environ.get("SUPPLYCHAIN_MODELE") or RACINE / "models" / "prevision.joblib"
    )


def wape(reel: npt.ArrayLike, prevu: npt.ArrayLike) -> float:
    """Weighted Absolute Percentage Error : somme des écarts / somme du réel."""
    reel_ = np.asarray(reel, dtype=float)
    prevu_ = np.asarray(prevu, dtype=float)
    total = reel_.sum()
    if total <= 0:
        raise ValueError("la WAPE n'est pas définie quand la demande réelle est nulle")
    return float(np.abs(reel_ - prevu_).sum() / total)


def caracteristiques(historique: Tableau) -> list[float]:
    """Retards et moyennes mobiles à partir des valeurs passées (la plus récente en dernier)."""
    h = np.asarray(historique, dtype=float)
    if len(h) < HISTORIQUE_MINIMUM:
        raise ValueError(f"au moins {HISTORIQUE_MINIMUM} semaines d'historique sont nécessaires")
    valeurs = [float(h[-k]) for k in RETARDS]
    valeurs += [float(h[-n:].mean()) for n in FENETRES]
    return valeurs


def table_apprentissage(ventes: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par (produit, semaine) : caractéristiques connues avant la semaine, demande."""
    lignes = []
    for produit in ventes.columns:
        serie = ventes[produit].to_numpy(dtype=float)
        for i in range(HISTORIQUE_MINIMUM, len(serie)):
            lignes.append(
                [produit, ventes.index[i], *caracteristiques(serie[:i]), serie[i]]
            )
    colonnes = ["produit", "semaine"]
    colonnes += [f"retard{k}" for k in RETARDS] + [f"mm{n}" for n in FENETRES]
    return pd.DataFrame(lignes, columns=[*colonnes, "demande"])


COLONNES = [f"retard{k}" for k in RETARDS] + [f"mm{n}" for n in FENETRES]


class Previsionniste:
    """Interface commune : nom, ajuster(table), prevoir_suivante(historique)."""

    nom = "abstrait"

    def ajuster(self, table: pd.DataFrame) -> Previsionniste:
        return self

    def prevoir_suivante(self, historique: Tableau) -> float:
        raise NotImplementedError

    def prevoir(self, historique: Tableau, horizon: int) -> list[float]:
        if horizon < 1:
            raise ValueError("l'horizon doit être d'au moins une semaine")
        h = list(np.asarray(historique, dtype=float))
        sortie = []
        for _ in range(horizon):
            valeur = max(0.0, float(self.prevoir_suivante(np.asarray(h))))
            sortie.append(valeur)
            h.append(valeur)
        return sortie


class Naif(Previsionniste):
    """La semaine prochaine ressemble à la dernière."""

    nom = "naif (semaine précédente)"

    def prevoir_suivante(self, historique: Tableau) -> float:
        return float(historique[-1])


class MoyenneMobile(Previsionniste):
    def __init__(self, fenetre: int) -> None:
        self.fenetre = fenetre
        self.nom = f"moyenne mobile {fenetre} semaines"

    def prevoir_suivante(self, historique: Tableau) -> float:
        return float(np.mean(historique[-self.fenetre:]))


class RegressionRelative(Previsionniste):
    """Ridge sur les caractéristiques divisées par la moyenne 8 semaines.

    Les produits vont de quelques unités à des centaines de milliers par semaine :
    travailler en relatif permet d'apprendre un seul modèle pour tous.
    """

    nom = "ridge relative (sklearn)"

    def __init__(self, alpha: float = 10.0) -> None:
        self.modele = Ridge(alpha=alpha)

    def _x(self, x: Tableau) -> Tableau:
        echelle = x[:, -1:] + 1.0  # mm8
        return np.asarray(x / echelle, dtype=np.float64)

    def ajuster(self, table: pd.DataFrame) -> RegressionRelative:
        x = table[COLONNES].to_numpy(dtype=float)
        y = table["demande"].to_numpy(dtype=float) / (x[:, -1] + 1.0)
        self.modele.fit(self._x(x), y)
        return self

    def prevoir_suivante(self, historique: Tableau) -> float:
        x = np.asarray([caracteristiques(historique)])
        return float(self.modele.predict(self._x(x))[0] * (x[0, -1] + 1.0))


class GradientBoosting(Previsionniste):
    nom = "gradient boosting (sklearn)"

    def __init__(self, graine: int = 42) -> None:
        self.modele = HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.05, random_state=graine
        )

    def ajuster(self, table: pd.DataFrame) -> GradientBoosting:
        self.modele.fit(table[COLONNES], table["demande"])
        return self

    def prevoir_suivante(self, historique: Tableau) -> float:
        x = pd.DataFrame([caracteristiques(historique)], columns=COLONNES)
        return float(self.modele.predict(x)[0])


def candidats(graine: int = 42) -> list[Previsionniste]:
    return [
        Naif(),
        MoyenneMobile(4),
        MoyenneMobile(8),
        RegressionRelative(),
        GradientBoosting(graine),
    ]


@dataclass
class ModeleDemande:
    """Ce qui est sauvegardé : le prévisionniste retenu et l'historique de référence."""

    previsionniste: Previsionniste
    ventes: pd.DataFrame
    wape_test: float

    def prevoir(self, produit: str, horizon: int = 4) -> dict[str, object]:
        if produit not in self.ventes.columns:
            raise KeyError(f"produit inconnu : {produit}")
        serie = self.ventes[produit].to_numpy(dtype=float)
        valeurs = self.previsionniste.prevoir(serie, horizon)
        recent = serie[-8:]
        moyenne = float(recent.mean())
        cv = float(recent.std() / moyenne) if moyenne > 0 else float("inf")
        return {
            "produit": produit,
            "horizon": horizon,
            "previsions": [round(v, 1) for v in valeurs],
            "methode": self.previsionniste.nom,
            "variabilite": round(cv, 3) if np.isfinite(cv) else None,
            "incertain": bool(not np.isfinite(cv) or cv > SEUIL_INCERTITUDE),
        }

    def demande_prevue(self, horizon: int = 4) -> pd.DataFrame:
        """Tableau semaines × produits, entrée de l'optimiseur."""
        donnees = {
            p: self.previsionniste.prevoir(self.ventes[p].to_numpy(dtype=float), horizon)
            for p in self.ventes.columns
        }
        return pd.DataFrame(donnees, index=[f"S+{i + 1}" for i in range(horizon)])


@lru_cache(maxsize=1)
def charger_modele() -> ModeleDemande:
    chemin = chemin_modele()
    if not chemin.is_file():
        raise FileNotFoundError(
            f"modèle introuvable : {chemin}. Lancez python src/train.py, "
            "ou indiquez son chemin dans la variable SUPPLYCHAIN_MODELE"
        )
    modele = joblib.load(chemin)
    if not isinstance(modele, ModeleDemande):
        raise TypeError("Le fichier du modèle ne contient pas un ModeleDemande valide.")
    return modele
