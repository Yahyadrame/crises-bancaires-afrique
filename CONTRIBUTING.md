# Travailler ensemble

## Démarrer

Il faut un compte Google et un compte GitHub. Rien à installer.

1. Accepter l'invitation au dépôt.
2. Ouvrir `notebooks/00_socle.ipynb` avec le bouton Colab, tout exécuter et le lire.

## Pour chaque tâche

1. Prendre son issue.
2. Sur GitHub, créer la branche depuis `main`, nommée `role/numero-sujet-court` (ex. `donnees/6-variables-decalees`).
3. Dans Colab : Fichier > Ouvrir un notebook > GitHub, choisir la branche et son carnet. Autoriser Colab à accéder à GitHub la première fois.
4. Travailler, puis « Exécution > Redémarrer la session et tout exécuter ».
5. Fichier > Enregistrer une copie dans GitHub, sur sa branche (pas sur `main`).
6. Ouvrir une pull request avec `Closes #N`.

Le relecteur ouvre le carnet de la branche, relance tout, puis approuve ou commente.

Chacun travaille dans son carnet. Deux personnes sur le même `.ipynb` donnent des conflits impossibles à fusionner.

## Règles

- Personne ne pousse directement sur `main`. Pas de push forcé.
- Une issue, une tâche, une branche, une pull request.
- Messages de commit en français, courts, au présent, sans majuscule ni point, avec le numéro d'issue : `ajoute les variables décalées (#6)`.
- Chacun committe son travail avec son compte : c'est ce qui sert pour la fiche de contribution.
- Une décision qui touche les autres s'écrit dans `docs/decisions.md`.
- Le protocole d’évaluation est dans [`docs/protocole.md`](docs/protocole.md) : tout le monde l’applique.
- Pas de fichier lourd ni de secret (`kaggle.json`, `.env`).
- Les sorties restent dans le carnet final.
- Le jeu de test (à partir de 1995) n'est utilisé qu'une fois, à l'évaluation finale.

## Écriture

Phrases courtes, français simple. Les commentaires de code sont rares et disent pourquoi. Pas d'emojis. En relecture, un ton de camarade et des remarques concrètes.
