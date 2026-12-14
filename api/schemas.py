"""Schémas des requêtes et réponses de l'API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TypePerturbation = Literal["retard_fournisseur", "greve", "pic_demande"]
Intention = Literal["prevision", "plan", "scenario", "documentation", "INDETERMINE"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PrevisionRequest(_Strict):
    produit: str = Field(min_length=1, max_length=40)
    horizon: int = Field(default=4, ge=1, le=12)


class PrevisionResponse(BaseModel):
    produit: str
    horizon: int
    previsions: list[float]
    methode: str
    variabilite: float | None
    incertain: bool


class PlanRequest(_Strict):
    horizon: int = Field(default=4, ge=1, le=12)


class Indicateurs(BaseModel):
    cout_total: float
    taux_service: float = Field(ge=0.0, le=1.0)
    unites_en_retard_fin: float
    stock_final: float
    utilisation_usines: float
    usine_la_plus_chargee: str
    achats_secondaire: float
    heures_sup: float
    capacites_respectees: bool


class LigneProduction(BaseModel):
    produit: str
    usine: str
    semaine: str
    quantite: float


class PlanResponse(BaseModel):
    statut: Literal["A_VALIDER"]
    horizon: int
    indicateurs: Indicateurs
    production: list[LigneProduction]


class ScenarioRequest(_Strict):
    type: TypePerturbation
    cible: str = Field(default="tous", min_length=1, max_length=20)
    duree: int = Field(default=2, ge=1, le=12)
    intensite: float = Field(default=1.0, gt=0.0, le=3.0)
    horizon: int = Field(default=4, ge=1, le=12)


class ScenarioResponse(BaseModel):
    description: str
    reference: Indicateurs
    plans: dict[str, Indicateurs]
    recommandation: str
    justification: str


class AgentRequest(_Strict):
    question: str = Field(min_length=1, max_length=500)

    @field_validator("question")
    @classmethod
    def refuser_question_vide(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("la question ne peut pas être vide ou composée d'espaces")
        return value


class AgentResponse(BaseModel):
    intention: Intention
    texte: str
    reformule_par_llm: bool
    donnees: dict[str, object]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    modele: str
    artefact: str
    donnees: str
    produits: int
    usines: int


class ReseauResponse(BaseModel):
    produits: list[str]
    groupes: list[str]
    usines: list[str]
