import { useEffect, useState } from "react";

import { api, type Reseau, type Scenario, type TypePerturbation } from "../api";
import { formatNombre, formatPct, lignesPlans, NOMS_PLANS } from "../format";

const TYPES: { valeur: TypePerturbation; libelle: string }[] = [
  { valeur: "retard_fournisseur", libelle: "Retard fournisseur" },
  { valeur: "greve", libelle: "Grève d’usine" },
  { valeur: "pic_demande", libelle: "Pic de demande" },
];

export default function OngletPerturbations({ reseau, horizon }: { reseau: Reseau; horizon: number }) {
  const [type, setType] = useState<TypePerturbation>("retard_fournisseur");
  const [cible, setCible] = useState("tous");
  const [intensite, setIntensite] = useState(1);
  const [duree, setDuree] = useState(2);
  const [scenario, setScenario] = useState<Scenario | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [enCours, setEnCours] = useState(false);

  useEffect(() => {
    setCible(type === "greve" ? (reseau.usines[0] ?? "") : "tous");
    setIntensite(type === "pic_demande" ? 1.3 : 1);
  }, [type, reseau.usines]);
  useEffect(() => setDuree((d) => Math.min(d, horizon)), [horizon]);

  const cibles = type === "greve" ? reseau.usines : ["tous", ...reseau.groupes];

  async function simuler() {
    setEnCours(true);
    const r = await api.simuler(type, cible, duree, intensite, horizon);
    if (r.ok) {
      setScenario(r.donnees);
      setErreur(null);
    } else setErreur(r.message);
    setEnCours(false);
  }

  return (
    <section className="carte">
      <div className="choix-type" role="radiogroup">
        {TYPES.map((t) => (
          <button key={t.valeur} role="radio" aria-checked={t.valeur === type} className={t.valeur === type ? "puce active" : "puce"} onClick={() => setType(t.valeur)}>
            {t.libelle}
          </button>
        ))}
      </div>
      <div className="ligne-controles">
        <label>
          {type === "greve" ? "Usine" : "Groupe de produits"}
          <select value={cible} onChange={(e) => setCible(e.target.value)}>
            {cibles.map((c) => <option key={c}>{c}</option>)}
          </select>
        </label>
        <label>
          {type === "pic_demande" ? `Facteur de demande : × ${intensite.toFixed(2)}` : `Part perdue : ${Math.round(intensite * 100)} %`}
          <input
            type="range"
            min={type === "pic_demande" ? 1.05 : 0.1}
            max={type === "pic_demande" ? 3 : 1}
            step={0.05}
            value={intensite}
            onChange={(e) => setIntensite(Number(e.target.value))}
          />
        </label>
        <label>
          Durée : {duree} semaine{duree > 1 ? "s" : ""}
          <input type="range" min={1} max={horizon} value={duree} onChange={(e) => setDuree(Number(e.target.value))} />
        </label>
        <button className="principal" onClick={simuler} disabled={enCours || !cible}>
          {enCours ? "Quatre plans à optimiser…" : "Simuler et comparer"}
        </button>
      </div>
      {erreur && <div className="alerte erreur">{erreur}</div>}
      {scenario && (
        <>
          <h3>{scenario.description}</h3>
          <table>
            <thead>
              <tr><th>Plan</th><th className="nb">Coût</th><th className="nb">Service</th><th className="nb">Retard fin</th><th className="nb">Achats secondaire</th><th className="nb">Heures sup.</th></tr>
            </thead>
            <tbody>
              {lignesPlans(scenario).map((l) => (
                <tr key={l.cle} className={l.recommande ? "recommande" : l.cle === "reference" ? "reference" : ""}>
                  <td>{l.plan}{l.recommande && " · recommandé"}</td>
                  <td className="nb">{formatNombre(l.indicateurs.cout_total)}</td>
                  <td className="nb">{formatPct(l.indicateurs.taux_service)}</td>
                  <td className="nb">{formatNombre(l.indicateurs.unites_en_retard_fin)}</td>
                  <td className="nb">{formatNombre(l.indicateurs.achats_secondaire)}</td>
                  <td className="nb">{formatNombre(l.indicateurs.heures_sup)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {scenario.recommandation === "A_ARBITRER" ? (
            <div className="alerte attention">{NOMS_PLANS.A_ARBITRER} : {scenario.justification}</div>
          ) : (
            <div className="alerte succes">
              Recommandation : {NOMS_PLANS[scenario.recommandation] ?? scenario.recommandation}, {scenario.justification}
            </div>
          )}
        </>
      )}
    </section>
  );
}
