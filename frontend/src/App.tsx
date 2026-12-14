import { useEffect, useState } from "react";

import { api, type Reseau, type Sante } from "./api";
import OngletAgent from "./onglets/Agent";
import OngletPerturbations from "./onglets/Perturbations";
import OngletPlan from "./onglets/Plan";
import OngletPrevisions from "./onglets/Previsions";

const ONGLETS = ["Agent", "Prévisions", "Plan de production", "Perturbations"] as const;
type Onglet = (typeof ONGLETS)[number];

export default function App() {
  const [sante, setSante] = useState<Sante | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [reseau, setReseau] = useState<Reseau>({ produits: [], groupes: [], usines: [] });
  const [onglet, setOnglet] = useState<Onglet>("Agent");
  const [horizon, setHorizon] = useState(4);

  useEffect(() => {
    api.sante().then((r) => (r.ok ? setSante(r.donnees) : setErreur(r.message)));
    api.reseau().then((r) => r.ok && setReseau(r.donnees));
  }, []);

  return (
    <div className="page">
      <header className="entete">
        <div>
          <p className="surtitre">Sujet n°30 · données réelles SupplyGraph</p>
          <h1>Agent de planification de la chaîne d’approvisionnement</h1>
        </div>
        <div className="entete-droite">
          {sante && (
            <span className="pastille ok" title={sante.artefact}>
              API prête · {sante.modele} · {sante.produits} produits, {sante.usines} usines
            </span>
          )}
          <label className="horizon">
            Horizon
            <select value={horizon} onChange={(e) => setHorizon(Number(e.target.value))}>
              {Array.from({ length: 12 }, (_, i) => i + 1).map((h) => (
                <option key={h} value={h}>
                  {h} semaine{h > 1 ? "s" : ""}
                </option>
              ))}
            </select>
          </label>
        </div>
      </header>

      {erreur ? (
        <div className="alerte erreur">{erreur}</div>
      ) : (
        <>
          <nav className="onglets" role="tablist">
            {ONGLETS.map((o) => (
              <button key={o} role="tab" aria-selected={o === onglet} className={o === onglet ? "actif" : ""} onClick={() => setOnglet(o)}>
                {o}
              </button>
            ))}
          </nav>
          <main>
            {onglet === "Agent" && <OngletAgent />}
            {onglet === "Prévisions" && <OngletPrevisions produits={reseau.produits} horizon={horizon} />}
            {onglet === "Plan de production" && <OngletPlan horizon={horizon} />}
            {onglet === "Perturbations" && <OngletPerturbations reseau={reseau} horizon={horizon} />}
          </main>
        </>
      )}
      <footer className="pied">Chaque plan est une proposition : il est validé en réunion S&amp;OP avant l’ERP.</footer>
    </div>
  );
}
