# supplychain-agent : dépôt du binôme

Projet du cours *Développement et déploiement d'applications intelligentes*, sujet n°30 :
**agent de planification de la chaîne d'approvisionnement** (niveau très avancé).

L'agent relie les prévisions de vente, les capacités des usines, les stocks et les
approvisionnements pour construire un plan de production multi-usines cohérent. Il simule
des perturbations (retard fournisseur, grève, pic de demande), chiffre des plans de repli
et explique les compromis entre coût, niveau de service et risque. Le plan reste une
proposition, validée par un planificateur en réunion S&OP.

## Lancer le projet en une commande

```bash
git clone https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN.git
cd LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN
bash lancer.sh                                        # macOS, Linux
powershell -ExecutionPolicy Bypass -File lancer.ps1   # Windows
```

Le script crée `.venv`, installe les dépendances, télécharge les données réelles,
entraîne le modèle, démarre l'API (http://127.0.0.1:8000/docs) puis ouvre l'interface
(http://localhost:8501). Seul prérequis : Python 3.11 et une connexion Internet au premier
lancement. `bash lancer.sh --verifier` rejoue à la place les tests, ruff et mypy.

## Livrables

| Livrable | Fichier |
| --- | --- |
| Fiche de cadrage du sujet n°30 | `docs/cadrage/cas4-agent-supply-chain.md` |
| Compte rendu du TP1 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari.pdf` |
| Compte rendu des TP2 et TP3 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp2_et_3.pdf` |
| Comptes rendus des TP4, TP5, TP6 | `compte_rendu_yazid_habbachi_et_mustapha_lekrari_tp4.pdf`, `_tp5.pdf`, `_tp6.pdf` |
| Journal de bord des TP1 à TP6 | `docs/journal-tp1-tp6.md` (captures dans `docs/captures/`) |
| Notes de chaque TP | `docs/semaine2.md` à `docs/semaine6.md` |
| Sources LaTeX des comptes rendus | `docs/comptes-rendus/` (`bash docs/comptes-rendus/compiler.sh`) |

## Données réelles

Le projet tourne sur **SupplyGraph** (Wasi, Islam et Akib, AAAI 2024) : données réelles de
planification de production d'une grande entreprise FMCG du Bangladesh, 40 produits,
25 usines, 5 groupes de produits, ventes et production journalières du 01/01/2023 au
09/08/2023. Le jeu est public sur [GitHub](https://github.com/CIOL-SUST/SupplyGraph) et sur
[Kaggle](https://www.kaggle.com/datasets/azminetoushikwasi/supplygraph-supply-chain-planning-using-gnns).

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
├── lancer.sh / lancer.ps1 / lancer.py   # lancement en une commande
├── compte_rendu_*.pdf # comptes rendus des TP1 à TP6
├── TESTS.md           # démarche à suivre pour le test
├── CHANGELOG.md       # une version par TP
├── requirements.txt
├── pyproject.toml     # paquet installable (TP6), ruff, mypy
├── data/              # données SupplyGraph (téléchargées, hors Git) et jeu d'or des questions
├── models/            # modèle entraîné (jamais dans Git), métriques versionnées
├── src/               # téléchargement, réseau de démonstration, entraînement, évaluation
├── supplychain_app/   # le paquet : données, prévision, optimiseur, scénarios, agent, CLI
├── api/               # API FastAPI
├── ui/                # client API et interface Streamlit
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
                                 api/ (FastAPI) ─► ui/ (Streamlit)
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

Pour démarrer l'application, ouvrez deux terminaux :

```bash
uvicorn api.main:app --reload
streamlit run ui/app.py
```

La page a quatre onglets : l'agent (question libre), les prévisions, le plan de
production et les perturbations avec la comparaison des plans de repli. L'adresse de
l'API se règle avec `SUPPLYCHAIN_API_URL`.

## TP6 : le paquet

```bash
pip install -e .
supplychain --version
supplychain demander "Grève à l'usine 1915 pendant 2 semaines"
supplychain scenario retard_fournisseur --cible S --duree 2
supplychain serve
```

Installé hors du dépôt, le paquet trouve le modèle et les données par les variables
`SUPPLYCHAIN_MODELE` et `SUPPLYCHAIN_DONNEES`.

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
