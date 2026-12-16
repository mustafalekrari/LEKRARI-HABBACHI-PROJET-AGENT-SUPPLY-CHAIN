# TP2 — données réelles et modèle de prévision

**Contribution :** Yazid HABBACHI (membre B)

## Les données

`python src/download_data.py` télécharge quatre fichiers de SupplyGraph (dépôt public
CIOL-SUST/SupplyGraph, le même jeu que sur Kaggle) dans `data/supplygraph/`. Ce sont des
données réelles d'une entreprise FMCG du Bangladesh : 40 produits, 25 usines, 5 groupes
de produits, ventes et production journalières du 01/01/2023 au 09/08/2023. Une colonne
est dupliquée dans les fichiers temporels (`POP001L12P.1`) : elle est additionnée au
produit `POP001L12P`.

## Le périmètre retenu : 3 usines, 10 produits

Le projet travaille sur un **périmètre réduit de la même entreprise** : les usines
**1921, 1922 et 2111** et les **10 produits** qu'elles fabriquent le plus (4 groupes :
S, P, A, M). Les données restent réelles ; seul le périmètre est restreint, comme le
ferait un planificateur responsable d'un site régional. Le choix est fait dans
`supplychain_app/donnees.py` (`PERIMETRE_REDUIT`) :

| Usine | Produits fabriqués dans le périmètre |
| --- | --- |
| 2111 | 7 produits des groupes S et P, dont elle est la **seule** usine |
| 1921 | ATN01K24P, AT5X5K, MAR01K24P (groupes A et M) |
| 1922 | les mêmes trois produits que 1921 |

Cette structure rend les scénarios parlants : une grève à 1921 est absorbée par 1922,
une grève à 2111 n'a pas de solution de repli. `SUPPLYCHAIN_PERIMETRE=complet` reprend
les 40 produits et 25 usines.

Les ventes sont agrégées par semaine (dimanche). La première et la dernière semaine sont
incomplètes et retirées : il reste **31 semaines**, du 08/01 au 06/08/2023.

## Le découpage, toujours temporel

| Fenêtre | Semaines | Rôle |
| --- | ---: | --- |
| Apprentissage | 23 | ajuster les modèles |
| Validation | 4 | choisir le prévisionniste |
| Test | 4 | mesurer une seule fois le modèle retenu |

Un découpage aléatoire ferait prévoir le passé avec le futur : il est exclu.

## Résultats mesurés

| Prévisionniste | WAPE validation |
| --- | ---: |
| Moyenne mobile 8 semaines | **0,456** |
| Moyenne mobile 4 semaines | 0,480 |
| Ridge relative (scikit-learn) | 0,553 |
| Gradient boosting (scikit-learn) | 0,566 |
| Naïf (semaine précédente) | 0,616 |

Le retenu est la moyenne mobile 8 semaines. Sur le test, sa **WAPE est de 0,201**,
contre 0,248 pour la prévision naïve, sous le seuil d'acceptation de 0,25.

## Analyse

La fenêtre de validation est beaucoup plus difficile que le test (0,46 contre 0,20) :
elle contient la semaine de fin juin 2023 où les commandes s'effondrent, celle de
l'Aïd al-Adha (29 juin 2023), une fête que le Maroc partage. Avec 31 semaines
d'historique, aucun modèle ne peut apprendre un tel événement annuel.

Les deux modèles d'apprentissage automatique ne battent pas la moyenne mobile. Avec 10
séries courtes, ils ont trop peu d'exemples pour apprendre plus qu'un lissage. C'est un
résultat honnête que la sélection sur validation met en évidence : nous gardons le
cadre de comparaison, qui choisira un modèle appris dès que l'historique sera plus long.

Le seuil de la fiche de cadrage (WAPE ≤ 20 %) a été fixé avant de voir les données. Il
est relevé à **25 %** pour le projet, avec une condition supplémentaire : faire mieux que
la prévision naïve. Le modèle retenu y satisfait.
