"""L'agent : comprend la question du planificateur, appelle les outils, explique les chiffres.

Principe de la fiche de cadrage : les chiffres viennent du modèle de prévision et du
solveur, jamais du langage. La réponse est d'abord rédigée par un gabarit à partir des
résultats des outils. Si un LLM est configuré (variables SUPPLYCHAIN_LLM_*), il peut
reformuler ce texte ; sa version n'est gardée que si elle ne contient aucun nombre
absent de la réponse calculée. Une question hors périmètre donne INDETERMINE.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
import urllib.request
from dataclasses import dataclass, field
from typing import Literal, cast

from supplychain_app.donnees import Reseau
from supplychain_app.indicateurs import Indicateurs, calculer
from supplychain_app.optimiseur import Plan, Situation, optimiser, situation_initiale
from supplychain_app.prevision import ModeleDemande
from supplychain_app.scenarios import Comparaison, Perturbation, comparer

TypeIntention = Literal["prevision", "plan", "scenario", "INDETERMINE"]
HORIZON_DEFAUT = 4
MOTS_NOMBRES = {"une": 1, "un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6}
NOMS_PLANS = {
    "attendre": "attendre sans action",
    "fournisseur_secondaire": "basculer sur le fournisseur secondaire",
    "heures_sup": "ouvrir des heures supplémentaires",
    "secondaire_et_heures_sup": "fournisseur secondaire et heures supplémentaires",
}


@dataclass(frozen=True)
class Intention:
    type: TypeIntention
    produit: str | None = None
    horizon: int = HORIZON_DEFAUT
    perturbation: Perturbation | None = None


@dataclass
class Reponse:
    intention: Intention
    texte: str
    donnees: dict[str, object] = field(default_factory=dict)
    reformule_par_llm: bool = False


def _normaliser(texte: str) -> str:
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return sans_accents.lower()


def _nombre(texte: str, motif: str) -> float | None:
    trouve = re.search(motif, texte)
    return float(trouve.group(1).replace(",", ".")) if trouve else None


class Agent:
    def __init__(self, reseau: Reseau, modele: ModeleDemande) -> None:
        self.reseau = reseau
        self.modele = modele
        self._situations: dict[int, Situation] = {}

    # ------------------------------------------------------------------ outils
    def situation(self, horizon: int = HORIZON_DEFAUT) -> Situation:
        if horizon not in self._situations:
            demande = self.modele.demande_prevue(horizon)
            self._situations[horizon] = situation_initiale(self.reseau, demande)
        return self._situations[horizon]

    def prevoir(self, produit: str, horizon: int = HORIZON_DEFAUT) -> dict[str, object]:
        return self.modele.prevoir(produit, horizon)

    def planifier(self, horizon: int = HORIZON_DEFAUT) -> tuple[Plan, Indicateurs]:
        plan = optimiser(self.situation(horizon))
        return plan, calculer(plan)

    def simuler(self, perturbation: Perturbation, horizon: int = HORIZON_DEFAUT) -> Comparaison:
        return comparer(self.situation(horizon), perturbation)

    def usine_critique(self) -> str:
        return self.planifier()[1]["usine_la_plus_chargee"]

    # ------------------------------------------------------------ compréhension
    def comprendre(self, question: str) -> Intention:
        q = _normaliser(question)
        for mot, chiffre in MOTS_NOMBRES.items():
            q = re.sub(rf"\b{mot} semaine", f"{chiffre} semaine", q)
        horizon = int(_nombre(q, r"horizon (?:de )?(\d+)") or HORIZON_DEFAUT)
        horizon = min(max(horizon, 1), 12)
        duree = int(_nombre(q, r"(\d+) semaines?") or 2)
        produit = next((p for p in self.reseau.produits if p.lower() in q), None)
        groupe = self._groupe_cite(q, produit)

        if re.search(r"\bgreve|arret (?:de |d')?(?:l')?usine|usine .*(?:fermee|arretee)", q):
            usine = next((u for u in self.reseau.usines if re.search(rf"\b{u}\b", q)), None)
            return Intention(
                "scenario",
                horizon=horizon,
                perturbation=Perturbation("greve", usine or self.usine_critique(), duree, 1.0),
            )
        if re.search(r"fournisseur|approvisionnement|livraison.*retard|retard.*(?:matiere|livraison)", q):
            perte = _nombre(q, r"(\d+(?:[.,]\d+)?) ?%")
            return Intention(
                "scenario",
                horizon=horizon,
                perturbation=Perturbation(
                    "retard_fournisseur", groupe or "tous", duree, (perte or 100.0) / 100
                ),
            )
        if re.search(r"\bpic\b|hausse|augment|explos|bond|\+ ?\d+ ?%", q):
            hausse = _nombre(q, r"(\d+(?:[.,]\d+)?) ?%")
            return Intention(
                "scenario",
                horizon=horizon,
                perturbation=Perturbation(
                    "pic_demande", groupe or "tous", duree, 1 + (hausse or 30.0) / 100
                ),
            )
        if produit and re.search(r"previ|prevoir|demande|vendre|ventes", q):
            return Intention("prevision", produit=produit, horizon=horizon)
        if re.search(r"\bplan\b|planifi|production|produire|usines?", q):
            return Intention("plan", horizon=horizon)
        return Intention("INDETERMINE")

    def _groupe_cite(self, q: str, produit: str | None) -> str | None:
        if produit:
            return self.reseau.groupe[produit]
        groupes = sorted(set(self.reseau.groupe.values()))
        trouve = re.search(r"groupe ([a-z])\b", q)
        if trouve and trouve.group(1).upper() in groupes:
            return trouve.group(1).upper()
        return None

    # ---------------------------------------------------------------- réponses
    def repondre(self, question: str) -> Reponse:
        intention = self.comprendre(question)
        if intention.type == "prevision" and intention.produit:
            reponse = self._repondre_prevision(intention)
        elif intention.type == "plan":
            reponse = self._repondre_plan(intention)
        elif intention.type == "scenario" and intention.perturbation:
            reponse = self._repondre_scenario(intention)
        else:
            reponse = Reponse(
                intention,
                "Je ne sais pas répondre à cette question avec les outils de planification. "
                "Exemples : « prévision de SOS001L12P », « plan de production sur 4 semaines », "
                "« grève à l'usine 1915 pendant 2 semaines », « retard du fournisseur du groupe S », "
                "« pic de demande de 30 % ».",
            )
        return reformuler(reponse)

    def _repondre_prevision(self, intention: Intention) -> Reponse:
        assert intention.produit is not None
        resultat = self.prevoir(intention.produit, intention.horizon)
        valeurs = [float(v) for v in cast(list[float], resultat["previsions"])]
        texte = (
            f"Demande prévue pour {intention.produit} sur {intention.horizon} semaine(s) : "
            + ", ".join(f"{v:,.0f}".replace(",", " ") for v in valeurs)
            + f" unités (méthode : {resultat['methode']})."
        )
        if resultat["incertain"]:
            texte += (
                " Attention : les ventes récentes de ce produit sont très variables, "
                "la prévision est à confirmer avec l'équipe commerciale."
            )
        return Reponse(intention, texte, {"prevision": resultat})

    def _repondre_plan(self, intention: Intention) -> Reponse:
        plan, ind = self.planifier(intention.horizon)
        usines = plan.production.groupby("usine")["quantite"].sum().sort_values(ascending=False)
        top = ", ".join(f"{u} ({q:,.0f})".replace(",", " ") for u, q in usines.head(3).items())
        texte = (
            f"Plan sur {intention.horizon} semaine(s) : coût {_m(ind['cout_total'])}, "
            f"taux de service {ind['taux_service']:.1%}, utilisation des usines "
            f"{ind['utilisation_usines']:.1%}. Usines les plus sollicitées : {top}. "
            "Ce plan est une proposition à valider en réunion S&OP avant injection dans l'ERP."
        )
        return Reponse(intention, texte, {"indicateurs": dict(ind)})

    def _repondre_scenario(self, intention: Intention) -> Reponse:
        assert intention.perturbation is not None
        c = self.simuler(intention.perturbation, intention.horizon)
        attendre = c.plans["attendre"]
        lignes = [
            f"Scénario : {c.perturbation.decrire()}.",
            f"Sans action, le taux de service passe de {c.reference['taux_service']:.1%} "
            f"à {attendre['taux_service']:.1%} et le coût de {_m(c.reference['cout_total'])} "
            f"à {_m(attendre['cout_total'])}.",
            "Plans de repli :",
        ]
        for nom, ind in c.plans.items():
            lignes.append(
                f"- {NOMS_PLANS[nom]} : coût {_m(ind['cout_total'])}, "
                f"service {ind['taux_service']:.1%}"
            )
        if c.recommandation == "A_ARBITRER":
            lignes.append(f"Recommandation : à arbitrer par le planificateur, {c.justification}.")
        else:
            lignes.append(f"Recommandation : {NOMS_PLANS[c.recommandation]}, {c.justification}.")
        absorbe = attendre["taux_service"] >= c.reference["taux_service"] - 0.001
        if absorbe and c.perturbation.type == "greve":
            lignes.append(
                "Le réseau absorbe la grève : la production bascule vers les autres usines "
                "autorisées pour les mêmes produits, d'où le léger surcoût."
            )
        elif absorbe:
            lignes.append("Les capacités actuelles suffisent à absorber la perturbation.")
        return Reponse(
            intention,
            "\n".join(lignes),
            {
                "reference": dict(c.reference),
                "plans": {n: dict(i) for n, i in c.plans.items()},
                "recommandation": c.recommandation,
            },
        )


def _m(valeur: float) -> str:
    return f"{valeur:,.0f}".replace(",", " ")


# ------------------------------------------------------------ reformulation LLM
def _nombres(texte: str) -> set[str]:
    return {n.replace(" ", "").replace(",", ".") for n in re.findall(r"\d[\d ,.]*\d|\d", texte)}


def reformuler(reponse: Reponse) -> Reponse:
    """Reformulation facultative par un LLM compatible OpenAI ; garde-fou sur les nombres."""
    url = os.environ.get("SUPPLYCHAIN_LLM_URL")
    cle = os.environ.get("SUPPLYCHAIN_LLM_CLE")
    nom_modele = os.environ.get("SUPPLYCHAIN_LLM_MODELE", "gpt-4o-mini")
    if not url or not cle or reponse.intention.type == "INDETERMINE":
        return reponse
    corps = {
        "model": nom_modele,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": "Tu es planificateur supply chain. Reformule en français clair pour "
                "un responsable S&OP. N'ajoute, ne retire et ne modifie aucun chiffre.",
            },
            {"role": "user", "content": reponse.texte},
        ],
    }
    requete = urllib.request.Request(
        url.rstrip("/") + "/chat/completions",
        data=json.dumps(corps).encode(),
        headers={"Authorization": f"Bearer {cle}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(requete, timeout=30) as r:  # noqa: S310 (URL configurée)
            texte = json.loads(r.read())["choices"][0]["message"]["content"]
    except (OSError, KeyError, IndexError, ValueError):
        return reponse
    if not isinstance(texte, str) or not _nombres(texte) <= _nombres(reponse.texte):
        return reponse  # un nombre inventé : on garde la version calculée
    return Reponse(reponse.intention, texte, reponse.donnees, reformule_par_llm=True)
