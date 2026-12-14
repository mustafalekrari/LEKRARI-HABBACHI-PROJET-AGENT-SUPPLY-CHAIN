# Fiche de cadrage : Ordonnances incomplètes en pharmacie

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Détecter automatiquement les ordonnances incomplètes (mentions obligatoires manquantes) avant la délivrance des médicaments.

## Utilisateur final (obligatoire)

Le pharmacien et les préparateurs au comptoir.

## Approche retenue (obligatoire)

Cocher une seule case :

- [x] Règles métier
- [ ] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

(a) Aucune ordonnance n'est étiquetée « complète / incomplète » : un modèle ML n'aurait rien sur quoi apprendre. (b) Les mentions obligatoires (prescripteur, signature, date, patient, posologie) sont fixées par la réglementation ; chaque blocage doit être expliqué champ par champ. (d) Une ordonnance validée à tort peut provoquer une erreur de délivrance grave : il faut une logique déterministe et auditable.

## Données nécessaires et leur origine (obligatoire)

Liste réglementaire des mentions obligatoires et ordonnances saisies ou scannées dans le logiciel de la pharmacie ; pour le cours, uniquement des ordonnances fictives.

## Métrique de succès et seuil d'acceptation (obligatoire)

Rappel d'au moins 0,99 sur les ordonnances incomplètes et moins de 10 % de fausses alertes, mesurés sur 200 ordonnances fictives.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Une ordonnance incomplète non détectée peut conduire à une délivrance erronée. Le système se contente de signaler ; le pharmacien valide chaque ordonnance avant la délivrance.

## Risques éthiques ou de confidentialité (obligatoire)

Données de santé sensibles (loi 09-08, déclaration CNDP) : traitement en local, aucun envoi vers une API externe, accès restreint et journalisé.

## Approche écartée et pourquoi (facultatif)

Machine learning : pas de données étiquetées. Génératif seul : réponses non vérifiables, inacceptable pour une décision réglementaire.
