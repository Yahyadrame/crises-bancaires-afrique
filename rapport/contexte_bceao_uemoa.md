# 1. Contexte et question

## 1.1 Le problème

Une crise bancaire survient lorsque des banques font faillite ou ne peuvent plus faire face à leurs engagements. Cette situation peut pousser les épargnants à retirer leur argent et réduire le crédit disponible pour les ménages et les entreprises.

Ses effets dépassent le secteur bancaire : l'activité économique ralentit, les épargnants peuvent perdre une partie de leurs dépôts et l'État doit parfois intervenir pour soutenir les banques.

Une alerte donnée seulement pendant la crise arrive trop tard. En revanche, une alerte donnée un an à l'avance peut laisser aux autorités le temps de prendre des mesures préventives.

## 1.2 Les acteurs

La stabilité du système bancaire est une responsabilité importante des autorités monétaires et financières. Dans l'espace UEMOA, la BCEAO (Banque Centrale des États de l'Afrique de l'Ouest) assure notamment la gestion de la politique monétaire et participe à la surveillance du système bancaire.

La Commission Bancaire de l'UMOA est chargée du contrôle des banques et des établissements financiers. Elle est présidée par le Gouverneur de la BCEAO.

L'UEMOA (Union économique et monétaire ouest-africaine) regroupe huit pays d'Afrique de l'Ouest, qui forment aussi l'UMOA, l'union monétaire fondée sur une monnaie commune, le franc CFA.

Dans ce contexte, anticiper les crises bancaires constitue un enjeu important pour préserver la stabilité financière de la région.

Un modèle fondé sur des indicateurs économiques et financiers pourrait ainsi contribuer à détecter certains signes de fragilité et à faciliter la prise de mesures préventives.

## 1.3 La question

**Question métier :** À partir d'indicateurs économiques et financiers, comment anticiper une crise bancaire afin d'aider les autorités à prendre des mesures préventives ?

**Question d'apprentissage :** Prédire `banking_crisis` d'un pays pour l'année en cours et pour l'année suivante, à partir des indicateurs disponibles et de variables décalées.

Il s'agit d'un problème de classification binaire déséquilibrée sur des données de panel : une ligne représente un pays pour une année.

## 1.4 Périmètre et limites

Les données utilisées proviennent du jeu de données *Africa Economic, Banking and Systemic Crisis Data*, disponible sur Kaggle et associé aux travaux de recherche de Reinhart et Rogoff sur les crises financières.

Elles comptent 1 059 observations, couvrent 13 pays africains sur la période 1860 à 2014 et recensent 94 observations en crise, soit environ 8,9 % des observations.

Un seul pays de l'UEMOA figure dans ce jeu de données : la Côte d'Ivoire. Le modèle constitue donc un exercice de prévision sur un échantillon africain et non un outil directement utilisable par la BCEAO.

Par ailleurs, certaines crises durent plusieurs années, ce qui oblige à distinguer le début d'une crise de sa continuation.

## Sources

- **Jeu de données :** Africa Economic, Banking and Systemic Crisis Data, Kaggle : https://www.kaggle.com/datasets/chirin/africa-economic-banking-and-systemic-crisis-data
- **Référence bibliographique :** Reinhart, C. M. et Rogoff, K. S. (2009). *This Time Is Different: Eight Centuries of Financial Folly*. Princeton University Press.
- **BCEAO :** Mission et composition de la Commission Bancaire : https://www.bceao.int/fr/content/mission-et-composition
- **Commission Bancaire de l'UMOA :** Missions et objectifs : https://cb-umoa.org/fr/missions-et-objectifs
