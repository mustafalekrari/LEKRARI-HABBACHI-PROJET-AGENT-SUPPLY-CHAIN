# Semaine 6 : le paquet, notes du binôme

## 1. Pourquoi ni le modèle ni les données ne sont-ils dans la roue ? Comment le paquet les trouve-t-il ?

Le modèle (`models/prevision.joblib`) et les données (`data/supplygraph/`) sont
régénérables par `python src/download_data.py` et `python src/train.py`. Les mettre dans
la roue mélangerait le code et les données, et le modèle ne se relit qu'avec la version
de scikit-learn qui l'a produit. `[tool.setuptools] packages` limite donc la roue à
`supplychain_app`, `api` et `ui`. Le paquet les trouve par `SUPPLYCHAIN_MODELE` et
`SUPPLYCHAIN_DONNEES`, et retombe sinon sur `models/` et `data/supplygraph/`.

## 2. Pourquoi l'API et la commande passent-elles par le même raccord ?

`supplychain demander` appelle `api.model.load_service()`, comme l'API au démarrage. Une
question posée en ligne de commande donne donc exactement la réponse de `/agent` : mêmes
données, même modèle, mêmes garde-fous. `tests/test_packaging.py` vérifie aussi
qu'aucun fichier de `api/` ne modifie `sys.path`.

## 3. Qu'a-t-il fallu fournir à la roue installée hors du dépôt, et pourquoi PuLP ?

Deux variables : `SUPPLYCHAIN_MODELE` et `SUPPLYCHAIN_DONNEES`. pip installe seul les
dépendances déclarées, dont PuLP, dont la roue contient le solveur CBC : aucun logiciel
à installer à part. scikit-learn est épinglé en `>=1.5,<1.6` pour relire le modèle
sauvegardé avec joblib.
