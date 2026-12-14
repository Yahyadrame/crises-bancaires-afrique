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
| Maniang | `currency_crises` = 2 (4 lignes) ramenée à 1 | variable binaire, valeur non documentée ; deux cas coïncident avec un changement de monnaie |
| Maniang | `exch_usd` = 0 (53 lignes : Côte d'Ivoire, Nigeria) traité comme manquant, imputé dans le Pipeline | un taux de change nul est impossible ; sinon faux sauts de change |
| Maniang | valeurs extrêmes gardées (hyperinflations, déflations, redénominations) | épisodes réels, souvent des crises ; le log signé suffit |
| Maniang | toute la période gardée (1860-1994 pour l'apprentissage) | validation croisée : AUC logistique 0,83 contre 0,73 en partant de 1960 |
| Maniang | décalages calculés par jointure sur l'année `year - k` du même pays | un décalage de lignes rate des années présentes (Nigeria 1992 : 1991 manque) |
| Maniang | Pipeline définitif dans `01_donnees` (`variables`, `preparation`), mêmes noms que le socle | à reprendre tel quel en modélisation et évaluation |

## À trancher

- Année même : `currency_crises` et `inflation_crises` sont mesurées pendant l'année prédite. Les garder ou seulement leur valeur décalée ?
- Garder la crise de l'année précédente comme variable ? Comparer avec et sans.
- La Côte d'Ivoire n'a aucune crise dans le test : la comparer sur la validation croisée (crises de 1988 à 1991).
