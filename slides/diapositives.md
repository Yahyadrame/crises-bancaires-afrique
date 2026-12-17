# Anticiper les crises bancaires en Afrique

Sujet 7 · Yaya Drame, Maniang Dieng, Awa Yombe Mané · M2 Informatique, UASZ, 2025-2026

**Le modèle détecte 9 crises sur 10, mais ne fait pas mieux que la règle « comme l'an dernier ».**

> Maniang, 0:30. Annoncer le message tout de suite, puis le plan : données, modèles, résultats.

---

# Une crise manquée coûte plus qu'une fausse alerte

- Une crise bancaire coûte cher : dépôts perdus, crédit coupé, État qui renfloue.
- Une banque centrale comme la BCEAO veut une **alerte précoce**.
- Question : prédire `banking_crisis` d'un pays, **l'année même puis l'année suivante**.
- Classification binaire **déséquilibrée** sur un panel pays × années.
- Une crise manquée coûte plus qu'une fausse alerte : métrique principale **rappel**, puis F1 et AUC. Jamais l'exactitude.

> Maniang, 0:45. Toujours « pas de crise » donne 91 % d'exactitude et un rappel nul.

---

# 94 crises en 155 ans, surtout autour de 1990

![](../rapport/figures/calendrier.png)

- Kaggle, d'après Reinhart et Rogoff.
- 13 pays, 1860-2014, 1 059 lignes.
- **94 crises (8,9 %)**.
- Une seule économie de l'UEMOA : la Côte d'Ivoire.
- Des séries de longueurs différentes, avec des trous.

> Maniang, 1:00. Montrer que les crises durent plusieurs années et se groupent dans les années 1980-1990.

---

# Trois pièges à éviter avant de modéliser

- **Fuite : `systemic_crisis`.** Avant 1995, 96 % des crises systémiques sont bancaires (corrélation 0,86). Mesurée pendant la crise : exclue.
- **Persistance.** Après une crise, 77 % de chances de crise l'année suivante ; après une année calme, 2 %. La règle « comme l'an dernier » sera dure à battre.
- **Défauts cachés.** 53 taux de change nuls (Côte d'Ivoire, Nigeria) traités comme manquants ; 4 valeurs 2 dans une variable binaire ramenées à 1 ; hyperinflations gardées.

> Maniang, 1:00. La persistance annonce le résultat final.

---

# Une préparation sans fuite, dans un Pipeline

- Variables **décalées** de 1 et 2 ans, variations, crises des 3 dernières années.
- Décalage par jointure sur l'année `year - k` : Nigeria 1991 manque.
- **Log signé** sur l'inflation et le change, très asymétriques.
- **Pipeline** : imputation, standardisation, indicatrices pays, dans un `ColumnTransformer`.
- Toute la période gardée : AUC 0,83 contre 0,73 en partant de 1960.

> Maniang, 1:00. Tout ce qui apprend des données est dans le Pipeline, ajusté sur chaque pli.

---

# On découpe dans le temps, jamais au hasard

| Période | Rôle |
|---|---|
| avant 1980 → 1980-84 | pli de validation 1 (8 crises, les deux horizons) |
| avant 1985 → 1985-89 | pli de validation 2 (9 crises, les deux horizons) |
| avant 1990 → 1990-94 | pli de validation 3 (28 crises, 27 pour l'année suivante) |
| 1995-2014 | **test, utilisé une seule fois** (40 crises) |

- Découpage selon l'année **prédite**. Jamais de KFold aléatoire.
- Modèle, hyperparamètres et seuil figés avant le test. Graine 42.

> Yaya, 1:00. Un KFold aléatoire ferait prédire 1985 avec des données de 1990.

---

# La logistique a la meilleure AUC en validation

| AUC en validation | Année même | Année suivante |
|---|---|---|
| Dummy | 0,50 | 0,50 |
| Règle « comme l'an dernier » (F1 0,74) | 0,82 | 0,83 |
| **Régression logistique** | **0,83** | **0,81** |
| SVM à noyau RBF | 0,71 | 0,62 |
| Arbre de profondeur 3 | 0,62 | 0,60 |
| Forêt aléatoire | 0,81 | 0,77 |
| Boosting | 0,73 | 0,72 |

- Au seuil de 0,5, aucun modèle n'atteint le F1 de la règle (0,74).
- Sur un pays jamais vu : AUC 0,90 puis 0,93 sur les dix pays avec crises, mais F1 sous celui de la règle.

> Yaya, 1:30. Trois familles : linéaire, SVM, arbres et ensembles, comparées aux Dummy et à la règle.

---

# Un seuil bas pour détecter 4 crises sur 5

- `GridSearchCV` sur les plis temporels, meilleure AUC.
- AUC après réglage, moyenne ± écart-type, année même puis suivante : logistique 0,83 ± 0,06 et 0,81 ± 0,09 ; forêt 0,82 ± 0,06 et 0,81 ± 0,05 ; boosting 0,81 ± 0,05 et 0,78 ± 0,08.
- Écarts plus petits que l'écart-type entre plis : on garde la **logistique**, interprétable.
- **Seuil choisi sur la validation** : meilleur F1 avec un rappel d'au moins 0,80.
- Seuil 0,25 pour l'année même, 0,23 pour l'année suivante.

> Yaya, 1:15. Le seuil n'est jamais choisi sur le test.

---

# Test 1995-2014 : 9 crises sur 10, trop d'alertes

![](../rapport/figures/resultats_test.png)

- Rappel **0,875 l'année même et 0,90 l'année suivante** : objectif tenu.
- Mais **110 et 136 fausses alertes** sur 218 années calmes, année même et année suivante.
- La règle détecte autant de crises avec 10 fausses alertes (F1 0,82).
- Débuts de crise : **0 sur 5 l'année même, 1 sur 5 l'année suivante**.
- Isolation Forest : repère les années inhabituelles à partir de neuf indicateurs, sans utiliser la cible.

> Awa, 1:15. 35 des 40 crises continuent une crise en cours : la règle les voit aussi.

---

# Le modèle a surtout appris que les crises durent

![](../rapport/figures/poids_logistique.png)

- Le plus gros poids : **la crise en cours**. Le modèle a appris la persistance.
- Les signes de stress poussent vers la crise : défaut extérieur, change, crises passées.
- Côte d'Ivoire : 5 fausses alertes autour de la **dévaluation de 1994**.

> Awa, 1:15. Les niveaux par pays (Égypte, Kenya) expliquent une partie des fausses alertes.

---

# Peu de débuts de crise, des erreurs qui coûtent

- 94 crises en tout, **5 débuts de crise** dans le test.
- Données anciennes, change imputé (Côte d'Ivoire après 1999), un seul pays de l'UEMOA.
- Isolation Forest : AUC 0,50 en validation. Une crise n'est pas une année atypique.
- **Crise manquée** : épargnants et économie lésés.
- **Fausse alerte** : panique possible, pays jugés fragiles à tort (Kenya, Égypte, Algérie).

> Awa, 1:00. Corrélation, pas causalité.

---

# Un signal parmi d'autres, pas un décideur

**Notre modèle détecte 9 crises sur 10, mais ne fait pas mieux que la règle « comme l'an dernier » : il ne voit pas venir les débuts de crise.**

- Ne pas l'utiliser seul : un signal parmi d'autres, avec un jugement humain.
- Toujours le comparer à la règle simple.
- Collecter des données plus fréquentes et bancaires, sur plus de pays de l'UEMOA.
- Application : https://crises-bancaires-afrique.streamlit.app/

> Awa, 0:30. Puis démonstration de l'application par Yaya (2 minutes, bonus).

---

# Secours : chiffres du test (1995-2014)

| Test, 40 crises | Détectées | Fausses alertes | Rappel | Précision | F1 | AUC |
|---|---|---|---|---|---|---|
| **Année même** | | | | | | |
| Logistique (seuil 0,25) | 35 | 110 | 0,875 | 0,24 | 0,38 | 0,85 |
| Règle « comme l'an dernier » | 35 | 10 | 0,875 | 0,78 | 0,82 | 0,92 |
| Isolation Forest | 26 | 42 | 0,65 | 0,38 | 0,48 | 0,79 |
| **Année suivante** | | | | | | |
| Logistique (seuil 0,23) | 36 | 136 | 0,90 | 0,21 | 0,34 | 0,84 |
| Règle « comme l'an dernier » | 35 | 10 | 0,875 | 0,78 | 0,82 | 0,92 |
| Isolation Forest | 33 | 91 | 0,825 | 0,27 | 0,40 | 0,78 |

> À montrer seulement si le jury demande les chiffres exacts.
