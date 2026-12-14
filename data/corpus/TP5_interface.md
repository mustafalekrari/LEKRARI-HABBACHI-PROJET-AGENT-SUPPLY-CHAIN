# TP5 — interface Streamlit

L'interface (`ui/app.py`) est un client de l'API : elle n'importe ni le modèle ni
l'optimiseur. `ui/client.py` transforme les réponses HTTP en messages utilisables par la
page. L'adresse de l'API se règle par `SUPPLYCHAIN_API_URL` (par défaut
`http://127.0.0.1:8000`).

## Quatre onglets

1. **Agent** : une question libre, la réponse chiffrée de l'agent.
2. **Prévisions** : la courbe prévue d'un produit, avec un avertissement si ses ventes
   récentes sont trop variables.
3. **Plan de production** : coût, taux de service, utilisation, charge par usine et par
   semaine, plan téléchargeable en CSV.
4. **Perturbations** : grève, retard fournisseur ou pic de demande ; tableau des plans de
   repli, plan recommandé en vert, `A_ARBITRER` en orange.

## Réponses aux questions

1. **Pourquoi la page n'importe-t-elle pas le modèle ?** Le calcul (prévision, solveur)
   reste dans le service ; on peut changer de modèle ou de solveur sans toucher la page.
2. **Que montre-t-elle quand l'agent ne sait pas ?** Le texte `INDETERMINE` en encadré
   d'information, avec des exemples de questions qu'il comprend.
3. **Que voit l'utilisateur quand l'API tombe ?** « API injoignable », avec la commande
   pour la lancer ; la page s'arrête au lieu d'afficher des onglets vides.

## Lancement

```bash
uvicorn api.main:app --reload
streamlit run ui/app.py
```
