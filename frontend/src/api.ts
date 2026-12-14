// Client de l'API FastAPI : chaque réponse devient un résultat ou un message lisible.

export type Indicateurs = {
  cout_total: number;
  taux_service: number;
  unites_en_retard_fin: number;
  stock_final: number;
  utilisation_usines: number;
  usine_la_plus_chargee: string;
  achats_secondaire: number;
  heures_sup: number;
  capacites_respectees: boolean;
};
export type Sante = { status: "ok"; modele: string; artefact: string; donnees: string; produits: number; usines: number };
export type Reseau = { produits: string[]; groupes: string[]; usines: string[] };
export type Prevision = {
  produit: string;
  horizon: number;
  previsions: number[];
  methode: string;
  variabilite: number | null;
  incertain: boolean;
};
export type LigneProduction = { produit: string; usine: string; semaine: string; quantite: number };
export type Plan = { statut: "A_VALIDER"; horizon: number; indicateurs: Indicateurs; production: LigneProduction[] };
export type TypePerturbation = "retard_fournisseur" | "greve" | "pic_demande";
export type Scenario = {
  description: string;
  reference: Indicateurs;
  plans: Record<string, Indicateurs>;
  recommandation: string;
  justification: string;
};
export type Citation = { source: string; section: string; extrait: string };
export type ReponseAgent = {
  intention: "prevision" | "plan" | "scenario" | "documentation" | "INDETERMINE";
  texte: string;
  reformule_par_llm: boolean;
  donnees: { citations?: Citation[]; [cle: string]: unknown };
};

export type Resultat<T> = { ok: true; donnees: T } | { ok: false; message: string };

export const INJOIGNABLE = "API injoignable : lancez d'abord bash lancer.sh (ou uvicorn api.main:app).";
export const SANS_SERVICE = "Données ou modèle absents : lancez python src/download_data.py puis python src/train.py.";

export function messageErreur(statut: number, detail: unknown): string {
  if (statut === 422) {
    return `Requête refusée : ${typeof detail === "string" ? detail : "paramètres hors contrat"}.`;
  }
  if (statut === 503) return typeof detail === "string" ? detail : SANS_SERVICE;
  return `Erreur interne de l'API (HTTP ${statut}).`;
}

async function appeler<T>(route: string, corps?: object): Promise<Resultat<T>> {
  let reponse: Response;
  try {
    reponse = await fetch(route, {
      method: corps ? "POST" : "GET",
      headers: corps ? { "Content-Type": "application/json" } : undefined,
      body: corps ? JSON.stringify(corps) : undefined,
    });
  } catch {
    return { ok: false, message: INJOIGNABLE };
  }
  let json: unknown = null;
  try {
    json = await reponse.json();
  } catch {
    json = null;
  }
  if (!reponse.ok) {
    const detail = json && typeof json === "object" ? (json as { detail?: unknown }).detail : undefined;
    return { ok: false, message: messageErreur(reponse.status, detail) };
  }
  if (!json || typeof json !== "object") return { ok: false, message: "Réponse invalide de l'API." };
  return { ok: true, donnees: json as T };
}

export const api = {
  sante: () => appeler<Sante>("/health"),
  reseau: () => appeler<Reseau>("/reseau"),
  prevoir: (produit: string, horizon: number) => appeler<Prevision>("/prevision", { produit, horizon }),
  planifier: (horizon: number) => appeler<Plan>("/plan", { horizon }),
  simuler: (type: TypePerturbation, cible: string, duree: number, intensite: number, horizon: number) =>
    appeler<Scenario>("/scenario", { type, cible, duree, intensite, horizon }),
  demander: (question: string) => appeler<ReponseAgent>("/agent", { question }),
};
