import { useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { api, type Plan } from "../api";
import { chargeParUsine, formatNombre, formatPct, versCsv } from "../format";

export default function OngletPlan({ horizon }: { horizon: number }) {
  const [plan, setPlan] = useState<Plan | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [enCours, setEnCours] = useState(false);

  async function calculer() {
    setEnCours(true);
    const r = await api.planifier(horizon);
    if (r.ok) {
      setPlan(r.donnees);
      setErreur(null);
    } else setErreur(r.message);
    setEnCours(false);
  }

  function telecharger() {
    if (!plan) return;
    const lien = document.createElement("a");
    lien.href = URL.createObjectURL(new Blob([versCsv(plan.production)], { type: "text/csv" }));
    lien.download = "plan.csv";
    lien.click();
  }

  const ind = plan?.indicateurs;
  return (
    <section className="carte">
      <div className="ligne-controles">
        <button className="principal" onClick={calculer} disabled={enCours}>
          {enCours ? "Résolution du programme linéaire…" : `Calculer le plan sur ${horizon} semaine${horizon > 1 ? "s" : ""}`}
        </button>
        {plan && (
          <button className="secondaire" onClick={telecharger}>
            Télécharger le plan (CSV)
          </button>
        )}
      </div>
      {erreur && <div className="alerte erreur">{erreur}</div>}
      {ind && plan && (
        <>
          <div className="indicateurs">
            <div className="indicateur"><span>{formatNombre(ind.cout_total)}</span>Coût total</div>
            <div className="indicateur"><span>{formatPct(ind.taux_service)}</span>Taux de service</div>
            <div className="indicateur"><span>{formatPct(ind.utilisation_usines)}</span>Utilisation des usines</div>
            <div className="indicateur"><span>{ind.usine_la_plus_chargee}</span>Usine la plus chargée (en % de sa capacité)</div>
          </div>
          <h3>Production par usine (les 12 plus chargées)</h3>
          <div className="graphique">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chargeParUsine(plan.production)}>
                <CartesianGrid strokeDasharray="3 3" stroke="#DDD8CB" />
                <XAxis dataKey="usine" />
                <YAxis tickFormatter={formatNombre} width={90} />
                <Tooltip formatter={(v) => [`${formatNombre(Number(v))} unités`, "Production"]} />
                <Bar dataKey="quantite" fill="#14213D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <h3>Lignes du plan (les 20 plus importantes sur {plan.production.length})</h3>
          <table>
            <thead><tr><th>Produit</th><th>Usine</th><th>Semaine</th><th className="nb">Quantité</th></tr></thead>
            <tbody>
              {plan.production.slice(0, 20).map((l, i) => (
                <tr key={i}><td>{l.produit}</td><td>{l.usine}</td><td>{l.semaine}</td><td className="nb">{formatNombre(l.quantite)}</td></tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </section>
  );
}
