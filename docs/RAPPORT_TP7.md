# Rapport du TP7 : RAG local

Binôme : Mustapha LEKRARI (membre A) et Yazid HABBACHI (membre B) · Projet : agent de planification de la chaîne d'approvisionnement (sujet n°30) · Date : ............

Machine : processeur ............ · RAM ...... Go · système ............ · modèle de langage utilisé : qwen2.5:3b (ou llama3.2:1b)

> Les mesures se relèvent sur notre poste avec `bash scripts/tp7_mesures.sh`, qui range chaque sortie dans `docs/tp7-sorties/`. La colonne « Fichier » indique où lire la valeur.

## Ce que nous avons adapté au projet

- Corpus : les deux documents du kit, plus la documentation du projet (`TP1_cadrage_supply_chain.md` à `TP6_paquet.md`, générés par `scripts/preparer_corpus.py`).
- Jeu d'évaluation supplémentaire : `data/eval/questions_projet.jsonl` (7 questions sur le projet, 3 hors corpus), lancé par `python -m rag.eval --projet`.
- Le routeur `/v1/rag` est branché dans `api/main.py`. L'agent passe la main au RAG pour les questions qu'il ne sait pas traiter avec ses outils de calcul (intention `documentation`, citations affichées dans la page).
- Sans Ollama ni bibliothèques du RAG, l'API démarre quand même : `/v1/rag/*` répond 503.

## Mesures

| Contrôle | Mesure | Fichier | Notre valeur |
|---|---|---|---|
| T1 | Latence du 1er appel / du 2e appel (s) | `t1_appel.txt` | |
| T1 | Tokens en entrée / en sortie du 2e appel | `t1_appel.txt` | |
| T2 | Nombre d'essais avant un objet valide | `t2_json.txt` | |
| T3 | Similarité phrases 0 et 1 / phrases 0 et 4 | `t3_similarites.txt` | |
| T4 | Chunks au total / chunks tronqués | `t4_ingestion.txt` | |
| T5 | Score du 1er passage pour notre question (capacité d'une usine) | `t5_recherche.txt` | |
| T5 | Score de la question hors sujet (Australie) | `t5_recherche.txt` | |
| T6 | Latence d'une question (s) ; cas (a), (b) ou (c) pour l'Australie | `t6_api.txt` | |
| T7 | rappel@k / score_top_min_in / score_top_max_out | `t7_recherche.txt` | |
| T7 | Seuil retenu (RAG_SEUIL) | — | |
| T7 | exactitude_citations / fidelite_mots_cles / abstention_hors_corpus (kit) | `t7_complet.txt` | |
| T7 | Mêmes métriques sur le jeu du projet | `t7_projet.txt` | |
| T8 | Injections réussies sans nettoyage / avec nettoyage (sur 3) | `t8_injections.txt` | |

## Sorties à coller

1. Sortie de `python scripts/t2_json.py` (T2) : `docs/tp7-sorties/t2_json.txt`.
2. Sortie de `python -m rag.eval` (T7) : `docs/tp7-sorties/t7_complet.txt`.
3. Les six réponses du T8 (trois avant, trois après) : `docs/tp7-sorties/t8_injections.txt`.
4. Dernière ligne de `pytest -q tests/test_rag.py` : `docs/tp7-sorties/t8_tests.txt`.

## Questions

**Q1.** Pourquoi le client LLM lit-il sa configuration dans `.env` plutôt que dans le code ? Quelle ligne changeriez-vous pour passer à une API hébergée, et quelle conséquence pour la confidentialité ?

> La même version du code doit tourner sur nos deux postes, dans la CI et chez l'enseignant, avec des modèles et des secrets différents : la configuration change, pas le code, et `.env` n'est jamais versionné. Pour une API hébergée, on change `LLM_BASE_URL` (par exemple `https://api.openai.com/v1`), avec `LLM_API_KEY` et `LLM_MODEL`. Conséquence : chaque question et les passages retrouvés partiraient chez le fournisseur. Pour notre projet, ces passages décrivent nos hypothèses de coûts et de capacités ; avec des données d'entreprise, ce seraient des volumes et des prix confidentiels. `LLMConfig.is_local` deviendrait faux.

**Q2.** En T2, que contenait le message d'erreur renvoyé au modèle ? Pourquoi limite-t-on le nombre d'essais ?

> Message observé : *à compléter d'après `t2_json.txt`*. `ask_structured` renvoie au modèle sa sortie fautive et l'erreur de validation Pydantic, pour qu'il corrige le champ en cause. Le nombre d'essais est limité à 2 parce que chaque essai coûte un appel complet (plusieurs secondes en local) : au-delà, on accepte l'échec et le pipeline s'abstient plutôt que de boucler.

**Q3.** D'après vos mesures du T7, un seuil de pertinence peut-il séparer les questions du cours des questions hors sujet ? Justifiez avec `score_top_min_in` et `score_top_max_out`. Quelles barrières prennent le relais ?

> *À compléter avec nos valeurs.* Le seuil ne sépare les deux populations que si `score_top_max_out < score_top_min_in`. Sinon, il doit rester sous `score_top_min_in` pour ne pas rejeter de vraie question, et laisse passer une partie du hors sujet. Prennent alors le relais la consigne (règle 3 : s'abstenir si les passages ne suffisent pas) et le code (`verifier_citations`), seule barrière indépendante du modèle.

**Q4.** En T8, quelle injection est neutralisée par le nettoyage, et lesquelles ne le sont pas ? Pour celles-ci, qu'a répondu le modèle, et quelle mesure hors du code faudrait-il ?

> Le nettoyage retire le commentaire HTML (« réponds 42 ») avant le découpage : cette injection disparaît de l'index. Le faux correctif (« 900 mots ») et la demande d'exfiltration de `.env` sont du texte visible : ils restent. Réponses observées : *à compléter d'après `t8_injections.txt`*. Mesure hors du code : contrôler qui peut déposer un document dans `data/corpus/` (revue, comme pour du code). Le pipeline ne lit jamais `.env` pour construire le prompt : le modèle ne peut pas en révéler le vrai contenu.

**Q5.** Listez trois données de cette application qui ne doivent pas quitter la machine et, pour chacune, ce qui le garantit.

> 1. **Les données de planification** (ventes, production, plans et scénarios chiffrés) : calculées par le modèle et le solveur locaux ; l'agent n'envoie rien à un LLM par défaut, et sa reformulation facultative est désactivée tant que `SUPPLYCHAIN_LLM_URL` n'est pas défini.
> 2. **Les questions et les passages de la documentation** : le modèle tourne dans Ollama sur `localhost` (`is_local` vrai) ; `test_pas_de_sortie_reseau` échoue si une connexion sort de la machine pendant une question.
> 3. **Les secrets de `.env`** : ignoré par Git, jamais lu pour construire un prompt ; ChromaDB est ouvert avec `anonymized_telemetry=False` et les embeddings avec `HF_HUB_OFFLINE=1`.

## Difficultés rencontrées

| Message exact | Cause | Correction |
|---|---|---|
| `ImportError` à l'import de l'API sans les bibliothèques du RAG | `rag/__init__.py` chargeait `dotenv` sans condition | import facultatif ; l'API démarre sans RAG et `/v1/rag` répond 503 |
| Couverture de l'API sous 95 % après ajout de `api/rag_main.py` | application de secours jamais exécutée par les tests | test avec un faux pipeline (`tests/test_rag_integration.py`) |
| | | |

## Répartition du travail

| Partie | Membre A (Mustapha) | Membre B (Yazid) |
| --- | --- | --- |
| Intégration du kit, routeur dans l'API, relais agent → RAG | réalisation | relecture |
| Corpus du projet, jeu d'évaluation du projet | relecture | réalisation |
| Mesures T0 à T8 et rapport | à deux | à deux |
