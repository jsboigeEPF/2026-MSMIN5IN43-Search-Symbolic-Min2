# Analyse expérimentale B1

## Protocole

Les quatre configurations reçoivent le même graphe pour chaque triplet taille, seuil et graine. Les positions sont tirées uniformément dans un carré de côté 100. Le seuil détermine quelles paires sont adjacentes. La densité effectivement observée est enregistrée avec le nombre d’arêtes.

| Profil | Sommets | Seuils | Graines | Budget global par essai CP-SAT | Instances |
|---|---|---|---|---:|---:|
| Rapide | 10, 20 | 18, 60 | 9, 17 | 0,15 s | 8 |
| Complet | 10, 20, 50, 100 | 18, 35, 60 | 9, 17, 29 | 0,50 s | 36 |

Le profil complet couvre des densités de 0,022 à 0,178 pour le seuil 18, de 0,178 à 0,378 pour le seuil 35 et de 0,467 à 0,789 pour le seuil 60. Les deux configurations utilisent un seul fil CP-SAT et les mêmes réglages, à l’exception des contraintes explicites de symétrie du modèle. Leur ordre d’exécution alterne d’une instance à l’autre. Les temps CP-SAT incluent DSATUR, la construction des modèles successifs et les vérifications internes. Les temps des heuristiques mesurent la coloration seule. La génération du graphe, la vérification externe du benchmark, l’export et le tracé sont hors chronométrage individuel.

Exécution sous Windows 11 AMD64, processeur Intel identifié comme famille 6, modèle 154, révision 3, avec 16 processeurs logiques visibles. Versions utilisées : Python 3.12.4, NetworkX 3.4.2, OR-Tools 9.12.4544, Matplotlib 3.10.1 et pytest 8.3.5. Le profil rapide a pris 0,21 s pour la boucle expérimentale, le complet 10,34 s, hors export et tracé.

Pour une coloration utilisant `f` fréquences, l’écart absolu vaut `f − k*` et l’écart relatif vaut `(f − k*) / k*`. Si aucune configuration ne prouve `k*`, les deux champs restent vides. Une preuve peut servir de référence aux quatre configurations, tandis que le statut de chaque essai reste individuel.

## Résultats du profil complet

| Méthode | Temps médian (ms) | Fréquences médianes | Preuves sur 36 | Au-dessus de l’optimum sur 31 cas documentés | Écart maximal observé |
|---|---:|---:|---:|---:|---:|
| Glouton | 0,094 | 8,5 | — | 14 | +3 |
| DSATUR | 0,290 | 8,5 | — | 2 | +1 |
| CP-SAT sans coupes | 26,420 | 8,5 | 29 | 0 | 0 |
| CP-SAT avec coupes | 26,613 | 8,5 | 30 | 0 | 0 |

Les 144 colorations ont été contrôlées individuellement et totalisent zéro conflit. Pour DSATUR, les deux écarts observés sont d’une fréquence, soit 10 % dans les deux cas, sur les instances `n20-s60-g9` et `n50-s35-g9`. Une preuve issue d’au moins une configuration est disponible pour 31 graphes. Sur les cinq autres, le benchmark conserve les colorations et les bornes, avec des écarts indéterminés.

| Sommets | Preuves sans / avec coupes | Temps médian sans coupes (ms) | Temps médian avec coupes (ms) |
|---:|---:|---:|---:|
| 10 | 9 / 9 sur 9 | 3,216 | 1,565 |
| 20 | 8 / 9 sur 9 | 7,735 | 14,451 |
| 50 | 7 / 7 sur 9 | 80,454 | 85,814 |
| 100 | 5 / 5 sur 9 | 369,182 | 443,810 |

## Interprétation

Le glouton suit l’ordre d’insertion et obtient la plus petite durée médiane. DSATUR privilégie les sommets dont les voisins imposent déjà le plus de couleurs distinctes. Sur les 31 graphes d’optimum connu, cette sélection dynamique ramène le nombre d’écarts positifs de 14 à 2, pour une durée médiane qui reste sous la milliseconde. La médiane du nombre de fréquences sur les 36 graphes vaut pourtant 8,5 dans les deux cas. Les comparaisons par instance révèlent les différences de qualité.

DSATUR donne à CP-SAT une première coloration valide et une borne supérieure dès le début. La dichotomie peut donc se limiter aux palettes inférieures et garder cette coloration si le temps manque. Le protocole utilise cette même initialisation pour les deux variantes. Il ne chiffre pas le gain temporel par rapport à une recherche initialisée autrement.

Les deux configurations ont trouvé le même nombre de fréquences sur les 36 graphes. Elles ont toutes deux prouvé l’optimum sur 28 graphes. Deux preuves sont propres à la variante avec coupes et une à la variante sans coupes. Le delta médian apparié, temps avec moins temps sans, vaut **+6,93 ms**. L’intérêt des coupes dépend ici de l’instance : le profil complet compte une preuve supplémentaire avec coupes, alors que le temps médian apparié augmente. Les deux variantes ont prouvé les huit optima du profil rapide.

Le seuil résume la propagation par une distance isotrope. Il ignore les bâtiments, le relief, les puissances, les antennes et les interférences entre bandes proches. Ces résultats portent sur une famille géométrique synthétique et trois graines par combinaison taille-seuil dans le profil complet. Chaque configuration est chronométrée une seule fois par graphe sur cette machine. La charge système et le budget mural peuvent modifier les temps ou le nombre de preuves, en particulier près de l’échéance. Le sous-ensemble des graphes dont l’optimum est connu peut favoriser les cas plus faciles.

## Reproduction et sorties

Depuis `groupe-g09/`, après installation des dépendances du README.

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'outputs/matplotlib'
.\.venv\Scripts\python.exe -m src.benchmark --mode rapide
.\.venv\Scripts\python.exe -m src.benchmark --mode complet
.\.venv\Scripts\python.exe -m pytest -q --basetemp outputs/pytest-phase4
```

Les fichiers locaux dans `outputs/rapide/` et `outputs/complet/` contiennent les mesures (`mesures.csv`), les comparaisons appariées (`coupes.csv`), les paramètres et agrégats (`synthese.json`), ainsi que cinq figures. Les graphiques de temps incluent les essais sans preuve. Les figures et exports sont regénérables et ignorés par Git.

L’audit du moteur a relancé ses 43 tests avec succès. La suite intégrant le benchmark a réussi avec **53 tests**. Matplotlib a émis des avertissements de dépréciation liés à pyparsing pendant le test d’export. Les cinq PNG attendus ont été générés dans chacun des deux profils.
