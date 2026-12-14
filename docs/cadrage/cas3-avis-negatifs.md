# Fiche de cadrage : Détection des avis clients négatifs

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Repérer et prioriser automatiquement les avis clients négatifs pour que le service client les traite en premier.

## Utilisateur final (obligatoire)

L'équipe du service client du site e-commerce.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [x] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

(a) La note en étoiles fournit déjà une étiquette approximative sur des milliers d'avis. (c) Des milliers d'avis arrivent chaque jour : un classifieur coûte presque rien par prédiction, contrairement à un LLM. (d) Un avis mal classé a une conséquence faible : il est simplement traité un peu plus tard.

## Données nécessaires et leur origine (obligatoire)

Historique des avis du site avec leur note en étoiles, complété par un échantillon étiqueté à la main pour les cas ambigus ; anonymisation avant entraînement.

## Métrique de succès et seuil d'acceptation (obligatoire)

Rappel d'au moins 0,90 sur la classe « négatif », mesuré sur un jeu de test étiqueté tenu à l'écart.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Un avis négatif manqué retarde une réponse au client. Un agent consulte la file priorisée et peut reclasser un avis à la main ; ces corrections alimentent le réentraînement.

## Risques éthiques ou de confidentialité (obligatoire)

Les avis peuvent contenir des noms, numéros de commande ou adresses : anonymisation, et surveillance des biais selon la langue (darija, français, arabe).

## Approche écartée et pourquoi (facultatif)

Règles par mots-clés : trop fragiles face à l'ironie et aux fautes. Génératif : trop coûteux à ce volume.
