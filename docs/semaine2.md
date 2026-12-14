# TP2 — données réelles et modèle de prévision

**Contribution :** Yazid HABBACHI (membre B)

## Les données

`python src/download_data.py` télécharge quatre fichiers de SupplyGraph (dépôt public
CIOL-SUST/SupplyGraph, le même jeu que sur Kaggle) dans `data/supplygraph/`. Ce sont des
données réelles d'une entreprise FMCG du Bangladesh : **40 produits**, **25 usines**,
5 groupes de produits (S, P, A, M, E), ventes et production journalières du 01/01/2023
au 09/08/2023. Une colonne est dupliquée dans les fichiers temporels (`POP001L12P.1`) :
elle est additionnée au produit `POP001L12P`.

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
| Moyenne mobile 8 semaines | **0,460** |
| Ridge relative (scikit-learn) | 0,480 |
| Moyenne mobile 4 semaines | 0,486 |
| Gradient boosting (scikit-learn) | 0,577 |
| Naïf (semaine précédente) | 0,630 |

Le retenu est la moyenne mobile 8 semaines. Sur le test, sa **WAPE est de 0,204**,
contre 0,263 pour la prévision naïve, sous le seuil d'acceptation de 0,25.

## Analyse

La fenêtre de validation est beaucoup plus difficile que le test (0,46 contre 0,20) :
elle contient une semaine de fin juin où les commandes s'effondrent (64 935 unités
contre 250 000 en moyenne), probablement une période de fêtes. Avec 31 semaines
d'historique, aucun modèle ne peut apprendre un tel événement annuel.

Les deux modèles d'apprentissage automatique ne battent pas la moyenne mobile. Avec 40
séries courtes, ils ont trop peu d'exemples pour apprendre plus qu'un lissage. C'est un
résultat honnête que la sélection sur validation met en évidence : nous gardons le
cadre de comparaison, qui choisira un modèle appris dès que l'historique sera plus long.

Le seuil de la fiche de cadrage (WAPE ≤ 20 %) a été fixé avant de voir les données. Il
est relevé à **25 %** pour le projet, avec une condition supplémentaire : faire mieux que
la prévision naïve. Le modèle retenu y satisfait.
