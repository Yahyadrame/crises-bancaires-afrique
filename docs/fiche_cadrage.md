# FICHE DE CADRAGE
## Sujet 7 : Anticiper les crises bancaires en Afrique

**Groupe n° :** À compléter  
**Code du sujet :** 7

### 1. Membres et répartition des rôles

- **Yaya Drame :** Modélisation.
- **Maniang :** Préparation des données, rapport et diapositives.
- **Awa Yombe Mané :** Évaluation des modèles et analyse des résultats.

### 2. Question métier

Comment les indicateurs économiques et financiers des pays africains peuvent-ils permettre d'anticiper les crises bancaires afin d'aider les autorités à prendre des mesures préventives ?

### 3. Question d'apprentissage

À partir des indicateurs économiques et financiers d'un pays, prédire la survenue d'une crise bancaire (`banking_crisis`) pour l'année en cours et pour l'année suivante.

Il s'agit d'un problème de classification binaire sur des données déséquilibrées.

### 4. Données utilisées

Le projet s'appuie sur le jeu de données **Africa Economic, Banking and Systemic Crisis Data**, disponible sur Kaggle.

- Nombre d'observations : 1 059 lignes.
- Nombre de pays : 13 pays africains.
- Période étudiée : 1860 à 2014.
- Nombre de crises bancaires : 94.
- Valeurs manquantes : aucune dans le fichier, mais certaines années sont absentes des séries de données.

### 5. Métriques d'évaluation

La métrique principale retenue est le **rappel (Recall) de la classe « crise »**, car une crise bancaire manquée peut avoir des conséquences économiques importantes.

Le **F1-score** sera également suivi afin de trouver un équilibre entre la détection des crises et les fausses alertes. L'**AUC-ROC** servira à comparer et à régler les modèles. L'exactitude (Accuracy) ne sera pas privilégiée en raison du déséquilibre des classes.

### 6. Difficultés ou questions pour l'enseignant

Les principales difficultés identifiées sont :

- Le nombre relativement faible de crises bancaires, qui entraîne un déséquilibre des classes.
- Le risque de fuite de données, notamment avec la variable `systemic_crisis`.
- La nécessité de respecter l'ordre chronologique des données pour simuler une véritable prédiction.
- La capacité des modèles à fonctionner sur des pays qui n'ont pas été utilisés pendant l'apprentissage.
- L'ancienneté des données et les différences économiques entre les périodes étudiées.
- Les crises bancaires peuvent durer plusieurs années ; la difficulté est notamment de prévoir leur début.

**Questions à l'enseignant :**

- Comment traiter les crises qui s'étendent sur plusieurs années lors de l'évaluation des modèles ?
- Comment éviter toute fuite de données liée à la variable `systemic_crisis` ?
- Quelle approche privilégier pour évaluer la capacité de généralisation des modèles à de nouveaux pays ?
