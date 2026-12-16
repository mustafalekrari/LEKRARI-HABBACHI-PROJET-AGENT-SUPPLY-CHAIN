# Démarche à suivre pour le test

Ce dépôt se vérifie de deux façons, qui contrôlent les mêmes choses : `scripts/check_setup.py` parle aux humains (lignes OK, ATTENTION, ERREUR) et `pytest` parle à la machine (170 tests Python et 6 tests vitest, repris par la CI ; les 15 tests du RAG ne tournent que si `bash lancer.sh --rag` a été fait).

Les tests tournent **hors ligne** : ils fabriquent le réseau de démonstration (`src/make_demo.py`) et l'entraînent dans un dossier temporaire, sans jamais toucher `data/` ni `models/`. Deux tests utilisent en plus les données réelles, s'ils les trouvent.

## En une commande

```bash
bash lancer.sh --verifier
```

installe tout, télécharge les données, entraîne, évalue l'agent, puis lance pytest avec la couverture, ruff et mypy. Les étapes ci-dessous détaillent la même démarche.

## Étape 1. Installer l'environnement

```bash
bash scripts/setup.sh                                          # Linux, macOS, Git Bash
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1     # Windows
pip install -r requirements-dev.txt
```

## Étape 2. Télécharger les données réelles et entraîner

```bash
python src/download_data.py
python src/train.py
python src/evaluate.py
```

Résultat attendu : `WAPE test (4 dernières semaines) : 0.201 (seuil 0.25, naïf 0.248)` puis `Intentions comprises : 18/18 (100%)`.

## Étape 3. Lire le diagnostic

```bash
python scripts/check_setup.py
```

Objectif : `0 erreur(s), 0 avertissement(s)`. Les blocs Données et modèle passent à OK après l'étape 2.

## Étape 4. Tester par partie

| Commande | Attendu | Ce qui est vérifié |
| --- | --- | --- |
| `pytest tests/test_cadrage.py -q` | 12 passed | fiches de cadrage remplies, une approche cochée |
| `pytest tests/test_environment.py -q` | 31 passed | Python, paquets, solveur CBC, structure, `.gitignore` |
| `pytest tests/test_git_history.py -q` | 3 passed | deux auteurs de commits, `.venv/` jamais commité |
| `pytest tests/test_donnees.py -q` | 9 passed | format SupplyGraph, semaines complètes, colonne dupliquée, périmètre 3 usines |
| `pytest tests/test_model.py -q` | 15 passed | WAPE, absence de fuite du futur, découpage, métriques |
| `pytest tests/test_optimiseur.py -q` | 15 passed | capacités, bilan de stock, perturbations, `A_ARBITRER` |
| `pytest tests/test_agent.py -q` | 22 passed | compréhension, abstention, garde-fou LLM, jeu d'or |
| `pytest tests/test_api.py tests/test_integration.py -q` | 35 passed | contrat, 422, 503, 500, démarrage réel |
| `pytest tests/test_interface.py -q` | 5 passed | page React servie par l'API, routes appelées par la page |
| `cd frontend && npm test` | 6 passed | vitest : mise en forme, plans de repli, messages d'erreur |
| `pytest tests/test_packaging.py -q` | 10 passed | paquet, commande `supplychain` |
| `pytest tests/test_rag_integration.py -q` | 12 passed | routeur `/v1/rag`, relais agent → RAG (faux pipeline) |
| `pytest tests/test_rag.py -q` | 15 passed (sinon ignorés) | kit du TP7 : vrai index, vrai modèle d'embedding, faux LLM |

## Étape 5. Tout lancer, comme la CI

```bash
pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
```

Résultat attendu : **169 passed, 1 skipped** sans le RAG installé, **184 passed** avec, couverture de l'API 100 %, ruff et mypy muets. Poussez, puis ouvrez l'onglet Actions sur GitHub : `.github/workflows/ci.yml` télécharge les données réelles, entraîne, évalue l'agent, rejoue les tests et installe la roue hors du dépôt.

## Étape 6. Refaire le test sur un clone frais

```bash
cd /tmp
git clone https://github.com/<organisation>/supplychain-agent.git verif
cd verif
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python src/download_data.py && python src/train.py
pytest -q
```

## Lire un échec

| Message | Cause | Correction |
| --- | --- | --- |
| `test_virtualenv_active` échoue | pytest lancé hors du venv | activer le venv |
| `solveur CBC absent` | PuLP mal installé | `pip install --force-reinstall pulp==2.9.*` |
| `données introuvables dans data/supplygraph` | étape 2 non faite | `python src/download_data.py` |
| `modèle introuvable` ou HTTP 503 | modèle non entraîné | `python src/train.py` |
| `WAPE … supérieure au seuil` | données modifiées | relire `models/metrics.json` |
| `1 auteur(s) de commits, 2 attendus` | un seul membre a commité | l'autre membre pousse un commit |
