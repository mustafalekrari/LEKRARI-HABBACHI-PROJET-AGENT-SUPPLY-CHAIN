import { useState } from "react";

import { api, type ReponseAgent } from "../api";
import { EXEMPLES, INTENTIONS } from "../format";

type Echange = { question: string; reponse?: ReponseAgent; erreur?: string };

export default function OngletAgent() {
  const [question, setQuestion] = useState("");
  const [echanges, setEchanges] = useState<Echange[]>([]);
  const [enCours, setEnCours] = useState(false);

  async function demander(q: string) {
    if (!q.trim() || enCours) return;
    setEnCours(true);
    setQuestion("");
    const r = await api.demander(q);
    setEchanges((e) => [{ question: q, ...(r.ok ? { reponse: r.donnees } : { erreur: r.message }) }, ...e]);
    setEnCours(false);
  }

  return (
    <section className="carte">
      <form
        className="question"
        onSubmit={(e) => {
          e.preventDefault();
          demander(question);
        }}
      >
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Le fournisseur du groupe S a 2 semaines de retard, que faire ?"
          aria-label="Question au planificateur virtuel"
          maxLength={500}
        />
        <button className="principal" disabled={enCours || !question.trim()}>
          {enCours ? "L’agent calcule…" : "Demander"}
        </button>
      </form>
      <div className="exemples">
        {EXEMPLES.map((ex) => (
          <button key={ex} className="puce" onClick={() => demander(ex)} disabled={enCours}>
            {ex}
          </button>
        ))}
      </div>

      {echanges.length === 0 && (
        <p className="discret">
          L’agent comprend la question, appelle le modèle de prévision ou le solveur, puis explique leurs chiffres. Il
          répond « je ne sais pas » hors de son périmètre.
        </p>
      )}
      {echanges.map((e, i) => (
        <article key={i} className="echange">
          <p className="q">{e.question}</p>
          {e.erreur && <div className="alerte erreur">{e.erreur}</div>}
          {e.reponse && (
            <div className={`r ${e.reponse.intention === "INDETERMINE" ? "indetermine" : ""}`}>
              <span className="etiquette">{INTENTIONS[e.reponse.intention] ?? e.reponse.intention}</span>
              {e.reponse.texte.split("\n").map((ligne, j) => (
                <p key={j}>{ligne}</p>
              ))}
              {e.reponse.intention === "documentation" && (
                <div className="citations">
                  <p className="discret">Réponse tirée de la documentation (RAG local), citations vérifiées par le code :</p>
                  {(e.reponse.donnees.citations ?? []).map((c, j) => (
                    <blockquote key={j}>
                      {c.extrait}
                      <cite>
                        {c.source}, {c.section}
                      </cite>
                    </blockquote>
                  ))}
                </div>
              )}
            </div>
          )}
        </article>
      ))}
    </section>
  );
}
