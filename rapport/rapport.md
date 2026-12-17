% titre: Anticiper les crises bancaires en Afrique
% sous-titre: Un signal d'alerte précoce sur 13 pays africains, de 1860 à 2014
% projet: Projet de fin de module · Apprentissage automatique · Sujet 7
% universite: Université Assane Seck de Ziguinchor
% ufr: UFR TS · Département Informatique
% formation: Master 2 · Année universitaire 2025-2026
% membre: Yaya Drame | modélisation
% membre: Maniang Dieng | données, rapport et diapositives
% membre: Awa Yombe Mané | évaluation
% application: https://crises-bancaires-afrique.streamlit.app/
% depot: https://github.com/Yahyadrame/crises-bancaires-afrique
% carnet: livrables/sujet7_carnet.ipynb

```chiffres
0,90 | rappel à un an | 36 des 40 crises de 1995-2014 détectées
136 | fausses alertes à un an | contre 10 pour la règle « comme l'an dernier »
1 sur 5 | débuts de crise vus | les 35 autres crises continuaient celle de l'année d'avant
0,84 | AUC à un an | la règle simple atteint 0,92
```

```encadre
**En bref.** Une régression logistique détecte 9 crises bancaires sur 10, un an à l'avance, sur 13 pays africains entre 1995 et 2014. Elle ne fait pourtant pas mieux que la règle « même état que l'an dernier » et ne voit presque aucun début de crise. Avec ces indicateurs annuels, le modèle reconnaît une crise en cours ; il ne l'anticipe pas.
```

```encadre
**Recommandation.** Utiliser ce modèle comme un signal parmi d'autres, toujours comparé à la règle simple et accompagné d'un jugement humain, puis l'enrichir de données trimestrielles, bancaires et de pays de l'UEMOA.
```

# 1. Contexte et question

## 1.1 Le problème

Une crise bancaire survient quand des banques font faillite ou ne peuvent plus faire face à leurs engagements. Les épargnants retirent leur argent, le crédit se raréfie et l'État doit souvent intervenir. Les effets dépassent le secteur bancaire : l'activité ralentit et les dépôts peuvent être perdus.

Une alerte donnée pendant la crise arrive trop tard. Une alerte donnée un an avant laisse aux autorités le temps d'agir.

## 1.2 Les acteurs

Dans l'UEMOA, la BCEAO conduit la politique monétaire et participe à la surveillance du système bancaire. La Commission Bancaire de l'UMOA, présidée par le Gouverneur de la BCEAO, contrôle les banques et les établissements financiers. Les huit pays de l'union partagent le franc CFA. Pour ces institutions, un signal d'alerte précoce fondé sur des indicateurs simples a de la valeur.

## 1.3 La question

**Question métier.** À partir d'indicateurs macroéconomiques simples, peut-on prévenir une crise bancaire assez tôt pour que les autorités agissent ?

**Question d'apprentissage.** Prédire `banking_crisis` (crise ou non) pour un pays, d'abord pour l'année même, puis pour l'année suivante. C'est une classification binaire déséquilibrée sur des données de panel : une ligne est un pays et une année.

**Métrique.** Une crise manquée coûte plus cher qu'une fausse alerte. La métrique principale est donc le **rappel** de la classe « crise ». Le **F1** et la **précision** mesurent le prix payé en fausses alertes. L'**AUC ROC** compare les modèles sans dépendre du seuil. L'exactitude n'est jamais utilisée : un modèle qui répond toujours « pas de crise » aurait 91 % d'exactitude et un rappel nul.

## 1.4 Périmètre

Le jeu couvre 13 pays africains. Un seul est membre de l'UEMOA : la Côte d'Ivoire. Le modèle est donc un exercice de prévision sur un échantillon africain, pas un outil prêt pour la BCEAO.

## 1.5 Organisation du projet

Le travail est réparti en trois rôles : données (Maniang Dieng), modélisation (Yaya Drame) et évaluation (Awa Yombe Mané). Tout se passe dans un dépôt GitHub commun.

- **Cadrage.** La fiche de cadrage (`docs/fiche_cadrage.md`) fixe la question, les données, la métrique et les difficultés prévues : déséquilibre, fuite par `systemic_crisis`, ordre du temps, pays non vus.
- **Une tâche, une issue.** Le projet est découpé en 27 issues, avec un responsable par tâche. Chaque tâche a sa branche et sa pull request.
- **Relecture croisée.** Avant chaque fusion, un autre membre relit la pull request. Pour un carnet, il le rouvre dans Colab, le réexécute en entier et vérifie les chiffres. Personne ne pousse directement sur la branche principale.
- **Décisions écrites.** Les choix qui touchent les autres sont notés dans `docs/decisions.md`. Le protocole d'évaluation, dans `docs/protocole.md`, est fixé avant les modèles.
- **Un carnet par partie, puis un carnet final.** Données, modélisation et évaluation ont chacune leur carnet. Ils sont réunis dans `livrables/sujet7_carnet.ipynb`, qui s'exécute de bout en bout.

# 2. Données et exploration

## 2.1 Source et variables

Les données viennent de Kaggle, « Africa Economic, Banking and Systemic Crisis Data », extrait de la base Global Crises de Reinhart et Rogoff. Le fichier compte 1 059 lignes et 14 colonnes, pour 13 pays de 1860 à 2014. Il contient 94 années de crise bancaire, soit 8,9 % des lignes. Le carnet télécharge les données lui-même (Kaggle, avec une copie de secours dans le dépôt).

| Variable | Sens | Usage |
|---|---|---|
| `country`, `year` | pays et année | pays encodé ; année pour le découpage |
| `case`, `cc3` | codes du pays | écartées, redondantes |
| `exch_usd` | monnaie locale pour 1 dollar | log signé ; 0 = manquant |
| `inflation_annual_cpi` | inflation annuelle, en % | log signé |
| `domestic_debt_in_default` | défaut sur la dette intérieure | gardée |
| `sovereign_external_debt_default` | défaut sur la dette extérieure | gardée |
| `gdp_weighted_default` | dette en défaut rapportée au PIB | gardée, presque toujours 0 |
| `independence` | pays indépendant | gardée |
| `currency_crises`, `inflation_crises` | crise de change, crise d'inflation | gardées |
| `systemic_crisis` | crise systémique | **exclue** (fuite) |
| `banking_crisis` | crise bancaire | **cible** |

Aucune case n'est vide, mais le fichier a des défauts cachés : 53 taux de change nuls, 4 valeurs 2 dans une variable binaire, et 6 trous dans les séries (54 années manquent pour l'Algérie entre 1885 et 1938). Toute l'exploration se fait sur les années avant 1995 : le test n'est jamais regardé.

## 2.2 Des crises rares et groupées dans le temps

![Figure 1 : lignes et crises bancaires par décennie, avant 1995](figures/decennies.png "0.85")

Avant 1995, il y a 801 lignes et 54 crises, soit 6,7 %. Les crises se concentrent dans les années 1980 et au début des années 1990. Avant 1960, il y a beaucoup d'années mais presque aucune crise. Ce déséquilibre justifie les métriques choisies et l'option `class_weight='balanced'` dans tous les modèles.

![Figure 2 : années observées et crises par pays, avant 1995](figures/calendrier.png "0.95")

Les séries ne commencent pas à la même date : l'Égypte démarre en 1860, la Centrafrique en 1957. Les trous expliquent pourquoi les décalages ne se font qu'entre deux années qui se suivent. La figure montre aussi que les crises durent souvent plusieurs années.

## 2.3 Les indicateurs selon la crise

![Figure 3 : inflation et indicateurs binaires selon qu'il y a crise ou non](figures/indicateurs.png "0.95")

Les années de crise ont une inflation plus élevée. Elles ont aussi plus souvent une crise de change (20 % contre 11 %), une crise d'inflation (24 % contre 12 %) ou un défaut sur la dette extérieure (43 % contre 9 %). Aucun indicateur ne sépare seul les deux classes. L'inflation et le taux de change sont très asymétriques : l'inflation monte à 22 millions de % au Zimbabwe en 2008, alors que sa médiane reste autour de 6 %.

![Figure 4 : inflation et taux de change avant 1995, bruts puis après le log signé](figures/asymetrie.png "0.62")

Bruts, l'inflation et le change sont écrasés près de zéro par quelques valeurs extrêmes (à gauche). Après le log signé, les valeurs s'étalent et gardent leur signe : les déflations restent négatives (à droite). C'est pourquoi la préparation applique ce log aux deux variables (section 3).

Le signal le plus fort est la crise de l'année précédente. Avant 1995, une année de crise est suivie d'une autre dans 37 cas sur 48 (77 %). Une crise nouvelle, après une année calme, n'arrive que 15 fois sur 734 (2 %). La règle « comme l'an dernier » sera donc une référence difficile à battre. Mais elle ne prévoit jamais un début de crise, qui est justement le cas utile.

## 2.4 Crise systémique et crise bancaire

Le sujet demande si l'on peut utiliser `systemic_crisis` pour prédire `banking_crisis`. Avant 1995, 95,6 % des crises systémiques sont des crises bancaires, et 79,6 % des crises bancaires sont systémiques (corrélation 0,86). Utilisée comme prédiction, elle donnerait de très bons scores.

C'est une fuite, pas une qualité. Une crise systémique est une crise bancaire grave, constatée en même temps que la cible, souvent après coup. Au moment de prévenir, elle n'est pas connue. Nous l'avons exclue des variables explicatives.

# 3. Préparation

## 3.1 Nettoyage

- **`currency_crises` égale à 2 (4 lignes).** La variable est binaire et la valeur 2 n'est pas documentée. Deux cas tombent l'année d'un changement de monnaie (Tunisie 1958, Angola 1995). Il s'agit bien de crises de change : nous les ramenons à 1.
- **Taux de change nul (53 lignes).** Un taux nul est impossible. Les zéros concernent la Côte d'Ivoire (1952-1969 et 1999-2014) et le Nigeria (1954-1972). Gardés, ils créent de faux sauts : la Côte d'Ivoire passerait de 0 en 1969 à 278 francs CFA pour un dollar en 1970. Nous les traitons comme manquants, imputés dans le Pipeline.
- **Valeurs extrêmes gardées.** Les hyperinflations du Zimbabwe et de l'Angola et les déflations sont réelles. Un système d'alerte doit savoir les traiter. Le log signé, `signe(x) × log(1 + |x|)`, garde le signe et ramène l'échelle.

Ces transformations se font ligne par ligne, sans rien apprendre des données : elles ne créent pas de fuite.

## 3.2 Variables décalées

Pour une vraie prévision, le modèle ne doit utiliser que ce qui est connu au moment de prévoir. Nous avons construit, pour chaque pays :

- les valeurs de l'année précédente (décalage d'un an) pour tous les indicateurs et pour la crise bancaire ;
- le décalage de deux ans pour le change, l'inflation et la crise ;
- les variations d'une année sur l'autre du change et de l'inflation, en log signé ;
- `crises_3ans`, le nombre d'années de crise parmi les trois précédentes ;
- la cible de l'année suivante, `crise_suivante`.

Le décalage se fait par une jointure sur l'année `year - k` du même pays, pas par un décalage de lignes. Au Nigeria, 1991 manque : un décalage de lignes prendrait 1989 pour « deux ans avant 1992 ». Des contrôles dans le carnet vérifient ces cas.

## 3.3 Pipeline de préparation

Toutes les étapes qui apprennent quelque chose des données sont dans un `Pipeline` scikit-learn avec un `ColumnTransformer`.

| Groupe | Variables | Traitement |
|---|---|---|
| asymétriques | change, inflation et leurs décalages | log signé, médiane avec indicatrice de manque, standardisation |
| continues | variations, `gdp_weighted_default`, `crises_3ans` | médiane, standardisation |
| binaires | défauts, crises de change et d'inflation, crises passées | valeur la plus fréquente |
| pays | `country` | indicatrices ; un pays inconnu donne des zéros |

Après préparation, il y a 41 colonnes. Pour l'année suivante, la crise de l'année en cours devient une variable : elle est connue au moment de prévoir. Pour l'année même, c'est la cible et elle est exclue.

## 3.4 Découpage et contrôles de fuite

Le découpage se fait selon l'**année prédite**, avant toute préparation : apprentissage avant 1995, test de 1995 à 2014. Pour l'année même, cela donne 801 lignes d'apprentissage (54 crises) et 258 lignes de test (40 crises). Pour l'année suivante, 782 lignes d'apprentissage (52 crises) et le même test.

Trois contrôles automatiques dans le carnet vérifient qu'aucune année prédite après 1994 n'entre dans l'apprentissage, que le Pipeline ajusté sur un pli retient bien les médianes de ce pli, et qu'il ne reste aucune valeur manquante après transformation.

## 3.5 Choix de la période

Avant 1960, l'apprentissage contient beaucoup d'années mais seulement 3 crises. Plutôt que de couper à l'intuition, nous avons comparé les deux choix en validation croisée. Avec toute la période, l'AUC de la logistique est de 0,83 pour l'année même, contre 0,73 en partant de 1960 ; pour l'année suivante, 0,81 contre 0,70. Les années anciennes montrent au modèle beaucoup d'années calmes avec de l'inflation et des défauts. Nous gardons donc toute la période.

# 4. Modèles et protocole

## 4.1 Protocole

Le protocole est écrit dans `docs/protocole.md` et appliqué par les trois carnets.

- **Validation croisée temporelle.** Trois plis : on apprend sur tout ce qui précède 1980, 1985 ou 1990, et on valide sur les cinq années suivantes (1980-84, 1985-89, 1990-94). Jamais de KFold aléatoire, qui mélangerait passé et futur. Les plis de validation contiennent 8, 9 et 28 crises pour l'année même, et 8, 9 et 27 pour l'année suivante.
- **Scores.** Rappel, F1 et AUC de la classe crise, en moyenne et écart-type sur les trois plis.
- **Test.** Modèle, hyperparamètres et seuil sont figés avant de toucher au test, utilisé une seule fois.
- **Reproductibilité.** Graine 42 partout.

## 4.2 Modèles de référence

| Référence (validation) | Rappel même | F1 même | AUC même | Rappel suivante | F1 suivante | AUC suivante |
|---|---|---|---|---|---|---|
| Dummy majoritaire | 0,00 | 0,00 | 0,50 | 0,00 | 0,00 | 0,50 |
| Dummy stratifié | 0,02 | 0,04 | 0,51 | 0,03 | 0,04 | 0,51 |
| Règle « comme l'an dernier » | 0,70 | **0,74** | 0,82 | 0,71 | **0,74** | 0,83 |
| Logistique équilibrée | 0,64 | 0,51 | **0,83** | 0,62 | 0,55 | 0,81 |

Les Dummy ne détectent rien. La règle « comme l'an dernier » est la référence la plus dure en F1, parce que les crises durent.

## 4.3 Cinq modèles de trois familles

Avec le même Pipeline et les mêmes plis, nous avons comparé un modèle linéaire (régression logistique), un SVM à noyau RBF, un arbre de profondeur 3 et deux ensembles (forêt aléatoire et boosting d'arbres), tous avec des classes équilibrées.

| AUC en validation | Logistique | SVM RBF | Arbre | Forêt | Boosting |
|---|---|---|---|---|---|
| Année même | **0,83** | 0,71 | 0,62 | 0,81 | 0,73 |
| Année suivante | **0,81** | 0,62 | 0,60 | 0,77 | 0,72 |

## 4.4 Réglage des hyperparamètres

Nous avons réglé la logistique (C), la forêt (profondeur, taille des feuilles, nombre de variables) et le boosting (taux d'apprentissage, profondeur, itérations, taille des feuilles) avec `GridSearchCV` sur les plis temporels, en gardant la meilleure AUC moyenne.

| Après réglage | AUC même | F1 même | AUC suivante | F1 suivante |
|---|---|---|---|---|
| Logistique (C = 1) | **0,83 ± 0,06** | 0,51 ± 0,10 | 0,81 ± 0,09 | **0,55 ± 0,12** |
| Forêt aléatoire | 0,82 ± 0,06 | 0,39 ± 0,34 | **0,81 ± 0,05** | 0,47 ± 0,06 |
| Boosting | 0,81 ± 0,05 | **0,52 ± 0,19** | 0,78 ± 0,08 | 0,50 ± 0,27 |

Le réglage aide surtout les ensembles. Les trois modèles sont proches : les écarts sont plus petits que l'écart-type entre plis. Nous retenons la **logistique** : elle est en tête ou à égalité en AUC, son F1 est proche du meilleur sur les deux horizons, et ses poids se lisent. Le sujet demande justement de comparer un modèle interprétable à un ensemble : ici, l'ensemble n'apporte rien de net. Ces scores sont un peu optimistes, car les réglages sont choisis sur les mêmes plis.

## 4.5 Choix du seuil

Au seuil de 0,5, la logistique manque trop de crises. Le seuil est choisi sur les prédictions des trois plis de validation réunis, jamais sur le test. La règle : le meilleur F1 parmi les seuils qui donnent un rappel d'au moins 0,80. Cela donne 0,25 pour l'année même (rappel 0,80, F1 0,59) et 0,23 pour l'année suivante (rappel 0,84, F1 0,61). La valeur 0,80 est un choix du groupe : détecter au moins 4 crises sur 5, au prix de fausses alertes. Sur ces mêmes prédictions, la règle « comme l'an dernier » a un F1 de 0,78 puis 0,79 : même avec ce seuil, la logistique reste derrière elle en validation.

## 4.6 Généralisation à un pays non vu

Pour aller plus loin, nous avons retiré chaque pays à tour de rôle de l'apprentissage (un groupe par pays, `LeaveOneGroupOut`). L'AUC moyenne reste élevée (0,90 puis 0,93 sur les dix pays qui ont des crises) : le modèle classe bien les années d'un pays qu'il n'a jamais vu. Mais au seuil de 0,5, son F1 moyen (0,59 puis 0,58) reste sous celui de la règle (0,68 puis 0,71). Avec 2 à 14 crises par pays, une seule année change beaucoup ces scores.

## 4.7 Isolation Forest

L'Isolation Forest repère les années aux indicateurs inhabituels, sans utiliser la cible. Nous l'avons appliquée à neuf indicateurs (niveaux, défauts, crises de change et d'inflation, variations), dans un Pipeline avec imputation et standardisation, sur les mêmes plis. L'idée : une crise bancaire est-elle une année atypique ? La réponse est en section 6.4.

# 5. Résultats

## 5.1 Le test, utilisé une seule fois

Le test couvre 1995-2014 : 258 lignes, 40 crises et 218 années sans crise.

| Test | Détectées | Manquées | Fausses alertes | Rappel | Précision | F1 | AUC |
|---|---|---|---|---|---|---|---|
| **Année même** | | | | | | | |
| Logistique réglée (seuil 0,25) | 35 | 5 | 110 | **0,875** | 0,24 | 0,38 | 0,85 |
| Règle « comme l'an dernier » | 35 | 5 | 10 | **0,875** | 0,78 | **0,82** | 0,92 |
| Toujours « pas de crise » | 0 | 40 | 0 | 0,00 | 0,00 | 0,00 | 0,50 |
| Isolation Forest | 26 | 14 | 42 | 0,65 | 0,38 | 0,48 | 0,79 |
| **Année suivante** | | | | | | | |
| Logistique réglée (seuil 0,23) | 36 | 4 | 136 | **0,90** | 0,21 | 0,34 | 0,84 |
| Règle « comme l'an dernier » | 35 | 5 | 10 | 0,875 | 0,78 | **0,82** | 0,92 |
| Toujours « pas de crise » | 0 | 40 | 0 | 0,00 | 0,00 | 0,00 | 0,50 |
| Isolation Forest | 33 | 7 | 91 | 0,825 | 0,27 | 0,40 | 0,78 |

![Figure 5 : crises détectées et fausses alertes sur le test](figures/resultats_test.png "0.95")

Matrices de confusion de la logistique réglée :

| Année même | prédit : pas de crise | prédit : crise |
|---|---|---|
| réel : pas de crise | 108 | 110 |
| réel : crise | 5 | 35 |

| Année suivante | prédit : pas de crise | prédit : crise |
|---|---|---|
| réel : pas de crise | 82 | 136 |
| réel : crise | 4 | 36 |

Le modèle tient son objectif de rappel : 35 crises sur 40 l'année même, 36 sur 40 l'année suivante. Il bat largement les Dummy. Mais il déclenche 110 et 136 fausses alertes, et la règle « comme l'an dernier » détecte autant de crises avec seulement 10 fausses alertes. **Sur le test, notre modèle ne fait pas mieux que la règle simple.**

## 5.2 Débuts de crise et crises qui continuent

Sur les 40 crises du test, 35 continuent une crise de l'année précédente. La logistique les détecte toutes, mais la règle aussi. Les 5 autres sont des débuts de crise, le cas vraiment utile. La logistique n'en trouve aucun pour l'année même et un seul pour l'année suivante. La règle n'en trouve aucun, par construction. Avec 5 cas, aucune conclusion solide n'est possible.

# 6. Interprétation, limites et éthique

## 6.1 Ce que le modèle a appris

![Figure 6 : les 12 plus gros poids de la logistique retenue](figures/poids_logistique.png "0.95")

Les poids viennent du Pipeline sauvegardé. Les variables continues sont standardisées, pas les binaires ni les pays : les tailles se comparent donc avec prudence.

- **La crise en cours domine.** Le plus gros poids est la crise de l'année précédente (pour l'année même) ou de l'année en cours (pour l'année suivante). Le modèle a surtout appris la persistance, comme la règle simple.
- **L'indépendance joue sur l'époque.** Elle sépare surtout la période coloniale, presque sans crise, du reste. Toutes les années de validation et de test sont des années d'indépendance : ce poids déplace le niveau de base, il n'explique pas une crise.
- **Les signes de stress poussent vers la crise** : défaut sur la dette extérieure, variation du change, crises de change et d'inflation passées.
- **Les pays ont leur propre niveau.** L'Égypte, le Kenya et la Tunisie poussent vers la crise ; la Zambie, Maurice et le Zimbabwe dans l'autre sens. Ces niveaux sont appris avant 1995.

Quelques signes surprennent : pour l'année même, les crises de change et d'inflation de l'année en cours ont un poids négatif, alors que leurs versions de l'année d'avant ont un poids positif. Ces variables sont liées entre elles et le modèle partage le poids. Ce sont des associations, pas des causes.

## 6.2 Les erreurs

Les fausses alertes se concentrent dans des pays sans crise ou presque sur 1995-2014 : Kenya (19 ans sur 20 pour l'année même), Égypte (18), Algérie (15) et Afrique du Sud (10, puis 19). Ce sont en partie les pays au poids positif de la figure 6 : le niveau appris avant 1995 continue d'alerter alors que la situation a changé. Les crises manquées sont rares (5 puis 4), au Nigeria, à Maurice, au Zimbabwe et en Zambie.

## 6.3 La Côte d'Ivoire, seul pays de l'UEMOA

La Côte d'Ivoire n'a aucune crise bancaire dans le test. Le modèle l'alerte pourtant 5 fois par horizon, presque toujours entre 1994 et 1998 : pendant et après la dévaluation du franc CFA de 1994. Le change passe de 297 à 540 francs CFA pour un dollar, l'inflation atteint 26 %, des crises de change et d'inflation sont notées et la dette extérieure est en défaut. Le modèle réagit à un stress qui ressemble à d'autres crises, sans distinguer une dévaluation d'une crise bancaire. Les probabilités retombent à 0,01 ou 0,02 dès 2001. Mais le change ivoirien est inconnu de 1999 à 2014 et a été imputé : ce calme ne repose pas sur des données de change réelles.

## 6.4 L'Isolation Forest

En validation, l'AUC de l'Isolation Forest est proche du hasard (0,50 puis 0,53) et son F1 dépasse à peine celui de la réponse « toujours crise ». Sur la validation, une crise bancaire n'est donc pas une année atypique dans ces indicateurs. Sur le test, l'AUC monte à 0,79 puis 0,78. Cet écart peut venir du Zimbabwe, qui porte 15 des 40 crises du test avec des hyperinflations très atypiques, et de la part de crises, différente entre validation (24 %) et test (15 %). La méthode est utile pour repérer des années extrêmes, pas comme système d'alerte.

## 6.5 Limites

- **Peu de crises, et surtout peu de débuts de crise** : 94 crises en tout, 5 débuts dans le test.
- **Des plis très différents** : le pli 1990-94 contient 44 % de crises, les deux autres 13 à 15 %.
- **Des données anciennes et hétérogènes** : l'économie de 1870 n'est pas celle de 2000, et les changements de monnaie créent des sauts artificiels du change.
- **Des données manquantes imputées** : 53 taux de change, surtout ivoiriens après 1999.
- **Un seul pays de l'UEMOA** parmi les 13.
- **Corrélation et non causalité.**

## 6.6 Éthique

- **Une crise manquée** pénalise les épargnants et l'économie. C'est pourquoi nous avons privilégié le rappel.
- **Une fausse alerte** a aussi un coût : surveillance inutile, et risque de panique ou de méfiance des investisseurs si l'alerte devient publique. Notre modèle en produit beaucoup, concentrées sur quelques pays (Kenya, Égypte, Algérie, Afrique du Sud) qui pourraient être jugés fragiles à tort.
- **Un biais de représentation** : le modèle apprend surtout de pays à crises longues et d'époques anciennes, et très peu de l'UEMOA.

# 7. Conclusion et recommandations

## 7.1 Ce que nous retenons

Nous avons construit une chaîne complète et sans fuite : données nettoyées, variables décalées, Pipeline, validation croisée dans le temps, seuil choisi sur la validation, test utilisé une fois. Le modèle retenu, une régression logistique, détecte 9 crises sur 10 sur 1995-2014. **Mais il ne fait pas mieux que la règle « comme l'an dernier »**, et il ne voit pas venir les débuts de crise : 1 sur 5 au mieux. Ce résultat négatif est notre principal enseignement : avec ces indicateurs annuels, le modèle reconnaît une crise en cours, il ne l'anticipe pas.

## 7.2 Livrables et application

- **Le carnet final**, `livrables/sujet7_carnet.ipynb`, refait tout le travail dans Colab : il télécharge les données, les prépare, entraîne et règle les modèles, choisit le seuil et évalue sur le test.
- **Le Pipeline retenu**, `livrables/pipeline_logistique.joblib`, garde les deux régressions logistiques (année même et année suivante) avec leurs variables, leurs seuils (0,25 et 0,23) et la version de scikit-learn. Le carnet vérifie que le fichier rechargé donne exactement les mêmes probabilités.
- **L'application Streamlit** (bonus), en ligne sur https://crises-bancaires-afrique.streamlit.app/, charge ce Pipeline sans le réentraîner. On choisit un pays, une année et l'horizon. Les indicateurs de l'année se remplissent avec les données et restent modifiables, dans les bornes observées : on peut simuler, par exemple, une inflation plus forte. L'application recalcule les variables comme le carnet, puis affiche la probabilité de crise, le seuil et l'alerte. Sans modification, elle donne aussi la crise réellement observée ; avec, elle précise que c'est une simulation. Elle prévient que les années avant 1995 ont servi à l'apprentissage. Sans modification du formulaire, elle donne les mêmes probabilités que le Pipeline sur les 2 118 combinaisons de pays, d'année et d'horizon.
- **Le README** du dépôt résume l'objectif, les résultats et les livrables.

![Figure 7 : l'application pour l'Algérie en 2014 : à gauche le choix et un indicateur modifiable, à droite le résultat, une alerte à 46 % sans crise observée](images/application.png "0.9")

## 7.3 Recommandations au commanditaire

1. Ne pas utiliser ce modèle seul pour décider. Il reste un signal parmi d'autres, avec un jugement humain.
2. Toujours le comparer à la règle « même état que l'an dernier », qu'il ne bat pas sur notre test.
3. Collecter des données plus récentes, plus fréquentes (trimestrielles) et sur plus de pays de l'UEMOA, avec des indicateurs bancaires (crédit, dépôts, liquidité), pour mieux repérer les débuts de crise.
4. Avant tout usage, documenter le seuil choisi (rappel d'au moins 0,80) et son coût en fausses alertes.

\newpage

# Annexe A. Fiche de contribution

Les tâches viennent des issues et des pull requests du dépôt. Chaque membre a aussi relu les pull requests des autres. Les parts ont été validées par les trois membres et totalisent 100 %. Chacun signe sa ligne.

| Membre | Rôle | Tâches réalisées | Part (%) | Signature |
|---|---|---|---|---|
| Yaya Drame | Modélisation | dépôt et carnet socle (#1) ; modèles de référence (#10) ; cinq modèles (#11) ; réglage (#12) ; pays non vu (#18) ; carnet final et Pipeline sauvegardé (#20) ; README (#25) ; application Streamlit (#27) | 33 | Yaya Drame |
| Maniang Dieng | Données, rapport et diapositives | téléchargement et dictionnaire (#3) ; exploration (#4) ; lien `systemic_crisis` (#5) ; nettoyage et période (#6) ; variables décalées (#8) ; Pipeline de préparation (#9) ; plan, rapport et diapositives (#19, #21, #23) | 34 | Maniang Dieng |
| Awa Yombe Mané | Évaluation | fiche de cadrage (#2) ; contexte BCEAO et UEMOA (#7) ; protocole d'évaluation (#13) ; Isolation Forest (#14) ; seuil (#15) ; évaluation finale (#16) ; interprétation, limites et éthique (#17) | 33 | Awa Yombe Mané |

# Annexe B. Déclaration d'usage de l'IA générative

Le sujet autorise l'IA générative comme aide, à condition de la déclarer : l'outil, les usages et des exemples de requêtes.

**Outil.** Le groupe a utilisé un seul outil d'IA générative : **Claude**, d'Anthropic. Aucun autre outil d'IA n'a été utilisé.

**Usages.**

- Relire les pull requests et vérifier les chiffres du rapport contre les sorties du carnet.
- Aider à écrire le code de la partie données : nettoyage, variables décalées, Pipeline de préparation.
- Aider à rédiger et mettre en page le rapport et les diapositives, et écrire les scripts qui les produisent (`rapport/construire_pdf.py`, `slides/construire_pptx.js`).

**Exemples de requêtes** (corrigées des fautes de frappe) :

- « Fais les revues des pull requests ouvertes et les retours. »
- « Refais le design du rapport, avec une page de garde et le logo de l'université. »
- « Fais un rapport qui couvre chaque partie du projet. »
- « Refais les diapositives en PowerPoint animé, avec une page de garde qui se démarque. »
- « Mets à jour le rapport selon les commentaires de Yaya. »

**Ce qui reste au groupe.** Les choix de méthode (protocole, seuil, modèle retenu) sont ceux du groupe. Chaque chiffre du rapport a été vérifié dans les sorties du carnet, et chaque partie a été relue par un autre membre.

# Annexe C. Sources

- Données : Africa Economic, Banking and Systemic Crisis Data, Kaggle. https://www.kaggle.com/datasets/chirin/africa-economic-banking-and-systemic-crisis-data
- Reinhart, C. M. et Rogoff, K. S. (2009). *This Time Is Different: Eight Centuries of Financial Folly*. Princeton University Press.
- BCEAO, mission et composition de la Commission Bancaire. https://www.bceao.int/fr/content/mission-et-composition
- Commission Bancaire de l'UMOA, missions et objectifs. https://cb-umoa.org/fr/missions-et-objectifs
- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825-2830.
- Liu, F. T., Ting, K. M. et Zhou, Z.-H. (2008). Isolation Forest. *IEEE International Conference on Data Mining*, 413-422.

# Annexe D. Reproduire les résultats

- Ouvrir `livrables/sujet7_carnet.ipynb` dans Colab, puis « Exécution > Redémarrer la session et tout exécuter ». Les données se téléchargent seules.
- Le Pipeline retenu est dans `livrables/pipeline_logistique.joblib` (scikit-learn 1.10.0). Avant de le recharger, définir `log_signe` dans `__main__`, comme dans `app/app.py`.
- Les décisions du groupe sont dans `docs/decisions.md`, le protocole dans `docs/protocole.md`.
- Ce rapport et les diapositives se régénèrent avec `python rapport/figures.py` puis `python rapport/construire_pdf.py`.
