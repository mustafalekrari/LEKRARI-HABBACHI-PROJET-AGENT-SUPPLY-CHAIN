import { describe, expect, it } from "vitest";

import { messageErreur, INJOIGNABLE, SANS_SERVICE, type Indicateurs, type Scenario } from "./api";
import { chargeParUsine, formatNombre, formatPct, lignesPlans, versCsv } from "./format";

const ind = (cout: number, service: number): Indicateurs => ({
  cout_total: cout,
  taux_service: service,
  unites_en_retard_fin: 0,
  stock_final: 0,
  utilisation_usines: 0.43,
  usine_la_plus_chargee: "1915",
  achats_secondaire: 0,
  heures_sup: 0,
  capacites_respectees: true,
});

describe("mise en forme", () => {
  it("écrit les nombres et les pourcentages à la française", () => {
    expect(formatNombre(1323128)).toBe("1 323 128");
    expect(formatPct(0.846)).toBe("84,6 %");
  });
});

describe("plans de repli", () => {
  const scenario: Scenario = {
    description: "fournisseur principal du groupe S",
    reference: ind(678037, 1),
    plans: { attendre: ind(1323128, 0.846), fournisseur_secondaire: ind(697128, 1) },
    recommandation: "fournisseur_secondaire",
    justification: "…",
  };

  it("place la référence en premier et marque le plan recommandé", () => {
    const lignes = lignesPlans(scenario);
    expect(lignes.map((l) => l.plan)).toEqual(["Référence (sans perturbation)", "Attendre", "Fournisseur secondaire"]);
    expect(lignes.filter((l) => l.recommande).map((l) => l.cle)).toEqual(["fournisseur_secondaire"]);
  });

  it("ne marque aucun plan quand la décision revient au planificateur", () => {
    expect(lignesPlans({ ...scenario, recommandation: "A_ARBITRER" }).some((l) => l.recommande)).toBe(false);
  });
});

describe("plan de production", () => {
  const lignes = [
    { produit: "A", usine: "1001", semaine: "S+1", quantite: 10.4 },
    { produit: "B", usine: "1002", semaine: "S+1", quantite: 30 },
    { produit: "A", usine: "1001", semaine: "S+2", quantite: 25 },
  ];

  it("additionne la charge par usine, la plus chargée d'abord", () => {
    expect(chargeParUsine(lignes)).toEqual([
      { usine: "1001", quantite: 35 },
      { usine: "1002", quantite: 30 },
    ]);
  });

  it("exporte le plan en CSV", () => {
    expect(versCsv(lignes).split("\n")).toEqual([
      "produit,usine,semaine,quantite",
      "A,1001,S+1,10.4",
      "B,1002,S+1,30",
      "A,1001,S+2,25",
    ]);
  });
});

describe("messages d'erreur", () => {
  it("traduit les statuts HTTP de l'API", () => {
    expect(messageErreur(422, "produit inconnu : X")).toBe("Requête refusée : produit inconnu : X.");
    expect(messageErreur(422, [{ loc: ["body"] }])).toBe("Requête refusée : paramètres hors contrat.");
    expect(messageErreur(503, undefined)).toBe(SANS_SERVICE);
    expect(messageErreur(500, "x")).toBe("Erreur interne de l'API (HTTP 500).");
    expect(INJOIGNABLE).toContain("lancer.sh");
  });
});
