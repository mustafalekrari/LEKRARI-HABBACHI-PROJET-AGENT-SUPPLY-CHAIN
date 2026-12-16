# Journal des versions

Le numéro de version suit les TP : 0.N.0 à la fin du TP N. Chaque version publiée porte une étiquette Git `v0.N.0`.

## 0.9.0 : périmètre de 3 usines

- Le projet travaille par défaut sur un périmètre réduit de SupplyGraph : 3 usines réelles (1921, 1922, 2111) et les 10 produits qu'elles fabriquent le plus. `SUPPLYCHAIN_PERIMETRE=complet` reprend les 40 produits et 25 usines.
- Mesures refaites : WAPE de test 0,201 (naïf 0,248) ; plan de référence 612 062 ; une grève à 2111, seule usine de 7 produits, mène à A_ARBITRER.
- Jeu d'or, exemples de l'interface, documentation, comptes rendus et présentation mis à jour.

## 0.8.0 : l'interface React

- L'interface Streamlit est remplacée par une page React (Vite, TypeScript, Recharts) dans `frontend/`, aux mêmes quatre onglets.
- La page construite (`ui/web/`) est versionnée et servie par FastAPI à la racine : une seule adresse, http://127.0.0.1:8000, et Node n'est pas nécessaire pour lancer le projet. Les routes de l'API restent prioritaires.
- `lancer.py` ouvre l'interface sur le port de l'API ; `supplychain ui` lance l'API et ouvre le navigateur ; Streamlit quitte les dépendances.
- Tests : vitest pour la logique d'affichage, `tests/test_interface.py` pour la page servie ; la CI construit la page et vérifie que `ui/web/` est à jour.

## 0.7.0 (TP7) : le RAG local

- Kit du TP7 intégré : client LLM (`llm/`), RAG (`rag/` : découpage, ChromaDB, recherche, génération JSON validée, vérification des citations, évaluation), scripts T1 à T5, document piégé, `verif_tp7.py`, `outils_tp7.ps1`.
- Adapté au projet : la documentation du projet entre dans le corpus (`scripts/preparer_corpus.py`), jeu d'évaluation du projet (`--projet`), prompt élargi, fonctions `outils_tp7.sh` pour macOS et Linux.
- Le routeur `/v1/rag` est branché dans `api/main.py` ; l'agent passe la main au RAG pour les questions de méthode (intention `documentation`, citations affichées dans la page).
- `bash lancer.sh --rag` installe et prépare tout ; `scripts/tp7_mesures.sh` rejoue T0 à T8. Sans RAG installé, l'API démarre et `/v1/rag` répond 503 ; `tests/test_rag.py` est ignoré, `tests/test_rag_integration.py` teste le branchement partout.

## 0.6.0 (TP6) : le paquet

- Le dépôt est un paquet `supplychain-agent` qui installe seul ses dépendances (FastAPI, uvicorn, Pydantic, pandas, scikit-learn 1.5, joblib, PuLP avec CBC) et fournit la commande `supplychain` (`--version`, `demander`, `prevoir`, `plan`, `scenario`, `serve`, `ui`).
- Le modèle et les données ne sont pas dans la roue : `SUPPLYCHAIN_MODELE` et `SUPPLYCHAIN_DONNEES` indiquent où ils sont. La version est écrite à un seul endroit, `supplychain_app/__init__.py`.
- CI : une étape construit la roue, l'installe dans un environnement neuf et pose une question à l'agent.

## 0.5.0 (TP5) : l'interface

- Page Streamlit à quatre onglets (agent, prévisions, plan, perturbations) ; le client HTTP traduit chaque réponse de l'API, y compris les refus et les pannes.

## 0.4.0 (TP4) : tests et qualité

- Contrat d'entrée testé (y compris par Hypothesis), abstention `INDETERMINE` de l'agent hors périmètre, recommandation `A_ARBITRER` quand aucun plan n'atteint 95 % de service, jeu d'or de 18 questions, garde-fou sur les nombres du LLM, ruff, mypy, pre-commit, couverture de l'API ≥ 95 %.

## 0.3.0 (TP3) : optimiseur, scénarios et API

- Programme linéaire multi-usines (PuLP/CBC), indicateurs de service, trois perturbations et quatre plans de repli, agent outillé, API FastAPI (`/health`, `/reseau`, `/prevision`, `/plan`, `/scenario`, `/agent`).

## 0.2.0 (TP2) : données réelles et prévision

- Téléchargement de SupplyGraph, agrégation hebdomadaire, cinq prévisionnistes comparés sur un découpage temporel ; métriques versionnées, modèle non versionné.

## 0.1.0 (TP1) : le cadrage

- Environnement Python 3.11, structure du dépôt, fiches de cadrage, dépôt GitHub à deux auteurs.
