# Fiche de cadrage : Assistant sur le règlement intérieur

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Répondre aux questions des étudiants sur le règlement intérieur en citant l'article exact.

## Utilisateur final (obligatoire)

Les étudiants, et le service de la scolarité qui reçoit moins de questions répétitives.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [ ] Machine learning
- [x] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

(b) La réponse doit être vérifiable : l'assistant cite l'article du règlement d'où elle vient. (a) Aucune question étiquetée n'existe pour entraîner un classifieur, mais les documents de référence existent déjà. (c) Le volume est faible (quelques dizaines de questions par jour), donc le coût d'un appel LLM reste acceptable.

## Données nécessaires et leur origine (obligatoire)

Règlement intérieur et notes officielles de l'école (PDF), découpés par article et indexés dans une base vectorielle.

## Métrique de succès et seuil d'acceptation (obligatoire)

Au moins 90 % de réponses correctes avec citation exacte de l'article, sur un jeu de 20 questions de référence.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Une mauvaise réponse peut induire un étudiant en erreur (absences, sanctions). Chaque réponse affiche l'article source ; en cas de doute, l'assistant renvoie vers la scolarité.

## Risques éthiques ou de confidentialité (obligatoire)

Les questions peuvent contenir des données personnelles : pas de stockage ou anonymisation des journaux, et refus de répondre hors du périmètre du règlement.

## Approche écartée et pourquoi (facultatif)

Modèle génératif seul : il inventerait des articles. Machine learning : pas de questions étiquetées.
