"""Interface Streamlit : client de l'API de planification, jamais du modèle directement."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ui import client  # noqa: E402

st.set_page_config(page_title="Agent de planification supply chain", layout="wide")
st.title("Agent de planification de la chaîne d'approvisionnement")

session = client.creer_session()
etat = client.sante(session)
if not etat.ok:
    st.error(etat.message)
    st.stop()
st.caption(f"API prête : {etat.message}")
reseau = client.reseau(session).donnees
horizon = st.sidebar.slider("Horizon (semaines)", 1, 12, 4)
st.sidebar.info("Chaque plan est une proposition : il est validé en réunion S&OP avant l'ERP.")

onglet_agent, onglet_prev, onglet_plan, onglet_scen = st.tabs(
    ["Agent", "Prévisions", "Plan de production", "Perturbations"]
)

with onglet_agent:
    question = st.text_input(
        "Question au planificateur virtuel",
        placeholder="Le fournisseur du groupe S a 2 semaines de retard, que faire ?",
    )
    if st.button("Demander", type="primary") and question:
        with st.spinner("L'agent appelle ses outils…"):
            r = client.demander(session, question)
        if r.ok:
            if r.donnees["intention"] == "INDETERMINE":
                st.info(r.donnees["texte"])
            else:
                st.markdown(r.donnees["texte"].replace("\n", "  \n"))
                if r.donnees["intention"] == "documentation":
                    st.caption("Réponse tirée de la documentation (RAG local), citations vérifiées par le code :")
                    for c in r.donnees["donnees"].get("citations", []):
                        st.markdown(f"> {c['extrait']}  \n— *{c['source']}, {c['section']}*")
                elif r.donnees.get("reformule_par_llm"):
                    st.caption("Texte reformulé par le LLM, chiffres vérifiés contre les outils.")
        else:
            st.error(r.message)

with onglet_prev:
    produit = st.selectbox("Produit", reseau.get("produits", []))
    if st.button("Prévoir") and produit:
        r = client.prevoir(session, produit, horizon)
        if r.ok:
            valeurs = r.donnees["previsions"]
            st.line_chart(pd.DataFrame({"demande prévue": valeurs}, index=[f"S+{i + 1}" for i in range(len(valeurs))]))
            st.caption(f"Méthode : {r.donnees['methode']} · variabilité récente {r.donnees['variabilite']}")
            if r.donnees["incertain"]:
                st.warning("Ventes récentes très variables : prévision à confirmer avec le commercial.")
        else:
            st.error(r.message)

with onglet_plan:
    if st.button("Calculer le plan"):
        with st.spinner("Résolution du programme linéaire…"):
            r = client.planifier(session, horizon)
        if r.ok:
            ind = r.donnees["indicateurs"]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Coût total", f"{ind['cout_total']:,.0f}".replace(",", " "))
            c2.metric("Taux de service", f"{ind['taux_service']:.1%}")
            c3.metric("Utilisation usines", f"{ind['utilisation_usines']:.1%}")
            c4.metric("Usine la plus chargée", ind["usine_la_plus_chargee"])
            production = pd.DataFrame(r.donnees["production"])
            if not production.empty:
                st.bar_chart(production.pivot_table(index="usine", columns="semaine", values="quantite", aggfunc="sum"))
                st.dataframe(production, use_container_width=True)
                st.download_button("Télécharger le plan", production.to_csv(index=False), "plan.csv", "text/csv")
        else:
            st.error(r.message)

with onglet_scen:
    types = {"Retard fournisseur": "retard_fournisseur", "Grève d'usine": "greve", "Pic de demande": "pic_demande"}
    choix = st.radio("Perturbation", list(types), horizontal=True)
    type_ = types[choix]
    if type_ == "greve":
        cible = st.selectbox("Usine", reseau.get("usines", []))
        intensite = st.slider("Part de capacité perdue", 0.1, 1.0, 1.0)
    elif type_ == "retard_fournisseur":
        cible = st.selectbox("Groupe de produits", ["tous", *reseau.get("groupes", [])])
        intensite = st.slider("Part des livraisons perdues", 0.1, 1.0, 1.0)
    else:
        cible = st.selectbox("Groupe de produits", ["tous", *reseau.get("groupes", [])])
        intensite = st.slider("Facteur de demande", 1.05, 3.0, 1.3)
    duree = st.slider("Durée (semaines)", 1, horizon, min(2, horizon))
    if st.button("Simuler et comparer les plans de repli"):
        with st.spinner("Quatre plans de repli à optimiser…"):
            r = client.simuler(session, type_, cible, duree, intensite, horizon)
        if r.ok:
            st.subheader(r.donnees["description"])
            st.dataframe(pd.DataFrame(client.tableau_plans(r)), use_container_width=True)
            recommandation = client.NOMS_PLANS.get(r.donnees["recommandation"], r.donnees["recommandation"])
            if r.donnees["recommandation"] == "A_ARBITRER":
                st.warning(f"{recommandation} : {r.donnees['justification']}")
            else:
                st.success(f"Recommandation : {recommandation}, {r.donnees['justification']}")
        else:
            st.error(r.message)

session.close()
