# Décisions

| Qui | Décision | Pourquoi |
|---|---|---|
| Groupe | `systemic_crisis` exclue des variables explicatives | mesurée pendant la crise, presque incluse dans la cible |
| Groupe | découpage selon l'année prédite : apprentissage avant 1995, test ensuite | pas de fuite du futur ; 54 crises avant, 40 après pour l'année même |
| Groupe | validation croisée sur les blocs 1980-84, 1985-89, 1990-94 | jamais de KFold aléatoire ; trop peu de crises avant 1975 |
| Groupe | décalages par pays, seulement entre deux années qui se suivent | certaines séries ont des années manquantes |
| Groupe | log signé sur l'inflation et le taux de change | distributions très asymétriques |
| Groupe | rappel, F1 et AUC de la classe crise ; jamais l'exactitude | classes déséquilibrées |
| Groupe | comparer un modèle interprétable à un ensemble, `class_weight='balanced'` | exigence du sujet |
| Groupe | `random_state = 42` partout | reproductibilité |
| Groupe | Maniang coordonne le rapport et les diapositives | plus à l'aise sur cette partie |

## À trancher

- `currency_crises` vaut 2 sur quelques lignes : ramenée à 1 pour l'instant.
- Année même : `currency_crises` et `inflation_crises` sont mesurées pendant l'année prédite. Les garder ou seulement leur valeur décalée ?
- Garder la crise de l'année précédente comme variable ? Comparer avec et sans.
- Garder les périodes anciennes ?
- La Côte d'Ivoire n'a aucune crise dans le test : la comparer sur la validation croisée (crises de 1988 à 1991).
