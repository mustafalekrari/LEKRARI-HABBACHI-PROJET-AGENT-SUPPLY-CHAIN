"""Client HTTP et traduction du contrat API pour l'interface."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

import httpx

API_URL = os.environ.get("SUPPLYCHAIN_API_URL", "http://127.0.0.1:8000")
TIMEOUT = 120.0  # une comparaison de scénarios relance quatre fois le solveur
REFUS = "Requête refusée par l'API"
SANS_SERVICE = "Données ou modèle absents : lancez python src/download_data.py puis python src/train.py."
INJOIGNABLE = "API injoignable : lancez d'abord uvicorn api.main:app."
REPONSE_INVALIDE = "Réponse invalide de l'API."
NOMS_PLANS = {
    "attendre": "Attendre",
    "fournisseur_secondaire": "Fournisseur secondaire",
    "heures_sup": "Heures supplémentaires",
    "secondaire_et_heures_sup": "Secondaire + heures sup",
    "A_ARBITRER": "Aucun plan suffisant : à arbitrer en S&OP",
}


@dataclass(frozen=True)
class Reponse:
    ok: bool
    donnees: dict[str, Any] = field(default_factory=dict)
    message: str = ""


def creer_session() -> httpx.Client:
    return httpx.Client(base_url=API_URL, timeout=TIMEOUT)


def _erreur_http(response: httpx.Response) -> Reponse:
    if response.status_code == 422:
        try:
            detail = response.json().get("detail")
        except ValueError:
            detail = None
        precision = detail if isinstance(detail, str) else "paramètres hors contrat"
        return Reponse(ok=False, message=f"{REFUS} : {precision}.")
    if response.status_code == 503:
        return Reponse(ok=False, message=SANS_SERVICE)
    return Reponse(ok=False, message=f"Erreur interne de l'API (HTTP {response.status_code}).")


def _appeler(
    session: httpx.Client, methode: str, route: str, cles: tuple[str, ...], corps: dict[str, Any] | None = None
) -> Reponse:
    try:
        response = session.request(methode, route, json=corps)
    except httpx.RequestError:
        return Reponse(ok=False, message=INJOIGNABLE)
    if response.status_code != 200:
        return _erreur_http(response)
    try:
        donnees = response.json()
        if not isinstance(donnees, dict) or not all(cle in donnees for cle in cles):
            raise ValueError("réponse hors contrat")
    except ValueError:
        return Reponse(ok=False, message=REPONSE_INVALIDE)
    return Reponse(ok=True, donnees=donnees)


def sante(session: httpx.Client) -> Reponse:
    reponse = _appeler(session, "GET", "/health", ("status", "modele", "donnees"))
    if reponse.ok:
        d = reponse.donnees
        message = f"{d['modele']} · données {d['donnees']} ({d.get('produits')} produits, {d.get('usines')} usines)"
        return Reponse(ok=True, donnees=d, message=message)
    return reponse


def reseau(session: httpx.Client) -> Reponse:
    return _appeler(session, "GET", "/reseau", ("produits", "groupes", "usines"))


def prevoir(session: httpx.Client, produit: str, horizon: int = 4) -> Reponse:
    return _appeler(
        session, "POST", "/prevision", ("previsions", "incertain"), {"produit": produit, "horizon": horizon}
    )


def planifier(session: httpx.Client, horizon: int = 4) -> Reponse:
    return _appeler(session, "POST", "/plan", ("indicateurs", "production"), {"horizon": horizon})


def simuler(
    session: httpx.Client, type_: str, cible: str, duree: int, intensite: float, horizon: int = 4
) -> Reponse:
    corps = {"type": type_, "cible": cible, "duree": duree, "intensite": intensite, "horizon": horizon}
    return _appeler(session, "POST", "/scenario", ("plans", "recommandation", "reference"), corps)


def demander(session: httpx.Client, question: str) -> Reponse:
    return _appeler(session, "POST", "/agent", ("intention", "texte"), {"question": question})


def tableau_plans(reponse: Reponse) -> list[dict[str, Any]]:
    """Une ligne par plan de repli (plus la référence), prête pour st.dataframe."""
    d = reponse.donnees
    lignes = [{"plan": "Référence (sans perturbation)", **d["reference"]}]
    for nom, indicateurs in d["plans"].items():
        lignes.append({"plan": NOMS_PLANS.get(nom, nom), **indicateurs})
    for ligne in lignes:
        ligne["recommande"] = ligne["plan"] == NOMS_PLANS.get(d["recommandation"])
    return lignes
