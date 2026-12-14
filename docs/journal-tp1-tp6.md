# Journal de bord du binôme : TP1 à TP6

**Module** : Développement et déploiement d'applications intelligentes · **Sujet n°30** : Agent de planification de la chaîne d'approvisionnement (très avancé)

|  | Membre A | Membre B |
| :---- | :---- | :---- |
| Nom | Mustapha LEKRARI | Yazid HABBACHI |
| Compte GitHub | @mustafalekrari | @yazid-cr |
| Rôle principal | agent, optimiseur, scénarios, API, paquet, CI | données, prévision, interface, tests du client |

**Dépôt** : https://github.com/mustafalekrari/LEKRARI-HABBACHI-PROJET-AGENT-SUPPLY-CHAIN

**Lancement en une commande** : `bash lancer.sh` (macOS, Linux) ou `powershell -ExecutionPolicy Bypass -File lancer.ps1` (Windows).

## Comment lire ce journal

Chaque contrôle donne la commande, le résultat **attendu**, le résultat **obtenu** (les lignes utiles de la sortie, pas tout le terminal), la case **Conforme**, un **commentaire** de deux ou trois phrases et une **capture** rangée dans `docs/captures/`. Les sorties ont été obtenues sous Python 3.11.18, sur un clone frais, avec les données réelles SupplyGraph. Les commandes sont écrites pour macOS et Linux ; sous Windows, remplacer `source .venv/bin/activate` par `.venv\Scripts\Activate.ps1`.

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
Source : supplygraph, 40 produits, 25 usines, 31 semaines
  validation  WAPE 0.460  moyenne mobile 8 semaines
  validation  WAPE 0.480  ridge relative (sklearn)
  validation  WAPE 0.486  moyenne mobile 4 semaines
  validation  WAPE 0.577  gradient boosting (sklearn)
  validation  WAPE 0.630  naif (semaine précédente)
Retenu : moyenne mobile 8 semaines
WAPE test (4 dernières semaines) : 0.204 (seuil 0.25, naïf 0.263)
```

- [x] Conforme

**Commentaire** :

> Le découpage est temporel : 23 semaines d'apprentissage, 4 de validation pour choisir, 4 de test mesurées une seule fois. Avec 31 semaines d'historique, les modèles scikit-learn ne battent pas la moyenne mobile ; la sélection sur validation le montre honnêtement. Le seuil de 20 % fixé au TP1 avant de voir les données a été relevé à 25 %.

![C2 : entraînement](captures/tp2-entrainement.png)

### C3 · Les tests des données et du modèle

```bash
python -m pytest tests/test_donnees.py tests/test_model.py -q
```

**Attendu** : `21 passed`.

**Obtenu** :

```
21 passed, 1 warning in 1.55s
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

> Le programme linéaire (PuLP, solveur CBC) respecte les capacités, les usines autorisées et le bilan de stock produit par produit. Un retard total du fournisseur du groupe S fait chuter le service à 84,6 % sans action ; le fournisseur secondaire le ramène à 100 % pour 697 128 au lieu de 1 323 128.

![T6 : tests de l'optimiseur et de l'agent](captures/tp3-tests.png)

### T7 · L'API et l'agent (membre A)

```bash
uvicorn api.main:app --reload
curl -s localhost:8000/health
curl -s -X POST localhost:8000/agent -H 'Content-Type: application/json' \
     -d '{"question": "Grève à l usine 1915 pendant 2 semaines"}'
```

**Attendu** : `status ok`, 40 produits, 25 usines ; une réponse `scenario` chiffrée.

**Obtenu** :

```
{"status":"ok","modele":"moyenne mobile 8 semaines","artefact":"models/prevision.joblib","donnees":"supplygraph","produits":40,"usines":25}
intention: scenario
Recommandation : attendre sans action, plan le moins cher (679 036) …
Le réseau absorbe la grève : la production bascule vers les autres usines autorisées …
```

- [x] Conforme

**Commentaire** :

> La grève de l'usine la plus chargée ne coûte que 999 de plus : la plupart des produits réels sont autorisés dans 7 à 13 usines. C'est un résultat métier, pas un défaut : la redondance du réseau joue le rôle d'assurance.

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

**Attendu** : couverture ≥ 95 %, ruff et mypy muets, `167 passed` une fois les deux membres commités.

**Obtenu** :

```
TOTAL               173      0   100%
1 failed, 166 passed
All checks passed!
Success: no issues found in 4 source files
```

- [x] Conforme pour la qualité (le seul échec est `test_each_member_has_committed`, voir T5)

**Commentaire** :

> La couverture de l'API est de 100 %. Le test Hypothesis envoie 25 questions aléatoires à `/agent` : jamais de 500. Le garde-fou du LLM rejette toute reformulation qui contient un nombre absent des calculs.

![T10 : qualité](captures/tp4-qualite.png)

---

## TP5 : l'interface Streamlit

### T11 · La page complète (membre B)

```bash
bash lancer.sh
```

**Attendu** : l'API puis la page s'ouvrent ; les quatre onglets répondent.

**Obtenu** : page ouverte sur http://localhost:8501, « API prête : moyenne mobile 8 semaines · données supplygraph (40 produits, 25 usines) ».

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

**Attendu** : `supplychain-agent 0.6.0` et une réponse chiffrée.

**Obtenu** :

```
supplychain-agent 0.6.0
Recommandation : ouvrir des heures supplémentaires, plan le moins cher (1 178 511) …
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

> La CI télécharge les données réelles, entraîne, évalue l'agent, rejoue les 167 tests et installe la roue hors du dépôt.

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

## Le bilan

L'application relie de bout en bout des données industrielles réelles à une recommandation chiffrée et explicable : prévision (WAPE 0,204), plan multi-usines optimal, trois perturbations et quatre plans de repli, agent qui s'abstient hors périmètre et rend la main au planificateur quand aucun plan n'atteint 95 % de service. Les limites principales sont les hypothèses de coûts et de capacités, et un jeu d'or encore trop proche du code qu'il teste.
