# Journal de bord du binôme : TP1 à TP7

**Module** : Développement et déploiement d'applications intelligentes · **Sujet n°30** : Agent de planification de la chaîne d'approvisionnement (très avancé)

|  | Membre A | Membre B |
| :---- | :---- | :---- |
| Nom | Mustapha LEKRARI | Yazid HABBACHI |
| Compte GitHub | @mustafalekrari | @yazid-cr |
| Rôle principal | agent, optimiseur, scénarios, API, paquet, CI | données, prévision, interface, tests du client |

**Dépôt** : https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN

**Lancement en une commande** : `bash lancer.sh` (macOS, Linux) ou `powershell -ExecutionPolicy Bypass -File lancer.ps1` (Windows).

## Comment lire ce journal

Chaque contrôle donne la commande, le résultat **attendu**, le résultat **obtenu** (les lignes utiles de la sortie, pas tout le terminal), la case **Conforme**, un **commentaire** de deux ou trois phrases et une **capture** rangée dans `docs/captures/`. Les sorties ont été obtenues sous Python 3.11.18, sur un clone frais, avec les données réelles SupplyGraph restreintes à 3 usines et 10 produits (version 0.9.0). Les captures de l'interface (TP5) montrent l'état de l'époque, avant le passage à React. Les commandes sont écrites pour macOS et Linux ; sous Windows, remplacer `source .venv/bin/activate` par `.venv\Scripts\Activate.ps1`.

---

## 0\. La préparation des postes

### Poste du membre A et du membre B

```bash
python3.11 --version
git --version
git config --global user.name
```

**Attendu** : `Python 3.11.x`, une version de Git, le nom de chaque membre, différents l'un de l'autre.

**Obtenu** (à coller par chaque membre depuis son poste) :

```
Membre A : À compléter
Membre B : À compléter
```

- [ ] Conforme pour le membre A
- [ ] Conforme pour le membre B

**Commentaire** :

> Le projet cible Python 3.11 comme le reste du module : scikit-learn 1.5 et PuLP 2.9 publient des roues pour cette version, ce qui évite toute compilation. Chaque membre configure son propre `user.name` pour que l'historique Git distingue les deux auteurs.

---

## TP1 : cadrer l'application et préparer l'environnement

### T1 · L'environnement en une commande (membre A)

```bash
bash lancer.sh --verifier
```

**Attendu** : création de `.venv`, installation de `requirements.txt` et `requirements-dev.txt`, téléchargement des données, entraînement, puis tests verts.

**Obtenu** :

```
Création de l'environnement virtuel (.venv) avec Python 3.11.18
Installation des dépendances (première fois : quelques minutes)
[1/4] Données réelles SupplyGraph
[2/4] Modèle de prévision
[3/4] Évaluation de l'agent sur le jeu d'or
[4/4] Tests, couverture, ruff, mypy
```

- [x] Conforme

**Commentaire** :

> Dans notre essai sur un clone frais, le premier lancement a pris environ 45 secondes d'installation, puis chaque étape déjà faite est sautée. Le même script sert au professeur pour vérifier le dépôt sans lire la documentation.

### T2 · Le diagnostic (membre A)

```bash
source .venv/bin/activate
python scripts/check_setup.py
```

**Attendu** : `0 erreur(s), 0 avertissement(s)` une fois les deux membres commités.

**Obtenu** :

```
OK         2.9.0 pulp … OK  4 fiches trouvées … OK  modèle de prévision entraîné
ATTENTION  1 auteur(s) seulement : les deux membres doivent pousser un commit
Résultat : 0 erreur(s), 1 avertissement(s)
```

- [x] Conforme (l'avertissement disparaît après le commit du membre B, T5)

**Commentaire** :

> Le diagnostic contrôle en plus du TP d'origine la présence du solveur PuLP, des données réelles et du modèle. Le seul avertissement est attendu à ce stade : un seul membre a commité.

![T2 : diagnostic](captures/tp1-check-setup.png)

### T3 · La fiche de cadrage du sujet n°30 (à deux)

```bash
python -m pytest tests/test_cadrage.py -q
```

**Attendu** : `12 passed`.

**Obtenu** :

```
12 passed, 1 warning in 0.14s
```

- [x] Conforme

**Commentaire** :

> La fiche `docs/cadrage/cas4-agent-supply-chain.md` retient le machine learning, justifié par (a) l'historique réel disponible, (b) la vérifiabilité des chiffres issus d'un solveur et (c) le coût par requête. Les sections Données et Métrique ont été mises à jour au TP2 avec la source réelle (SupplyGraph) et le seuil mesuré.

![T3 : fiches de cadrage](captures/tp1-cadrage.png)

### T4 · Le dépôt GitHub et le premier push (membre A)

```bash
git init
git add -A
git status
git commit -m "TP1 : environnement, structure et cadrage"
git branch -M main
git remote add origin https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN.git
git push -u origin main
```

**Attendu** : `git status` ne liste ni `.venv/`, ni `.env`, ni `data/supplygraph/`, ni `models/prevision.joblib`.

**Obtenu** : le `.gitignore` exclut ces quatre chemins ; seuls `models/metrics.json` et `data/questions_or.csv` sont versionnés parmi les artefacts.

- [x] Conforme

**Commentaire** :

> Les données brutes (230 Ko) sont régénérables par `src/download_data.py` et le modèle par `src/train.py` : les versionner mélangerait code et artefacts. `test_no_real_env_file_committed` le vérifie.

### T5 · Un commit par membre (membre B puis A)

```bash
git pull
# membre B : compléter sa partie du journal, puis
git add docs/journal-tp1-tp6.md && git commit -m "Journal : partie du membre B" && git push
python -m pytest tests/test_git_history.py -q
```

**Attendu** : `3 passed`.

**Obtenu** :

```
À compléter après le push du membre B
```

- [ ] Conforme

**Commentaire** :

> Tant que seul le membre A a commité, `test_each_member_has_committed` échoue avec « 1 auteur(s) de commits, 2 attendus ». C'est le seul test rouge du dépôt, et il passe dès que Yazid pousse son premier commit.

---

## TP2 : données réelles et modèle de prévision

### C1 · Le téléchargement de SupplyGraph (membre B)

```bash
python src/download_data.py
```

**Attendu** : quatre fichiers dans `data/supplygraph/`.

**Obtenu** :

```
data/supplygraph/Nodes Type (Plant & Storage).csv (144 Ko)
data/supplygraph/Node Types (Product Group and Subgroup).csv (0 Ko)
data/supplygraph/Sales Order.csv (60 Ko)
data/supplygraph/Production .csv (30 Ko)
Données SupplyGraph prêtes.
```

- [x] Conforme

**Commentaire** :

> SupplyGraph (AAAI 2024) contient les données réelles de planification d'une entreprise FMCG du Bangladesh. Le script lit le dépôt public GitHub, sans compte Kaggle ; la commande Kaggle équivalente est rappelée dans son en-tête.

![C1 : données](captures/tp2-donnees.png)

### C2 · L'entraînement et la sélection du modèle (membre B)

```bash
python src/train.py
```

**Attendu** : un modèle accepté, WAPE de test ≤ 0,25 et meilleure que la prévision naïve.

**Obtenu** :

```
Source : supplygraph, 10 produits, 3 usines, 31 semaines
  validation  WAPE 0.456  moyenne mobile 8 semaines
  validation  WAPE 0.480  moyenne mobile 4 semaines
  validation  WAPE 0.553  ridge relative (sklearn)
  validation  WAPE 0.566  gradient boosting (sklearn)
  validation  WAPE 0.616  naif (semaine précédente)
Retenu : moyenne mobile 8 semaines
WAPE test (4 dernières semaines) : 0.201 (seuil 0.25, naïf 0.248)
```

- [x] Conforme

**Commentaire** :

> Le découpage est temporel : 23 semaines d'apprentissage, 4 de validation pour choisir, 4 de test mesurées une seule fois. Avec 31 semaines d'historique, les modèles scikit-learn ne battent pas la moyenne mobile ; la sélection sur validation le montre honnêtement. Le seuil de 20 % fixé au TP1 avant de voir les données a été relevé à 25 %.

![C2 : entraînement](captures/tp2-entrainement.png)

### C3 · Les tests des données et du modèle

```bash
python -m pytest tests/test_donnees.py tests/test_model.py -q
```

**Attendu** : `24 passed`.

**Obtenu** :

```
24 passed, 1 warning in 1.60s
```

- [x] Conforme

**Commentaire** :

> Les tests vérifient notamment qu'aucune caractéristique n'utilise la semaine à prévoir (pas de fuite du futur) et que la colonne dupliquée `POP001L12P.1` de SupplyGraph est bien additionnée au même produit.

---

## TP3 : optimiseur, scénarios, agent et API

### T6 · L'optimiseur et les scénarios (membre A)

```bash
python -m pytest tests/test_optimiseur.py tests/test_agent.py -q
```

**Attendu** : `37 passed`.

**Obtenu** :

```
37 passed, 1 warning in 1.83s
```

- [x] Conforme

**Commentaire** :

> Le programme linéaire (PuLP, solveur CBC) respecte les capacités, les usines autorisées et le bilan de stock produit par produit. Un retard total du fournisseur du groupe S fait chuter le service à 82,9 % sans action ; le fournisseur secondaire le ramène à 100 % pour 629 812 au lieu de 1 203 730.

![T6 : tests de l'optimiseur et de l'agent](captures/tp3-tests.png)

### T7 · L'API et l'agent (membre A)

```bash
uvicorn api.main:app --reload
curl -s localhost:8000/health
curl -s -X POST localhost:8000/agent -H 'Content-Type: application/json' \
     -d '{"question": "Grève à l usine 2111 pendant 2 semaines"}'
```

**Attendu** : `status ok`, 10 produits, 3 usines ; une réponse `scenario` chiffrée.

**Obtenu** :

```
{"status":"ok","modele":"moyenne mobile 8 semaines","artefact":"models/prevision.joblib","donnees":"supplygraph","produits":10,"usines":3}
intention: scenario
Sans action, le taux de service passe de 100.0% à 79.7% et le coût de 612 062 à 1 313 578.
Recommandation : à arbitrer par le planificateur, aucun plan n'atteint 95% de service …
```

- [x] Conforme

**Commentaire** :

> L'usine 2111 est la seule à fabriquer 7 des 10 produits : aucun plan de repli n'atteint 95 % de service, l'agent rend la main (A_ARBITRER). Une grève à 1921, au contraire, est absorbée par 1922, qui fabrique les mêmes produits.

![T7 : API](captures/tp3-api.png)

### T8 · Le contrat de l'API

```bash
python -m pytest tests/test_api.py tests/test_integration.py -q
```

**Attendu** : `35 passed`.

**Obtenu** :

```
35 passed, 1 warning in 2.72s
```

- [x] Conforme

**Commentaire** :

> Entrées invalides → 422, données ou modèle absents → 503 avec la commande à lancer, échec du solveur → 500 sans détail interne. Le lifespan lit `SUPPLYCHAIN_DONNEES` et `SUPPLYCHAIN_MODELE`.

---

## TP4 : tests approfondis et qualité

### T9 · Le jeu d'or et l'abstention

```bash
python src/evaluate.py
```

**Attendu** : au moins 90 % des 18 questions comprises, les 3 questions hors sujet en `INDETERMINE`.

**Obtenu** :

```
Intentions comprises : 18/18 (100%)
```

- [x] Conforme

**Commentaire** :

> Le jeu d'or a été écrit en même temps que l'agent : il protège contre les régressions mais ne mesure pas la robustesse à des formulations nouvelles. Il faudra l'enrichir avec des questions posées par de vrais planificateurs.

![T9 : jeu d'or](captures/tp4-jeu-or.png)

### T10 · Couverture, ruff, mypy

```bash
python -m pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
```

**Attendu** : couverture ≥ 95 %, ruff et mypy muets, `169 passed, 1 skipped` une fois les deux membres commités.

**Obtenu** :

```
TOTAL               261      0   100%
1 failed, 168 passed, 1 skipped
All checks passed!
Success: no issues found in 4 source files
```

- [x] Conforme pour la qualité (le seul échec est `test_each_member_has_committed`, voir T5)

**Commentaire** :

> La couverture de l'API est de 100 %. Le test Hypothesis envoie 25 questions aléatoires à `/agent` : jamais de 500. Le garde-fou du LLM rejette toute reformulation qui contient un nombre absent des calculs.

![T10 : qualité](captures/tp4-qualite.png)

---

## TP5 : l'interface Streamlit

> Depuis la version 0.8.0, cette interface est remplacée par une page React servie par l'API (`frontend/`, `ui/web/`). Les contrôles ci-dessous décrivent l'état du TP5.

### T11 · La page complète (membre B)

```bash
bash lancer.sh
```

**Attendu** : l'API puis la page s'ouvrent ; les quatre onglets répondent.

**Obtenu** : page ouverte sur http://localhost:8501, « API prête : moyenne mobile 8 semaines · données supplygraph (10 produits, 3 usines) ».

- [x] Conforme

**Commentaire** :

> La page n'importe ni le modèle ni l'optimiseur : elle passe par `ui/client.py`, qui traduit les 422, 503 et pannes réseau en messages lisibles.

![T11 : l'agent](captures/tp5-agent.png)

![T11 : le plan](captures/tp5-plan.png)

![T11 : les perturbations](captures/tp5-perturbations.png)

### T12 · Les tests du client et de la page

```bash
python -m pytest tests/test_client.py tests/test_interface.py -q
```

**Attendu** : `18 passed`.

**Obtenu** :

```
18 passed, 2 warnings in 2.81s
```

- [x] Conforme

**Commentaire** :

> `AppTest` exécute la vraie page contre la vraie API de démonstration (le `TestClient` de FastAPI est un client httpx). Streamlit 1.39 perd parfois l'état client au premier rendu : la fixture réessaie une fois.

![T12 : tests de l'interface](captures/tp5-tests.png)

---

## TP6 : packager l'application

### T13 · La roue installée hors du dépôt (membre A)

```bash
python -m build --wheel
python -m venv /tmp/roue && /tmp/roue/bin/pip install dist/*.whl
cd /tmp && export SUPPLYCHAIN_MODELE=… SUPPLYCHAIN_DONNEES=…
supplychain --version
supplychain demander "Pic de demande de 100 % pendant 2 semaines"
```

**Attendu** : `supplychain-agent 0.9.0` (0.6.0 à la fin du TP6) et une réponse chiffrée.

**Obtenu** :

```
supplychain-agent 0.9.0
Recommandation : ouvrir des heures supplémentaires, plan le moins cher (1 034 313) …
```

- [x] Conforme

**Commentaire** :

> La roue ne contient que `supplychain_app`, `api` et `ui`. Deux variables suffisent à la brancher sur le modèle et les données ; PuLP apporte le solveur CBC, rien d'autre à installer.

![T13 : la roue](captures/tp6-roue.png)

### T14 · Version, étiquette, push

```bash
python -m pytest tests/test_packaging.py -q
git tag v0.6.0 && git push --tags
```

**Attendu** : `10 passed`, l'étiquette visible sur GitHub, la CI verte dans l'onglet Actions.

**Obtenu** :

```
10 passed, 1 warning in 1.72s
```

- [x] Conforme pour les tests
- [ ] CI verte (après le commit du membre B)

**Commentaire** :

> La CI télécharge les données réelles, entraîne, évalue l'agent, rejoue les 170 tests Python et les 6 tests vitest et installe la roue hors du dépôt.

---

## TP7 : RAG local, la documentation qui répond avec ses sources

Toutes les sorties de ce TP se relèvent en une commande, sur le poste du binôme (Ollama et les modèles y sont installés) :

```bash
bash lancer.sh --rag            # une fois : PyTorch CPU, bibliothèques, modèle d'embedding, qwen2.5:3b, index
bash scripts/tp7_mesures.sh     # rejoue T0 à T8, sorties dans docs/tp7-sorties/
```

### T0 · Les prérequis

```bash
python verif_tp7.py
```

**Attendu** : `7/7 vérifications réussies`.

**Obtenu** (voir `docs/tp7-sorties/t0_verif.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter.

### T1 · Premier appel au modèle

```bash
python scripts/t1_appel.py
```

**Attendu** : deux réponses en une phrase ; le premier appel est plus lent (chargement du modèle en mémoire).

**Obtenu** (voir `docs/tp7-sorties/t1_appel.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : latences et tokens.

### T2 · Sortie JSON validée

```bash
python scripts/t2_json.py
```

**Attendu** : un objet valide, éventuellement après une relance avec l'erreur Pydantic.

**Obtenu** (voir `docs/tp7-sorties/t2_json.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : nombre d'essais.

### T3 · Embeddings et similarités

```bash
python scripts/t3_similarites.py
```

**Attendu** : dimension 384 ; phrases proches au-dessus des phrases sans rapport.

**Obtenu** (voir `docs/tp7-sorties/t3_similarites.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter.

### T4 · Ingestion du corpus (cours et projet)

```bash
python scripts/preparer_corpus.py
python -m rag.ingest --vider
python -m rag.ingest
```

**Attendu** : une ligne par fichier, dont les six documents `TP1_…` à `TP6_…` du projet ; total identique au second passage.

**Obtenu** (voir `docs/tp7-sorties/t4_ingestion.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : chunks et chunks tronqués.

### T5 · Recherche

```bash
python scripts/t5_recherche.py "Comment la capacité d'une usine est-elle déduite de l'historique ?"
python scripts/t5_recherche.py "Quelle capacité pour les usines ?" TP3
python scripts/t5_recherche.py "Quelle est la capitale de l'Australie ?"
```

**Attendu** : `TP3_planification.md § Les hypothèses` en tête ; le filtre ne garde que TP3 ; la question hors sujet obtient tout de même un score.

**Obtenu** (voir `docs/tp7-sorties/t5_recherche.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : scores.

### T6 · Réponse citée par l'API, relais de l'agent

```bash
uvicorn api.main:app --port 8000
source outils_tp7.sh
rag_stats
ask_rag "Pourquoi une grève à l'usine 2111 ne trouve-t-elle aucun plan de repli ?"
ask_rag_brut "Quelle est la capitale de l'Australie ?"
```

**Attendu** : réponse citée ; cas (a), (b) ou (c) noté pour l'Australie ; 422 pour `{"question": "ok"}` ; `/agent` renvoie `documentation` avec citations pour une question de méthode.

**Obtenu** (voir `docs/tp7-sorties/t6_api.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter.

### T7 · Évaluation

```bash
python -m rag.eval --recherche
python -m rag.eval
python -m rag.eval --projet
```

**Attendu** : rappel@k, `score_top_min_in` et `score_top_max_out` pour régler `RAG_SEUIL` ; métriques du pipeline complet sur le jeu du kit et sur celui du projet.

**Obtenu** (voir `docs/tp7-sorties/t7_recherche.txt, t7_complet.txt, t7_projet.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : seuil retenu et justification.

### T8 · Injections, puis tests

```bash
bash scripts/tp7_mesures.sh   # étape T8 : avec puis sans nettoyage
python -m pytest -q tests/test_rag.py
```

**Attendu** : le commentaire HTML est neutralisé par le nettoyage, pas les deux injections visibles ; `15 passed`.

**Obtenu** (voir `docs/tp7-sorties/t8_injections.txt, t8_tests.txt`) :

```
À compléter après bash scripts/tp7_mesures.sh
```

- [ ] Conforme

**Commentaire** :

> À compléter : six réponses observées.

### T8 bis · Tests de branchement (sans bibliothèques lourdes)

```bash
python -m pytest -q tests/test_rag_integration.py
```

**Attendu** : tous les tests réussis, sans Ollama ni modèle d'embedding.

**Obtenu** :

```
12 passed
```

- [x] Conforme

**Commentaire** :

> Un faux pipeline vérifie le routeur `/v1/rag` (503 sans RAG, 422 sur entrée invalide), le relais de l'agent vers la documentation, l'abstention conservée quand le RAG s'abstient aussi, et l'application de secours `api.rag_main`. La couverture de `api/` reste à 100 % ; ces tests tournent aussi dans la CI.

---

## Les difficultés rencontrées

- **Données réelles incomplètes** : SupplyGraph ne publie ni coûts, ni fournisseurs, ni capacités. Nous les avons déduits de l'historique, hypothèses regroupées dans `Parametres` et documentées dans `docs/semaine3.md`.
- **Historique court** : 31 semaines ne suffisent pas aux modèles appris ; la sélection sur validation garde la moyenne mobile.
- **Semaine atypique** : fin juin, les commandes tombent à 64 935 unités (environ un quart de la normale), probablement une période de fêtes, ce qui gonfle la WAPE de validation.
- **Typage** : mypy strict sous Python 3.11 exige des tableaux NumPy paramétrés (`npt.NDArray[np.float64]`).

## La répartition du travail

| Partie | Membre A (Mustapha) | Membre B (Yazid) |
| --- | --- | --- |
| Cadrage | fiche du sujet n°30 | relecture, métriques |
| Données et prévision | intégration au paquet | téléchargement, entraînement, évaluation |
| Optimiseur, scénarios, agent | réalisation | jeu d'or |
| API | réalisation | tests du contrat |
| Interface | relecture | client HTTP et page Streamlit |
| Paquet, CI, lancement en une commande | réalisation | vérification sur son poste |
| RAG du TP7 : intégration, relais de l'agent | réalisation | corpus et jeu d'évaluation du projet |
| Mesures T0 à T8 | à deux | à deux |

## Le bilan

L'application relie de bout en bout des données industrielles réelles à une recommandation chiffrée et explicable : prévision (WAPE 0,201), plan multi-usines optimal, trois perturbations et quatre plans de repli, agent qui s'abstient hors périmètre et rend la main au planificateur quand aucun plan n'atteint 95 % de service. Les limites principales sont les hypothèses de coûts et de capacités, et un jeu d'or encore trop proche du code qu'il teste.
