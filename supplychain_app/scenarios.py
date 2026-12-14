"""Perturbations et plans de repli chiffrés.

Une perturbation modifie la Situation (capacité d'usine, approvisionnement, demande) ;
chaque plan de repli ouvre une ou plusieurs options, puis l'optimiseur est relancé.
La recommandation est le plan le moins cher qui atteint le taux de service visé ;
si aucun ne l'atteint, la décision est rendue au planificateur (A_ARBITRER).
"""
from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Literal

from supplychain_app.indicateurs import SEUIL_SERVICE, Indicateurs, calculer
from supplychain_app.optimiseur import Situation, optimiser

TypePerturbation = Literal["retard_fournisseur", "greve", "pic_demande", "aucune"]
PLANS_DE_REPLI: dict[str, tuple[bool, bool]] = {
    # nom : (fournisseur secondaire, heures supplémentaires)
    "attendre": (False, False),
    "fournisseur_secondaire": (True, False),
    "heures_sup": (False, True),
    "secondaire_et_heures_sup": (True, True),
}


@dataclass(frozen=True)
class Perturbation:
    type: TypePerturbation
    cible: str = "tous"  # groupe de produits (S, P, A, M, E), code usine, ou « tous »
    duree: int = 2  # semaines touchées, à partir de la première
    intensite: float = 1.0  # retard/grève : part de capacité perdue ; pic : facteur de demande

    def decrire(self) -> str:
        if self.type == "greve":
            return f"grève à l'usine {self.cible} pendant {self.duree} semaine(s)"
        if self.type == "retard_fournisseur":
            if self.cible == "tous":
                qui, leurs = "fournisseurs principaux", "leurs"
            else:
                qui, leurs = f"fournisseur principal du groupe {self.cible}", "ses"
            return f"{qui} : {self.intensite:.0%} de {leurs} livraisons perdues pendant {self.duree} semaine(s)"
        if self.type == "pic_demande":
            perimetre = "tous les produits" if self.cible == "tous" else f"le groupe {self.cible}"
            return f"demande × {self.intensite:.2f} sur {perimetre} pendant {self.duree} semaine(s)"
        return "situation de référence, sans perturbation"


def appliquer(situation: Situation, perturbation: Perturbation) -> Situation:
    """Renvoie une copie de la situation perturbée ; l'originale reste intacte."""
    s = copy.deepcopy(situation)
    n = len(s.demande)
    semaines = range(min(max(perturbation.duree, 0), n))
    if perturbation.type == "greve":
        if perturbation.cible not in s.capacite_usine:
            raise ValueError(f"usine inconnue : {perturbation.cible}")
        for t in semaines:
            s.capacite_usine[perturbation.cible][t] *= 1.0 - min(perturbation.intensite, 1.0)
    elif perturbation.type == "retard_fournisseur":
        cibles = list(s.capacite_fournisseur) if perturbation.cible == "tous" else [perturbation.cible]
        for g in cibles:
            if g not in s.capacite_fournisseur:
                raise ValueError(f"groupe de produits inconnu : {g}")
            for t in semaines:
                s.capacite_fournisseur[g]["principal"][t] *= 1.0 - min(perturbation.intensite, 1.0)
    elif perturbation.type == "pic_demande":
        if perturbation.intensite <= 0:
            raise ValueError("le facteur de demande doit être positif")
        if perturbation.cible == "tous":
            colonnes = list(s.demande.columns)
        else:
            colonnes = [p for p in s.demande.columns if s.reseau.groupe[p] == perturbation.cible]
            if not colonnes:
                raise ValueError(f"groupe de produits inconnu : {perturbation.cible}")
        for t in semaines:
            s.demande.iloc[t, [s.demande.columns.get_loc(c) for c in colonnes]] *= perturbation.intensite
    return s


@dataclass
class Comparaison:
    perturbation: Perturbation
    reference: Indicateurs  # plan sans perturbation, pour chiffrer l'impact
    plans: dict[str, Indicateurs]
    recommandation: str  # nom d'un plan de repli, ou « A_ARBITRER »
    justification: str


def comparer(situation: Situation, perturbation: Perturbation) -> Comparaison:
    reference = calculer(optimiser(situation))
    perturbee = appliquer(situation, perturbation)
    resultats: dict[str, Indicateurs] = {}
    for nom, (secondaire, heures_sup) in PLANS_DE_REPLI.items():
        variante = copy.deepcopy(perturbee)
        variante.secondaire_autorise = secondaire
        variante.heures_sup_autorisees = heures_sup
        resultats[nom] = calculer(optimiser(variante))

    suffisants = {n: i for n, i in resultats.items() if i["taux_service"] >= SEUIL_SERVICE}
    if suffisants:
        choix = min(suffisants, key=lambda n: suffisants[n]["cout_total"])
        i = resultats[choix]
        justification = (
            f"plan le moins cher ({i['cout_total']:,.0f}) parmi ceux qui atteignent "
            f"{SEUIL_SERVICE:.0%} de service (service {i['taux_service']:.1%})"
        ).replace(",", " ")
    else:
        choix = "A_ARBITRER"
        meilleur = max(resultats, key=lambda n: resultats[n]["taux_service"])
        justification = (
            f"aucun plan n'atteint {SEUIL_SERVICE:.0%} de service ; le meilleur, "
            f"{meilleur}, plafonne à {resultats[meilleur]['taux_service']:.1%} : "
            "décision à prendre en réunion S&OP"
        )
    return Comparaison(perturbation, reference, resultats, choix, justification)
