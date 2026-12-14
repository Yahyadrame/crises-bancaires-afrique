# FICHE DE CADRAGE
## Sujet 7 : Anticiper les crises bancaires en Afrique

**Groupe n° :** 7  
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

Les principales caractéristiques sont :

- **1 059 observations** ;
- **13 pays africains** ;
- Période étudiée : **1860 à 2014** ;
- **94 observations de crise bancaire** ;
- Aucune valeur manquante dans le fichier, mais certaines années sont absentes dans les séries de données.

### 5. Métriques d'évaluation

La métrique principale retenue est le **Recall (rappel) de la classe « crise »**.

Ce choix s'explique par le fait qu'il est particulièrement important de détecter les crises bancaires, car ne pas en identifier une peut avoir des conséquences économiques importantes.

Le **F1-score** et l'**AUC-ROC** seront également utilisés pour compléter l'évaluation et comparer les performances des modèles.

### 6. Difficultés et points à vérifier

- Le nombre relativement faible de crises bancaires, qui rend les données déséquilibrées.
- Le risque de fuite de données, notamment avec la variable `systemic_crisis`.
- La nécessité de respecter l'ordre chronologique des données pour simuler une véritable prédiction.
- La capacité des modèles à fonctionner sur des pays qui n'ont pas été utilisés pendant l'apprentissage.
- L'ancienneté des données et les différences économiques entre les périodes étudiées.

### 7. Objectif attendu

Développer et évaluer des modèles capables d'identifier les situations susceptibles de conduire à une crise bancaire, afin de contribuer à une meilleure anticipation des risques financiers en Afrique.
