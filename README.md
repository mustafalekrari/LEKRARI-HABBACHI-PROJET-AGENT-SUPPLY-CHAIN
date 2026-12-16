# supplychain-agent : dépôt du binôme

Projet du cours *Développement et déploiement d'applications intelligentes*, sujet n°30 :
**agent de planification de la chaîne d'approvisionnement** (niveau très avancé).

L'agent relie les prévisions de vente, les capacités des usines, les stocks et les
approvisionnements pour construire un plan de production multi-usines cohérent. Il simule
des perturbations (retard fournisseur, grève, pic de demande), chiffre des plans de repli
et explique les compromis entre coût, niveau de service et risque. Le plan reste une
proposition, validée par un planificateur en réunion S&OP.

## Lancer le projet en une commande

Sur un ordinateur neuf, une seule ligne télécharge le dépôt et lance tout (Python 3.11
installé automatiquement s'il manque, dépendances, données réelles, modèle, API, interface) :

**macOS / Linux** (Terminal) :

```bash
curl -fsSL https://raw.githubusercontent.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN/main/demarrer.sh | bash
```

**Windows** (PowerShell) :

```powershell
irm https://raw.githubusercontent.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN/main/demarrer.ps1 | iex
```

Au bout de quelques minutes la première fois (quelques secondes ensuite), l'interface
s'ouvre dans le navigateur sur http://127.0.0.1:8000 (interface React) ; la documentation de
l'API est sur http://127.0.0.1:8000/docs. Ctrl+C arrête tout. Seul prérequis : une connexion Internet.

| Pour… | macOS / Linux | Windows |
| --- | --- | --- |
| Vérifier (tests, ruff, mypy) au lieu de lancer | `curl -fsSL …/demarrer.sh \| bash -s -- --verifier` | `$env:SUPPLYCHAIN_OPTIONS="--verifier"` puis la ligne ci-dessus |
| Ajouter le RAG local du TP7 | `curl -fsSL …/demarrer.sh \| bash -s -- --rag` | `$env:SUPPLYCHAIN_OPTIONS="--rag"` puis la ligne ci-dessus |
| Relancer depuis un dépôt déjà cloné | `bash lancer.sh` | `powershell -ExecutionPolicy Bypass -File lancer.ps1` |

Le dépôt est placé dans `~/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN`. Le RAG du TP7
demande en plus Ollama (https://ollama.com/download) et environ 4 Go de téléchargements.

## Livrables

| Livrable | Fichier |
| --- | --- |
| Fiche de cadrage du sujet n°30 | `docs/cadrage/cas4-agent-supply-chain.md` |
| Compte rendu du TP1 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari.pdf` |
| Compte rendu des TP2 et TP3 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp2_et_3.pdf` |
| Comptes rendus des TP4, TP5, TP6 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp4.pdf`, `_tp5.pdf`, `_tp6.pdf` |
| Journal de bord des TP1 à TP7 | `docs/journal-tp1-tp6.md` (captures dans `docs/captures/`) |
| Rapport du TP7 (RAG local) | `docs/RAPPORT_TP7.md`, sorties dans `docs/tp7-sorties/` |
| Notes de chaque TP | `docs/semaine2.md` à `docs/semaine7.md` |
| Sources LaTeX des comptes rendus | `docs/comptes-rendus/` (`bash docs/comptes-rendus/compiler.sh`) |

## Données réelles

Le projet tourne sur **SupplyGraph** (Wasi, Islam et Akib, AAAI 2024) : données réelles de
planification de production d'une grande entreprise FMCG du Bangladesh (40 produits,
25 usines, ventes et production journalières du 01/01/2023 au 09/08/2023). Le jeu est public sur [GitHub](https://github.com/CIOL-SUST/SupplyGraph) et sur
[Kaggle](https://www.kaggle.com/datasets/azminetoushikwasi/supplygraph-supply-chain-planning-using-gnns).

Le projet en retient un **périmètre réduit de la même entreprise : 3 usines (1921, 1922,
2111) et les 10 produits qu'elles fabriquent le plus**. L'usine 2111 est la seule à
fabriquer 7 de ces produits, tandis que 1921 et 1922 se partagent les 3 autres : une
grève n'a donc pas le même effet selon l'usine touchée. `SUPPLYCHAIN_PERIMETRE=complet`
reprend tout le réseau.

Ce que SupplyGraph ne publie pas (coûts, fournisseurs, capacités nominales) est déduit de
l'historique par des hypothèses explicites, regroupées dans `supplychain_app/optimiseur.py`
(`Parametres`) : voir `docs/semaine3.md`.

## Installation manuelle (si besoin)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Vérifier son installation

```bash
python scripts/check_setup.py    # diagnostic lisible : versions, dossiers, Git, données
pytest -q                        # mêmes vérifications sous forme de tests
```

La démarche complète de test, étape par étape, est dans `TESTS.md`.

## Structure

```text
supplychain-agent/
├── README.md
├── demarrer.sh / demarrer.ps1          # une ligne sur un ordinateur neuf (télécharge et lance)
├── lancer.sh / lancer.ps1 / lancer.py   # lancement depuis le dépôt cloné
├── compte_rendu_*.pdf # comptes rendus des TP1 à TP6
├── TESTS.md           # démarche à suivre pour le test
├── CHANGELOG.md       # une version par TP
├── requirements.txt
├── pyproject.toml     # paquet installable (TP6), ruff, mypy
├── data/              # SupplyGraph (hors Git), jeu d'or, corpus et jeux d'évaluation du RAG
├── models/            # modèle entraîné (jamais dans Git), métriques versionnées
├── src/               # téléchargement, réseau de démonstration, entraînement, évaluation
├── supplychain_app/   # le paquet : données, prévision, optimiseur, scénarios, agent, CLI
├── llm/, rag/         # TP7 : client LLM local et RAG (découpage, index, recherche, génération)
├── pieges/            # TP7 : document piégé pour l'exercice d'injection
├── api/               # API FastAPI
├── frontend/          # sources de l'interface React (Vite, TypeScript, Recharts, vitest)
├── ui/web/            # la page React construite, servie par l'API (versionnée : pas besoin de Node)
├── tests/             # pytest (environnement, données, modèle, optimiseur, agent, API, interface)
├── scripts/           # utilitaires (check_setup, nouveau cas de cadrage)
└── docs/              # cadrage, journal, captures, notes et sources des comptes rendus
```

## Pipeline

```text
SupplyGraph ─► donnees.py ─► prevision.py ─► optimiseur.py (PuLP/CBC) ─► scenarios.py
 (réel)        (hebdo)       (WAPE ≤ 25 %)    plan multi-usines          perturbations
                                                                          + plans de repli
                                      agent.py ◄──────────────────────────────┘
                          (comprend la question, appelle les outils, explique les chiffres)
                                          │
                                 api/ (FastAPI) ─► interface React (frontend/ → ui/web/)
```

## TP2 : données et modèle de prévision

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```bash
python src/download_data.py      # données réelles SupplyGraph → data/supplygraph/
python src/train.py              # compare 5 prévisionnistes, garde le meilleur
python src/evaluate.py           # l'agent face au jeu d'or des questions
```

Hors ligne, `python src/train.py --demo` entraîne sur un petit réseau de démonstration
au même format. Les données et le modèle sont régénérables et restent hors de Git ;
seul `models/metrics.json` est versionné.

## TP3 : l'optimiseur, les scénarios et l'API

```bash
uvicorn api.main:app --reload
```

L'API expose `/health`, `/reseau`, `/prevision`, `/plan`, `/scenario`, `/agent` et la
documentation `/docs`. Exemple :

```bash
curl -X POST localhost:8000/agent -H "Content-Type: application/json" \
     -d '{"question": "Le fournisseur du groupe S a 2 semaines de retard, que faire ?"}'
```

## TP4 et TP5 : qualité et interface

```bash
pip install -r requirements-dev.txt
python -m pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
pre-commit install
```

## L'interface React (0.8.0)

L'interface Streamlit du TP5 a été remplacée par une page **React** (Vite, TypeScript,
Recharts), aux mêmes quatre onglets : Agent, Prévisions, Plan de production, Perturbations.
La page construite (`ui/web/`) est versionnée et servie par l'API elle-même : un seul
processus, une seule adresse (http://127.0.0.1:8000), et aucun besoin de Node pour la lancer.

```bash
uvicorn api.main:app        # API + interface sur http://127.0.0.1:8000
```

Pour modifier l'interface (Node 22) :

```bash
cd frontend
npm ci
npm run dev                 # http://localhost:5173, appels relayés vers l'API sur le port 8000
npm test                    # vitest : mise en forme, plans de repli, erreurs HTTP
npm run build               # réécrit ui/web/ : à commiter
```

## TP6 : le paquet

```bash
pip install -e .
supplychain --version
supplychain demander "Grève à l'usine 2111 pendant 2 semaines"
supplychain scenario retard_fournisseur --cible S --duree 2
supplychain serve
```

Installé hors du dépôt, le paquet trouve le modèle et les données par les variables
`SUPPLYCHAIN_MODELE` et `SUPPLYCHAIN_DONNEES`.

## TP7 : RAG local

```bash
bash lancer.sh --rag             # installe, indexe, lance l'API avec /v1/rag et l'interface
bash scripts/tp7_mesures.sh      # rejoue les contrôles T0 à T8, sorties dans docs/tp7-sorties/
source outils_tp7.sh && ask_rag "Comment la capacité d'une usine est-elle calculée ?"
```

Le corpus réunit le support du chapitre 4, les prérequis du TP7 et la documentation du
projet (`scripts/preparer_corpus.py`). L'agent passe la main au RAG pour les questions de
méthode qu'il ne sait pas traiter avec ses outils ; la réponse est citée, et chaque
citation est vérifiée par le code. Tout tourne en local (Ollama, `qwen2.5:3b`). Sans le
RAG installé, l'application fonctionne comme au TP6 et `/v1/rag` répond 503. Détails :
`docs/semaine7.md` et `docs/RAPPORT_TP7.md`.

## LLM facultatif

Par défaut, l'agent rédige ses réponses à partir des résultats des outils, sans LLM.
Avec `SUPPLYCHAIN_LLM_URL`, `SUPPLYCHAIN_LLM_CLE` et `SUPPLYCHAIN_LLM_MODELE` (API
compatible OpenAI), il fait reformuler le texte ; la reformulation est rejetée si elle
contient un nombre absent des calculs.

## Membres du binôme

| Rôle | Nom | Identifiant GitHub | Courriel | Contribution |
| --- | --- | --- | --- | --- |
| Membre A | Mustapha LEKRARI | @mustafalekrari | mustafalekrari@gmail.com | Agent, optimiseur, scénarios, API, paquet et CI |
| Membre B | Yazid HABBACHI | @yazid-cr | yazid.habbachi@gmail.com | Données, modèle de prévision, interface et tests |
