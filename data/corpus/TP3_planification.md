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

## Résultats mesurés sur les données réelles (3 usines, 10 produits, horizon 4 semaines)

Plan de référence : coût **612 062**, taux de service **100 %**, utilisation des usines
**41,0 %**, toutes les capacités respectées.

| Perturbation (2 semaines) | Sans action | Plan recommandé |
| --- | --- | --- |
| Fournisseur principal du groupe S absent | 1 203 730, service 82,9 % | fournisseur secondaire : 629 812, service 100 % |
| Grève à l'usine 1921 | 612 300, service 100 % | attendre : 1922 fabrique les mêmes produits |
| Grève à l'usine 2111 | 1 313 578, service 79,7 % | **A_ARBITRER** : aucun repli n'atteint 95 % |
| Demande × 2 sur tous les produits | 1 117 476, service 98,3 % | heures supplémentaires : 1 034 313, service 100 % |

Les deux grèves montrent ce que l'agent apporte. À 1921, la redondance avec 1922 absorbe
l'arrêt pour 238 de plus. À 2111, seule usine de 7 produits, aucun plan de repli
(fournisseur secondaire, heures supplémentaires) ne suffit : l'agent ne force pas de
choix et rend la décision à la réunion S&OP, avec le meilleur taux atteignable (79,7 %).

## L'agent

`supplychain_app/agent.py` reconnaît l'intention (prévision, plan, scénario), extrait
l'usine, le groupe, le produit, la durée et l'intensité, appelle les outils et rédige
la réponse à partir de leurs chiffres. Hors périmètre, il répond `INDETERMINE`.

## L'API

`uvicorn api.main:app --reload` expose `/health`, `/reseau`, `/prevision`, `/plan`,
`/scenario` et `/agent`. Sans données ou sans modèle, toutes les routes répondent 503
avec la commande à lancer.
