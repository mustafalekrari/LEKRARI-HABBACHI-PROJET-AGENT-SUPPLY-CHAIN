"""Adaptateur typé entre le paquet supplychain_app et le contrat de l'API."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from supplychain_app.agent import Agent
from supplychain_app.donnees import charger_reseau, dossier_donnees
from supplychain_app.prevision import charger_modele, chemin_modele
from supplychain_app.scenarios import Perturbation

LIGNES_PLAN_MAX = 500  # la page affiche un extrait ; le plan complet reste côté serveur


class ServicePlanification:
    """Point d'entrée unique de l'API : un agent, ses outils, et la forme des réponses."""

    def __init__(self, agent: Agent, artefact: str = "models/prevision.joblib") -> None:
        self.agent = agent
        self.artefact = artefact

    def sante(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "modele": self.agent.modele.previsionniste.nom,
            "artefact": self.artefact,
            "donnees": self.agent.reseau.source,
            "produits": len(self.agent.reseau.produits),
            "usines": len(self.agent.reseau.usines),
        }

    def reseau(self) -> dict[str, Any]:
        r = self.agent.reseau
        return {
            "produits": list(r.produits),
            "groupes": sorted(set(r.groupe.values())),
            "usines": list(r.usines),
        }

    def prevoir(self, produit: str, horizon: int) -> dict[str, Any]:
        return dict(self.agent.prevoir(produit, horizon))

    def planifier(self, horizon: int) -> dict[str, Any]:
        plan, indicateurs = self.agent.planifier(horizon)
        lignes = plan.production.sort_values("quantite", ascending=False).head(LIGNES_PLAN_MAX)
        return {
            "statut": "A_VALIDER",
            "horizon": horizon,
            "indicateurs": dict(indicateurs),
            "production": lignes.to_dict(orient="records"),
        }

    def simuler(
        self, type_: str, cible: str, duree: int, intensite: float, horizon: int
    ) -> dict[str, Any]:
        perturbation = Perturbation(type_, cible, duree, intensite)  # type: ignore[arg-type]
        c = self.agent.simuler(perturbation, horizon)
        return {
            "description": perturbation.decrire(),
            "reference": dict(c.reference),
            "plans": {nom: dict(ind) for nom, ind in c.plans.items()},
            "recommandation": c.recommandation,
            "justification": c.justification,
        }

    def demander(self, question: str) -> dict[str, Any]:
        reponse = self.agent.repondre(question)
        return {
            "intention": reponse.intention.type,
            "texte": reponse.texte,
            "reformule_par_llm": reponse.reformule_par_llm,
            "donnees": reponse.donnees,
        }


def load_service() -> ServicePlanification:
    """Charge données et modèle (FileNotFoundError s'il en manque un)."""
    reseau = charger_reseau(dossier_donnees())
    modele = charger_modele()
    chemin = chemin_modele()
    racine = Path(__file__).resolve().parents[1]
    artefact = chemin.relative_to(racine) if chemin.is_relative_to(racine) else chemin
    return ServicePlanification(Agent(reseau, modele), artefact=str(artefact))
