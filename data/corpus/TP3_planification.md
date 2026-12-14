# TP3 — optimiseur, scénarios et API

**Contribution :** Mustapha LEKRARI (membre A)

## Le programme linéaire

`supplychain_app/optimiseur.py` décide, pour chaque semaine de l'horizon, combien chaque
usine produit de chaque produit, les stocks, les retards (backlog) et les achats de
matière. Il minimise production + stockage + pénalité de retard + surcoûts de repli, sous
quatre familles de contraintes : bilan de stock, capacité des usines, usines autorisées
par produit (réelles, SupplyGraph) et approvisionnement par groupe de produits. Le
solveur est CBC, livré avec PuLP.

## Les hypothèses, regroupées dans `Parametres`

SupplyGraph ne publie ni coûts, ni fournisseurs, ni capacités. Ils sont déduits ainsi :

| Donnée | Hypothèse |
| --- | --- |
| Capacité d'une usine | 110 % du 3e quartile de sa charge hebdomadaire observée (la production d'un produit est répartie également entre ses usines) |
| Fournisseur principal | un par groupe, 110 % du besoin hebdomadaire maximal |
| Fournisseur secondaire | 40 % de la capacité du principal, surcoût de 0,15 par unité |
| Heures supplémentaires | +20 % de capacité, surcoût de 0,30 par unité |
| Coût de production | entre 1,00 et 1,30 par unité selon l'usine |
| Stockage, retard | 0,02 et 5,00 par unité et par semaine |
| Stock initial | une semaine de demande moyenne |

## Résultats mesurés sur les données réelles (horizon 4 semaines)

Plan de référence : coût **678 037**, taux de service **100 %**, utilisation des usines
**43,0 %**, toutes les capacités respectées.

| Perturbation | Sans action | Plan recommandé |
| --- | --- | --- |
| Fournisseur principal du groupe S absent 2 semaines | 1 323 128, service 84,6 % | fournisseur secondaire : 697 128, service 100 % |
| Grève à l'usine 1915 (la plus chargée) 2 semaines | 679 036, service 100 % | attendre : la production bascule vers les autres usines |
| Demande × 2 sur tous les produits 2 semaines | 1 264 081, service 98,7 % | heures supplémentaires : 1 178 511, service 100 % |

La grève est absorbée parce que la plupart des produits sont autorisés dans 7 à 13
usines : la redondance du réseau réel coûte 999 de plus, sans perte de service.

## L'agent

`supplychain_app/agent.py` reconnaît l'intention (prévision, plan, scénario), extrait
l'usine, le groupe, le produit, la durée et l'intensité, appelle les outils et rédige
la réponse à partir de leurs chiffres. Hors périmètre, il répond `INDETERMINE`.

## L'API

`uvicorn api.main:app --reload` expose `/health`, `/reseau`, `/prevision`, `/plan`,
`/scenario` et `/agent`. Sans données ou sans modèle, toutes les routes répondent 503
avec la commande à lancer.
