# Préparation de la soutenance

Pour les questions collectives et la question sur le carnet. Les questions de cours (S1 à S8, #26) se révisent dans les supports de cours : cette fiche ne les remplace pas.

## Retrouver vite dans le carnet

| Ce que le jury demande | Section du carnet | Fonction ou objet |
|---|---|---|
| le découpage | 1. Données > Découpage temporel | `decouper(horizon)`, `ANNEE_TEST = 1995` |
| les plis de validation | 1. Données > Pipeline de préparation > Contrôles contre la fuite | `plis(annee_predite)`, `DEBUTS` |
| le Pipeline | 1. Données > Pipeline de préparation | `variables(horizon)`, `preparation(horizon)` |
| la recherche sur grille | 2. Modélisation > Réglage par validation croisée temporelle | `regler(horizon)`, `GRILLES` |
| le seuil | 3. Évaluation > Choix du seuil | `RAPPEL_MIN = 0.80`, `seuils_logistique` |
| le test | 3. Évaluation > Évaluation finale sur le test | `resultats_finaux` |
| la sauvegarde | 4. Sauvegarde du Pipeline | `joblib.dump` |

## Questions collectives

**Quel est votre modèle de référence, et de combien votre modèle final fait-il mieux ?**
Quatre références : Dummy majoritaire, Dummy stratifié, règle « comme l'an dernier », logistique équilibrée. Le modèle bat largement les Dummy (rappel 0,875 contre 0). Il ne bat pas la règle : même nombre de crises détectées sur le test (35), mais 110 fausses alertes contre 10. Il faut le dire franchement : c'est notre résultat principal.

**À quel moment exact avez-vous utilisé le jeu de test ?**
Une seule fois, dans la section « Évaluation finale sur le test », après avoir figé le modèle (logistique, C = 1), les variables et les seuils (0,25 et 0,23). Avant, tout se fait sur les trois plis 1980-84, 1985-89 et 1990-94. L'exploration aussi n'utilise que les années avant 1995.

**Quels risques de fuite avez-vous identifiés ?**
- `systemic_crisis`, mesurée pendant la crise : exclue.
- Le découpage aléatoire : remplacé par un découpage selon l'année prédite.
- Les médianes, moyennes et catégories apprises sur toutes les données : tout est dans le Pipeline, ajusté sur l'apprentissage de chaque pli.
- Le seuil choisi sur le test : il est choisi sur la validation.
- Pour l'année même, les crises de change et d'inflation de l'année en cours sont gardées. Elles sont mesurées la même année que la cible : c'est un point discutable, noté « à trancher » dans `docs/decisions.md`.

**Qui pourrait être lésé par une erreur, et comment le limiter ?**
Une crise manquée lèse les épargnants et l'économie : d'où le rappel d'au moins 0,80. Une fausse alerte peut créer une panique ou faire juger un pays fragile à tort (Kenya, Égypte, Algérie dans notre test). On limite en gardant un jugement humain, en ne publiant pas l'alerte brute et en comparant toujours à la règle simple.

## Questions sur le carnet : prévoir l'effet d'une modification

Réponses attendues en sens, à vérifier en direct si le jury le demande.

- **Seuil à 0,5 au lieu de 0,25.** Moins d'alertes : moins de fausses alertes, mais un rappel plus bas. C'est pour cela que le seuil a été baissé.
- **`KFold(shuffle=True)` au lieu des plis temporels.** Des années futures servent à prédire le passé : les scores de validation deviennent trop optimistes.
- **Retirer `banking_crisis_lag1`.** Le modèle perd son plus gros poids : l'AUC doit baisser nettement, surtout sur les crises qui continuent.
- **Retirer `class_weight='balanced'`.** Avec 7 % de crises, le modèle prédit presque toujours « pas de crise » au seuil de 0,5 : rappel très bas.
- **Arbre avec `max_depth=2` au lieu de 3.** Modèle plus simple : score d'apprentissage plus bas, biais plus fort, variance plus faible. En validation, l'effet est incertain ; notre arbre de profondeur 3 est déjà le plus faible (AUC 0,62).
- **Garder `exch_usd = 0`.** De faux sauts de change apparaissent (Côte d'Ivoire 1969-1970) et la variation du change devient trompeuse.

## Exemples de questions de cours du sujet

- **Standardiser avant un k-NN ou un SVM, pas avant un arbre.** k-NN et SVM utilisent des distances ou des marges : une variable à grande échelle écrase les autres. Un arbre coupe variable par variable sur des seuils : changer l'échelle ne change pas les coupes.
- **VP = 40, FP = 10, FN = 20.** Précision = 40 / (40 + 10) = 0,80. Rappel = 40 / (40 + 20) = 0,67.
- **Le Pipeline à chaque pli.** `fit` sur la partie apprentissage du pli : médianes d'imputation, moyennes et écarts types, liste des pays. `transform` sur la validation avec ces valeurs. Rien de la validation n'entre dans la préparation ; un contrôle du carnet le vérifie sur les médianes.
