# Journal des versions

Le numéro de version suit les TP : 0.N.0 à la fin du TP N. Chaque version publiée porte une étiquette Git `v0.N.0`.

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
