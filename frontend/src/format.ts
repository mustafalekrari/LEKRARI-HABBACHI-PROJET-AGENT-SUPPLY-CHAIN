// Mise en forme et calculs d'affichage, sans React : testés par vitest (format.test.ts).
import type { Indicateurs, LigneProduction, Scenario } from "./api";

const nombre = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 });
const pourcent = new Intl.NumberFormat("fr-FR", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** 1323128 → « 1 323 128 » (espaces fines insécables remplacées par des espaces simples). */
export function formatNombre(valeur: number): string {
  return nombre.format(valeur).replace(/ | /g, " ");
}

/** 0.846 → « 84,6 % ». */
export function formatPct(valeur: number): string {
  return pourcent.format(valeur).replace(/ | /g, " ");
}

export const NOMS_PLANS: Record<string, string> = {
  attendre: "Attendre",
  fournisseur_secondaire: "Fournisseur secondaire",
  heures_sup: "Heures supplémentaires",
  secondaire_et_heures_sup: "Secondaire + heures sup.",
  A_ARBITRER: "Aucun plan suffisant : à arbitrer en S&OP",
};

export type LignePlan = { cle: string; plan: string; recommande: boolean; indicateurs: Indicateurs };

/** Référence puis les quatre plans de repli, le recommandé marqué. */
export function lignesPlans(s: Scenario): LignePlan[] {
  const lignes: LignePlan[] = [
    { cle: "reference", plan: "Référence (sans perturbation)", recommande: false, indicateurs: s.reference },
  ];
  for (const [cle, indicateurs] of Object.entries(s.plans)) {
    lignes.push({ cle, plan: NOMS_PLANS[cle] ?? cle, recommande: cle === s.recommandation, indicateurs });
  }
  return lignes;
}

/** Production totale par usine, de la plus chargée à la moins chargée. */
export function chargeParUsine(lignes: LigneProduction[], max = 12): { usine: string; quantite: number }[] {
  const total = new Map<string, number>();
  for (const l of lignes) total.set(l.usine, (total.get(l.usine) ?? 0) + l.quantite);
  return [...total.entries()]
    .map(([usine, quantite]) => ({ usine, quantite: Math.round(quantite) }))
    .sort((a, b) => b.quantite - a.quantite)
    .slice(0, max);
}

/** Le plan au format CSV, pour le téléchargement. */
export function versCsv(lignes: LigneProduction[]): string {
  const corps = lignes.map((l) => [l.produit, l.usine, l.semaine, l.quantite].join(","));
  return ["produit,usine,semaine,quantite", ...corps].join("\n");
}

export const EXEMPLES = [
  "Le fournisseur du groupe S a 2 semaines de retard, que faire ?",
  "Grève à l'usine 2111 pendant 2 semaines",
  "Pic de demande de 60 % sur le groupe S",
  "Prévision de demande pour SOS001L12P",
  "Donne-moi le plan de production sur 4 semaines",
];

export const INTENTIONS: Record<string, string> = {
  prevision: "Prévision",
  plan: "Plan de production",
  scenario: "Scénario de perturbation",
  documentation: "Documentation (RAG)",
  INDETERMINE: "Hors périmètre",
};
