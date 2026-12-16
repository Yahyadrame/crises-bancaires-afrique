# Plan du rapport et des diapositives (#19)

Le plan du rapport est imposé par le sujet. Les textes viennent du carnet final, de `docs/` et de `rapport/contexte_bceao_uemoa.md`. Maniang assemble ; chacun relit la partie qui vient de lui.

## Rapport (8 à 12 pages hors annexes)

Source : `rapport/rapport.md`. PDF : `livrables/sujet7_rapport.pdf`.

| Section | Contenu | Vient de | Relecture |
|---|---|---|---|
| Page de titre | sujet, membres, liens du dépôt et de l'application (exigé pour le bonus) | README | Yaya |
| 1. Contexte et question | BCEAO, UEMOA, question métier et d'apprentissage, métrique, organisation du projet | `contexte_bceao_uemoa.md`, fiche de cadrage | Awa |
| 2. Données et exploration | source, dictionnaire, déséquilibre, calendrier, indicateurs, persistance, `systemic_crisis` | carnet, partie 1 | Maniang |
| 3. Préparation | nettoyage, décalages, log signé, Pipeline, découpage, contrôles de fuite, période | carnet, partie 1 | Maniang |
| 4. Modèles et protocole | protocole, références, cinq modèles, réglage, seuil, Isolation Forest | carnet, parties 2 et 3, `protocole.md` | Yaya |
| 5. Résultats | test, matrice de confusion, débuts de crise, pays non vu | carnet, partie 3 | Awa |
| 6. Interprétation, limites, éthique | poids de la logistique, erreurs par pays, Côte d'Ivoire, Isolation Forest, limites, éthique | carnet, partie 3 | Awa |
| 7. Conclusion et recommandations | message principal, livrables et application, quatre recommandations | carnet, partie 3 | tous |
| Annexes | fiche de contribution, déclaration d'usage de l'IA, sources, reproduire | `decisions.md`, historique GitHub | tous |

## Diapositives (12 diapositives, 12 minutes)

Contenu et notes : `slides/diapositives.md`. PowerPoint animé : `livrables/sujet7_diapositives.pptx`, construit par `slides/construire_pptx.js` ; PDF exporté depuis PowerPoint : `livrables/sujet7_diapositives.pdf`.

Message principal, sur la première et la dernière diapositive : le modèle détecte 9 crises sur 10, mais ne fait pas mieux que la règle « comme l'an dernier », car il ne voit pas venir les débuts de crise.

| N° | Diapositive | Qui parle | Durée |
|---|---|---|---|
| 1 | Titre et message principal | Maniang | 0:30 |
| 2 | Question et enjeu | Maniang | 0:45 |
| 3 | Données | Maniang | 1:00 |
| 4 | Trois pièges dans les données | Maniang | 1:00 |
| 5 | Préparation et Pipeline | Maniang | 1:00 |
| 6 | Protocole : découpage dans le temps | Yaya | 1:00 |
| 7 | Références et modèles | Yaya | 1:30 |
| 8 | Réglage et seuil | Yaya | 1:15 |
| 9 | Résultats sur le test | Awa | 1:15 |
| 10 | Ce que le modèle a appris | Awa | 1:15 |
| 11 | Limites et éthique | Awa | 1:00 |
| 12 | Conclusion et recommandations | Awa | 0:30 |

Total : 12 minutes, environ 4 minutes par personne. Démonstration de l'application après la présentation (2 minutes, bonus) : Yaya.

## Répétition chronométrée (#23)

- Une répétition complète, chronomètre en main, avant le dépôt.
- Noter le temps réel de chaque partie ici, puis couper ce qui dépasse.
- Le jury peut demander à n'importe qui de présenter une autre partie : chacun répète au moins une partie qui n'est pas la sienne.

| Date | Maniang | Yaya | Awa | Total | À changer |
|---|---|---|---|---|---|
| | | | | | |

## Régénérer les PDF

Depuis la racine du dépôt, avec `reportlab` installé en plus du `requirements.txt` :

```
python rapport/figures.py
python rapport/construire_pdf.py
```
