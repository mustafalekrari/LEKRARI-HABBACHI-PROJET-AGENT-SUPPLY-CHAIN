import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { api, type Prevision } from "../api";
import { formatNombre } from "../format";

export default function OngletPrevisions({ produits, horizon }: { produits: string[]; horizon: number }) {
  const [produit, setProduit] = useState("");
  const [prevision, setPrevision] = useState<Prevision | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);

  useEffect(() => {
    if (!produit && produits.length) setProduit(produits[0]);
  }, [produits, produit]);

  async function prevoir() {
    const r = await api.prevoir(produit, horizon);
    if (r.ok) {
      setPrevision(r.donnees);
      setErreur(null);
    } else setErreur(r.message);
  }

  const donnees = prevision?.previsions.map((v, i) => ({ semaine: `S+${i + 1}`, demande: Math.round(v) })) ?? [];

  return (
    <section className="carte">
      <div className="ligne-controles">
        <label>
          Produit
          <select value={produit} onChange={(e) => setProduit(e.target.value)}>
            {produits.map((p) => (
              <option key={p}>{p}</option>
            ))}
          </select>
        </label>
        <button className="principal" onClick={prevoir} disabled={!produit}>
          Prévoir sur {horizon} semaine{horizon > 1 ? "s" : ""}
        </button>
      </div>
      {erreur && <div className="alerte erreur">{erreur}</div>}
      {prevision && (
        <>
          <div className="graphique">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={donnees}>
                <CartesianGrid strokeDasharray="3 3" stroke="#DDD8CB" />
                <XAxis dataKey="semaine" />
                <YAxis tickFormatter={formatNombre} width={90} />
                <Tooltip formatter={(v) => [`${formatNombre(Number(v))} unités`, "Demande prévue"]} />
                <Bar dataKey="demande" fill="#0E7C66" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="discret">
            Méthode : {prevision.methode} · variabilité récente {prevision.variabilite ?? "n.d."}
          </p>
          {prevision.incertain && (
            <div className="alerte attention">Ventes récentes très variables : prévision à confirmer avec le commercial.</div>
          )}
        </>
      )}
    </section>
  );
}
