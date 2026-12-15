# Protocole d'évaluation

Valable pour tous les carnets (modélisation et évaluation). Un changement passe par une pull request relue par les trois.

## Données et cibles

- Deux horizons : année même (`banking_crisis`) et année suivante (`crise_suivante`).
- `systemic_crisis` n'est jamais une variable explicative.
- Graine : 42 partout.

## Découpage

- Selon l'année prédite : avant 1995 pour l'apprentissage, à partir de 1995 pour le test (`decouper`).
- Validation croisée temporelle sur 1980-84, 1985-89, 1990-94, en apprenant sur tout ce qui précède (`plis`). Jamais de KFold aléatoire.
- Imputation, mise à l'échelle et encodage dans le Pipeline, ajustés sur l'apprentissage de chaque pli.

## Métriques

- Rappel, F1 et AUC de la classe crise (`scores`), en moyenne et écart-type sur les trois plis.
- L'exactitude n'est pas utilisée : les classes sont déséquilibrées.
- Tout modèle se compare aux références : Dummy, règle « dernière crise connue », logistique équilibrée.

## Seuil et test

- Modèle, hyperparamètres et seuil se choisissent sur la validation croisée, jamais sur le test.
- Le test sert une seule fois, à la fin, avec tout déjà figé.


## Précisions sur l'évaluation (#13)

- Métrique principale : le rappel de la classe crise. Le F1 et la précision mesurent le coût en fausses alertes, l'AUC compare les modèles indépendamment du seuil.
- Modèle retenu : la logistique réglée (grille sur C, AUC sur les trois plis). L'Isolation Forest est une analyse à part, évaluée une seule fois sur le test.
- Seuil : maximiser le F1 sous la contrainte d'un rappel d'au moins 0,80, calculé sur les prédictions des trois plis réunis. Le seuil n'est jamais choisi sur le test.
- Taux de change : les valeurs égales à 0 (53, Côte d'Ivoire et Nigeria) sont traitées comme manquantes, puis imputées par la médiane de l'apprentissage de chaque pli.
- Analyse des erreurs : on sépare les débuts de crise (pas de crise l'année précédente) des crises qui continuent, car la règle « dernière crise connue » ne peut pas prévoir un début.
