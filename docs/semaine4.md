# TP4 — tests approfondis et qualité

Le TP4 protège le contrat de l'API et rend visibles les cas où le système ne doit pas
décider seul.

## Deux formes d'abstention

- **L'agent** répond `INDETERMINE` à une question hors périmètre, au lieu d'inventer.
- **Les scénarios** recommandent `A_ARBITRER` quand aucun plan de repli n'atteint 95 %
  de service : la décision revient à la réunion S&OP.

## Le garde-fou sur le LLM

Si un LLM reformule la réponse, sa version est rejetée dès qu'elle contient un nombre
absent de la réponse calculée (`tests/test_agent.py`).

## Le jeu d'or

`data/questions_or.csv` contient 18 questions types : prévisions, plans, grèves, retards
fournisseurs, pics de demande et trois questions hors périmètre. `python src/evaluate.py`
donne **18 sur 18** sur les données réelles. Ce jeu a été écrit en même temps que l'agent :
il vérifie l'absence de régression, il ne mesure pas la robustesse face à des formulations
nouvelles. Il faudra l'enrichir avec des questions de vrais planificateurs.

## Contrôles

```bash
python -m pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
```

La couverture de l'API mesurée est de **100 %**. Le test Hypothesis envoie des questions
aléatoires à `/agent` : la réponse est toujours 200 ou 422, jamais 500. La CI rejoue ces
contrôles après chaque push, sur les données réelles téléchargées.
