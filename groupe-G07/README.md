# Othello — Self-play et MCTS

## Groupe

G07 (membre unique).

| Membre | Contribution principale |
|---|---|
| @Shinigamy12 | Ensemble du projet |

## Sujet

- **Identifiant du catalogue :** A3 — Self-play et MCTS : apprendre un jeu de plateau par auto-affrontement (jeu choisi : Othello)
- **Problématique :** un agent peut-il apprendre à jouer à Othello en jouant contre lui-même, sans connaissance du jeu au-delà des règles, et où se situe-t-il face à une recherche alpha-beta guidée par une évaluation écrite à la main, à budget de calcul égal ?
- **MVP :**
  - un moteur Othello testé et un vérificateur indépendant qui rejoue chaque partie ;
  - deux baselines (aléatoire, glouton), alpha-beta, MCTS UCT pur, et un MCTS guidé par une politique apprise en self-play ;
  - un tournoi round-robin à temps égal avec classement Elo ;
  - une analyse des coups (notebook) et une démo jouable en terminal, avec un plan B.

## Architecture

```text
src/
├── demo.py         # démo terminal : humain/agent, relecture (plan B)
├── jeu/            # règles et déroulement d'une partie
│   ├── othello.py      moteur : état immuable, coups légaux, passe, fin, score
│   └── partie.py       interface Agent et boucle jouer_partie
├── agents/         # un fichier par famille d'agents
│   ├── baselines.py    aléatoire, glouton
│   ├── alphabeta.py    negamax alpha-beta + évaluation heuristique
│   ├── mcts.py         MCTS UCT pur (rollouts aléatoires)
│   └── mcts_politique.py  MCTS guidé par la politique apprise (expansion + rollouts)
├── apprentissage/  # self-play
│   ├── politique.py    softmax linéaire (classe de symétrie de la case + pions retournés)
│   └── selfplay.py     boucle génération -> vérification -> entraînement -> sauvegarde
├── verification/   # contrôle indépendant (n'importe pas le moteur)
│   └── verificateur.py
└── experiences/    # scripts de mesure reproductibles
    ├── bench_alphabeta.py
    ├── bench_mcts.py
    ├── bench_selfplay.py
    └── tournoi.py      round-robin à temps égal, Elo, analyse des coups
tests/              # pytest, un fichier par module
notebooks/          # analyse.ipynb (livré exécuté)
demo/               # partie_secours.json pour le plan B
slides/             # slides de soutenance (PDF)
data/politiques/    # politiques gen_k.npz + journal.json (générés, non commités)
data/tournoi/       # parties.json du tournoi (généré, non commité)
```

Les imports partent de la racine du projet (`from src.jeu.othello import ...`) ; les scripts se lancent depuis `groupe-G07/` avec `python -m src.<dossier>.<script>`.

## Installation

Python 3.14, depuis le dossier `groupe-G07/` :

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Windows ; sous Linux/macOS : .venv/bin/python
```

Le projet n'utilise aucun service externe : `.env.example` est vide et aucun `.env` n'est nécessaire. Aucun GPU ni accès réseau n'est requis une fois les dépendances installées.

## Utilisation

Toutes les commandes se lancent depuis `groupe-G07/` (sous Linux/macOS, remplacer `.venv/Scripts/python` par `.venv/bin/python`).

**Démo (terminal)**

```bash
.venv/Scripts/python -m src.demo                                      # vous (Noir) contre alpha-beta, 6x6
.venv/Scripts/python -m src.demo --noir alphabeta --blanc mcts_appris --pause 0.5   # agent contre agent
.venv/Scripts/python -m src.demo --n 8 --blanc mcts --temps 1         # 8x8 contre MCTS pur
.venv/Scripts/python -m src.demo --rejouer demo/partie_secours.json   # plan B : relecture, aucun calcul
```

Agents disponibles : `humain`, `aleatoire`, `glouton`, `alphabeta`, `mcts`, `mcts_appris`. Le coup se tape sous la forme `d3` ; `q` abandonne. `mcts_appris` utilise la dernière politique de `data/politiques/` et exige la même taille de plateau (6×6). `--enregistrer fichier.json` sauve la partie, et chaque partie terminée est validée par le vérificateur.

**Reproduire les résultats** (dans cet ordre, environ 35 min au total)

```bash
.venv/Scripts/python -m src.experiences.bench_alphabeta --parties 100
.venv/Scripts/python -m src.experiences.bench_mcts --parties 40
.venv/Scripts/python -m src.apprentissage.selfplay --generations 4 --parties 40 --iterations 200
.venv/Scripts/python -m src.experiences.bench_selfplay --parties 40
.venv/Scripts/python -m src.experiences.tournoi --parties 40 --temps 0.05
.venv/Scripts/python -m jupyter nbconvert --to notebook --execute --inplace notebooks/analyse.ipynb
```

Le notebook `notebooks/analyse.ipynb` est livré exécuté. Il trace la progression du self-play, le classement Elo, la matrice des scores, le respect du budget de temps, le comportement des agents et l'effet du temps par coup sur le classement. Il cherche aussi les sacrifices et analyse les défaites d'alpha-beta. Il relit les fichiers de `data/` produits par le self-play et le tournoi.

## Tests

```bash
.venv/Scripts/python -m pytest -q
```

Résultat actuel : **64 tests passent** (environ 15 s). Ils couvrent :

- moteur et vérificateur : position initiale, retournements multi-directions, coups illégaux, passe obligatoire et passe interdite, fin de partie et match nul, et 430 parties aléatoires (4×4, 6×6, 8×8) rejouées par le **vérificateur indépendant** (`src/verification/verificateur.py`, écrit sans importer le moteur) qui doit être d'accord avec le moteur sur chaque coup et sur le score final. Le vérificateur est lui-même testé sur des parties falsifiées (coup illégal, passe injustifiée, mauvais score, partie inachevée) ;
- alpha-beta : l'élagage donne la même valeur que negamax sans coupure, le gain immédiat est trouvé, le budget de temps est respecté ;
- MCTS : le coup choisi est gagnant sur des fins de partie 4×4 résolues exactement, et les résultats sont reproductibles ;
- self-play : la distribution renvoyée par la politique est valide, l'entraînement apprend le coin sur une cible synthétique, et les parties de self-play sont vérifiées ;
- tournoi : Elo (symétrie, écart attendu, agent sans victoire), intervalles de Wilson, round-robin à couleurs alternées ;
- démo : une partie humain contre agent avec saisies invalides, l'enregistrement puis la relecture d'une partie, et la validité de la partie de secours livrée.

## Résultats et évaluation

### Alpha-beta (référence)

Reproduire : `.venv/Scripts/python -m src.experiences.bench_alphabeta --parties 100` (graines fixées, chaque partie validée par le vérificateur).

Taux de victoire en 6×6, 100 parties par ligne, couleurs alternées (nul = ½ point) :

| Agent | vs aléatoire | vs glouton | temps moyen / partie |
|---|---|---|---|
| alpha-beta p=1 | 90 % | 79 % | 0,01 s |
| alpha-beta p=2 | 96 % | 90 % | 0,02 s |
| alpha-beta p=3 | 93 % | 94 % | 0,07 s |
| glouton (repère) | 66 % | – | – |

Nœuds visités, somme sur 10 positions aléatoires (mêmes positions pour les trois variantes) :

| Plateau | Profondeur | Sans élagage | Élagage | Élagage + tri | Gain total |
|---|---|---|---|---|---|
| 6×6 | 2 | 529 | 297 | 267 | ×2,0 |
| 6×6 | 3 | 3 857 | 1 431 | 1 214 | ×3,2 |
| 6×6 | 4 | 28 631 | 4 770 | 3 826 | ×7,5 |
| 8×8 | 2 | 1 145 | 618 | 454 | ×2,5 |
| 8×8 | 3 | 11 060 | 3 390 | 1 876 | ×5,9 |
| 8×8 | 4 | 145 285 | 21 517 | 9 155 | ×15,9 |

Lecture : l'élagage ne change jamais la valeur trouvée (vérifié par les tests) et son gain croît avec la profondeur ; le tri « coins d'abord » double encore le gain en 8×8. Contre l'aléatoire, p=3 n'est pas meilleur que p=2 (93 % contre 96 %, écart dans le bruit de 100 parties) : un adversaire aléatoire ne joue pas les réponses que la recherche anticipe. Contre le glouton, la force croît bien avec la profondeur.

### MCTS UCT pur

Reproduire : `.venv/Scripts/python -m src.experiences.bench_mcts --parties 40` (une graine par partie, chaque partie validée par le vérificateur ; ~10 min).

Taux de victoire en 6×6, 40 parties par case, couleurs alternées (nul = ½ point) :

| Itérations / coup | vs aléatoire | vs glouton | vs alpha-beta p=2 | temps moyen / partie |
|---|---|---|---|---|
| 50 | 96 % | 92 % | 30 % | 0,2 s |
| 200 | 100 % | 100 % | 57 % | 0,6 s |
| 800 | 100 % | 100 % | 65 % | 2,2 s |

Effet de la constante d'exploration `c` (200 itérations, vs glouton) : 100 %, 99 %, 100 %, 100 % pour c = 0,25 / 0,7 / 1,41 / 2,5.

Lecture : sans aucune connaissance d'Othello, le MCTS dépasse le glouton dès 200 itérations et prend le dessus sur alpha-beta p=2 entre 200 et 800 itérations — mais en coûtant environ 100 fois plus de temps par partie (2,2 s contre 0,02 s). La comparaison à temps égal est faite à l'étape 5. La mesure de `c` contre le glouton est saturée (le glouton est trop faible pour départager les valeurs) : elle ne permet pas de conclure, il faudra la refaire contre un adversaire plus fort.

### MCTS guidé par une politique apprise en self-play

Reproduire (~5 min puis ~9 min) :

```bash
.venv/Scripts/python -m src.apprentissage.selfplay --generations 4 --parties 40 --iterations 200
.venv/Scripts/python -m src.experiences.bench_selfplay --parties 40
```

Entraînement : 4 générations de 40 parties de self-play en 6×6 (200 itérations par coup), soit environ 1 190 positions par génération. Aucune partie n'a été rejetée par le vérificateur. Taux de victoire à budget d'itérations égal (200), 40 parties par case :

| Génération | vs MCTS pur | vs génération précédente | temps moyen / partie |
|---|---|---|---|
| 1 | 51 % | 68 % | 1,3 s |
| 2 | 81 % | 59 % | 1,3 s |
| 3 | 60 % | 51 % | 1,3 s |
| 4 | 64 % | 42 % | 1,4 s |

Contre alpha-beta p=2 : génération 4 64 %, MCTS pur 57 % (même protocole).

Poids appris par la génération 4, par type de case (vu depuis le coin a1), comparés à la table écrite à la main pour alpha-beta :

| Case | a1 (coin) | b1 (case C) | b2 (case X) | c1 (bord) | c2 (intérieur) | pions retournés |
|---|---|---|---|---|---|---|
| Poids appris | +0,74 | −0,43 | −0,32 | −0,08 | +0,09 | +0,24 |
| Table alpha-beta | +100 | −20 | −50 | +10 | +1 | – |

c3 est une case du carré central, occupée dès le départ : elle n'est jamais jouable, et son poids reste à 0.

Pourquoi une température τ = 0,25 : avec des rollouts aléatoires, les visites à la racine sont presque uniformes, et une politique qui les imite telles quelles n'apprend presque rien (essai initial : perte 1,673 → 1,670). La cible est donc visites^(1/τ), renormalisée, comme le τ d'AlphaZero. C'est un choix de réglage, modifiable avec `--temperature`.

Lecture :

- **L'agent retrouve seul les règles de base d'Othello.** Il valorise le coin et pénalise les cases C et X adjacentes. C'est le même signe que la table écrite à la main, mais l'ordre entre C et X diffère : la politique craint plus la case C que la case X.
- **Le gain sur le MCTS pur est réel mais modeste** : 51 à 81 % selon la génération (moyenne ≈ 64 %), et 64 % contre 57 % face à alpha-beta p=2. Ce gain coûte environ 2× plus de temps par partie (1,3 s contre 0,6 s), parce que la politique est évaluée à chaque coup des rollouts. À temps égal, la comparaison reste à faire (étape 5).
- **L'apprentissage plafonne dès la génération 1.** Les poids bougent peu ensuite, la perte ne baisse plus (1,59 → 1,59), et gen k contre gen k-1 tend vers 50 % (68, 59, 51, 42 %). Avec 7 paramètres, la politique a vite appris tout ce qu'elle peut représenter.
- **Bruit** : avec 40 parties, l'intervalle de confiance à 95 % est d'environ ±15 points. Le pic à 81 % (génération 2) et le 42 % (génération 4) ne sont donc pas des écarts significatifs. Seule la tendance « mieux que le MCTS pur » est solide sur l'ensemble des 160 parties.

### Tournoi à budget de temps égal (étape 5)

Reproduire : `.venv/Scripts/python -m src.experiences.tournoi --parties 40 --temps 0.05` (~10 min). Le tournoi est un round-robin en 6×6, 40 parties par paire, couleurs alternées et graines fixées. Les 600 parties ont toutes été validées par le vérificateur. Les agents de recherche ont tous 0,05 s par coup ; aléatoire et glouton jouent instantanément. L'Elo vient d'un modèle de Bradley-Terry ajusté sur tous les résultats, avec la moyenne fixée à 1500 et un intervalle à 95 % par bootstrap.

| Rang | Agent | Elo | IC 95 % | Score | IC 95 % (Wilson) | temps / coup (moy., max) | nœuds ou itérations / coup |
|---|---|---|---|---|---|---|---|
| 1 | alpha-beta | 1949 | 1903 – 2008 | 88 % | 83 – 92 % | 46 ms, 140 ms | 1 240 nœuds |
| 2 | MCTS appris, génération 4 | 1758 | 1709 – 1815 | 69 % | 62 – 75 % | 46 ms, 58 ms | 625 itérations |
| 3 | MCTS appris, génération 1 | 1719 | 1682 – 1762 | 65 % | 58 – 71 % | 46 ms, 54 ms | 666 itérations |
| 4 | MCTS pur | 1654 | 1612 – 1696 | 58 % | 51 – 64 % | 45 ms, 52 ms | 886 itérations |
| 5 | glouton | 1043 | 1011 – 1077 | 15 % | 11 – 21 % | 0 ms | – |
| 6 | aléatoire | 877 | 806 – 933 | 5 % | 3 – 9 % | 0 ms | – |

Score de la ligne contre la colonne :

| | alpha-beta | gén. 4 | gén. 1 | MCTS pur | glouton | aléatoire |
|---|---|---|---|---|---|---|
| alpha-beta | – | 72 % | 86 % | 84 % | 100 % | 100 % |
| gén. 4 | 28 % | – | 55 % | 62 % | 100 % | 100 % |
| gén. 1 | 14 % | 45 % | – | 65 % | 100 % | 100 % |
| MCTS pur | 16 % | 38 % | 35 % | – | 100 % | 100 % |
| glouton | 0 % | 0 % | 0 % | 0 % | – | 75 % |
| aléatoire | 0 % | 0 % | 0 % | 0 % | 25 % | – |

Comportement, sur les coups où l'agent avait le choix :

| Agent | coins pris / partie (sur 4) | cases X jouées coin vide (/100 coups) | coups non gloutons |
|---|---|---|---|
| alpha-beta | 3,13 | 1,3 | 57 % |
| MCTS appris, gén. 4 | 2,40 | 11,0 | 53 % |
| MCTS appris, gén. 1 | 2,33 | 11,1 | 53 % |
| MCTS pur | 1,77 | 13,7 | 53 % |
| glouton | 0,69 | 15,3 | 0 % |
| aléatoire | 0,55 | 14,6 | 53 % |

Lecture :

- **À temps égal, alpha-beta domine nettement.** Il marque 88 %, et son intervalle d'Elo ne chevauche celui d'aucun autre agent. Cela renverse le résultat de l'étape 3 : là-bas, MCTS 800 battait alpha-beta p=2, mais avec environ 100 fois plus de temps. En 0,05 s, alpha-beta descend assez profond grâce à l'élagage et au tri, et il dispose d'une connaissance d'Othello écrite à la main. MCTS dépense son budget dans des fins de partie jouées au hasard.
- **Le self-play apporte un gain réel au MCTS.** L'ordre est le même dans tous les classements : génération 4 > génération 1 > MCTS pur. La génération 4 bat le MCTS pur à 62 %, et la génération 1 à 65 %. Elles le font en effectuant moins d'itérations (environ 650 contre 886), parce que la politique coûte du calcul à chaque coup des simulations. Les simulations guidées valent donc plus que des simulations plus nombreuses. En revanche, l'écart entre la génération 4 et la génération 1 (55 %) n'est pas significatif : c'est cohérent avec le plafonnement observé pendant l'entraînement.
- **Ce que l'apprentissage change dans le jeu.** Les agents appris prennent plus de coins que le MCTS pur (2,4 contre 1,8 par partie) et jouent moins de cases X dangereuses (11 contre 13,7 pour 100 coups). C'est exactement ce que codent les poids appris. Alpha-beta, avec sa table écrite à la main, reste bien meilleur sur ces deux points (3,1 coins, 1,3 case X).
- **La colonne « coups non gloutons » ne discrimine pas.** Tous les agents qui ne sont pas gloutons sont autour de 53 à 57 %, y compris l'aléatoire. Ne pas prendre le maximum de pions est la norme, pas un signe de profondeur. Cette mesure ne repère donc pas les « sacrifices » : il faudrait les chercher partie par partie (prévu dans le notebook).
- **Les défaites d'alpha-beta.** Il en a 20, dont 15 avec les Noirs. Alpha-beta est déterministe : avec les Noirs, il ouvre toujours en c2, et ses adversaires MCTS, qui varient d'une partie à l'autre (sans rien apprendre pendant le tournoi), tombent parfois sur les suites qu'il juge mal ; il y retombe alors de la même façon. Le score le plus fréquent de ces défaites est 16-20 (5 sur 20). C'est le score théorique du 6×6, résolu par J. Feinstein en 1993 : avec un jeu parfait des deux côtés, les Blancs gagnent 16-20. Jouer Noir est donc structurellement désavantagé.
- **Budget de temps.** Les moyennes (45 à 46 ms) incluent les coups forcés, qui prennent 0 ms. Hors coups forcés, les MCTS s'arrêtent pile à 50 ms. Alpha-beta dépasse un peu : médiane 54 ms, maximum 140 ms, parce qu'il ne vérifie l'heure que tous les 256 nœuds. Cet avantage d'environ 8 % de temps est faible devant l'écart d'Elo.

### Effet du budget de temps

Reproduire (seulement les quatre agents de recherche) :

```bash
.venv/Scripts/python -m src.experiences.tournoi --parties 40 --temps 0.2 --agents alphabeta mcts_pur mcts_gen_1 mcts_gen_4 --sortie data/tournoi/parties_t0.2.json   # ~25 min
.venv/Scripts/python -m src.experiences.tournoi --parties 40 --temps 0.5 --agents alphabeta mcts_pur mcts_gen_1 mcts_gen_4 --sortie data/tournoi/parties_t0.5.json   # ~1 h
.venv/Scripts/python -m src.experiences.tournoi --parties 40 --temps 1 --agents alphabeta mcts_pur mcts_gen_1 mcts_gen_4 --sortie data/tournoi/parties_t1.json       # ~2 h
```

Pour comparer les budgets, l'Elo est recalculé à chaque budget sur ces quatre agents seulement (moyenne 1500, IC à 95 % par bootstrap). Seuls les écarts à l'intérieur d'une même colonne ont un sens. Les 720 nouvelles parties ont toutes été validées par le vérificateur.

| Agent | 0,05 s | 0,2 s | 0,5 s | 1 s |
|---|---|---|---|---|
| alpha-beta | 1684 (1641 – 1750) | 1739 (1682 – 1797) | 1610 (1570 – 1657) | 1732 (1682 – 1810) |
| MCTS appris, gén. 4 | 1488 (1429 – 1529) | 1429 (1384 – 1470) | 1475 (1432 – 1513) | 1383 (1323 – 1432) |
| MCTS appris, gén. 1 | 1448 (1398 – 1491) | 1439 (1386 – 1486) | 1525 (1477 – 1576) | 1472 (1420 – 1523) |
| MCTS pur | 1380 (1329 – 1424) | 1392 (1339 – 1443) | 1390 (1345 – 1433) | 1413 (1363 – 1459) |

| Score de la ligne contre | 0,05 s | 0,2 s | 0,5 s | 1 s |
|---|---|---|---|---|
| alpha-beta contre gén. 4 | 72 % | 95 % | 66 % | 85 % |
| alpha-beta contre gén. 1 | 86 % | 75 % | 65 % | 81 % |
| alpha-beta contre MCTS pur | 84 % | 91 % | 79 % | 92 % |
| gén. 1 contre MCTS pur | 65 % | 54 % | 64 % | 55 % |
| gén. 4 contre MCTS pur | 62 % | 56 % | 68 % | 44 % |

Itérations du MCTS par coup : environ 650 à 0,05 s, 1 400 à 0,2 s, 7 000 à 8 500 à 0,5 s, 15 000 à 18 500 à 1 s (alpha-beta : environ 22 600 nœuds par coup à 1 s). Le budget est respecté : médiane de 200, 500 et 1 000 ms pour les MCTS ; 206, 505 et 1 003 ms pour alpha-beta. Réserves sur deux tournois : pendant celui à 0,5 s, la mise en veille du PC a fait dépasser 5 s à 4 coups sur environ 14 000 (ces coups ont eu moins de calcul, pas plus) ; une partie de celui à 0,2 s a tourné pendant que d'autres mesures occupaient la machine. Le tournoi à 1 s a tourné seul, sans veille.

Lecture :

- **Alpha-beta reste premier aux quatre budgets**, et son intervalle ne chevauche celui d'aucun MCTS, sauf de justesse à 0,5 s (1570 – 1657 contre 1477 – 1576 pour la génération 1). Son score contre les MCTS ne suit pas de tendance nette : il baisse à 0,5 s (65 à 79 %), puis remonte à 1 s (81 à 92 %). Avec 40 parties par paire (environ ±15 points), le rapprochement vu à 0,5 s était donc probablement du bruit. Jusqu'à 1 s par coup, rien n'indique que le MCTS rattrape alpha-beta.
- **L'avantage de la politique apprise s'efface quand le temps augmente.** Contre le MCTS pur, les MCTS appris marquent 54 à 68 % de 0,05 à 0,5 s, mais seulement 55 % (gén. 1) et 44 % (gén. 4) à 1 s. Hypothèse : avec des milliers de simulations, les statistiques de l'arbre suffisent, et la politique de 7 paramètres, aveugle au contexte, coûte environ 17 % de simulations (15 300 contre 18 500 par coup) sans plus rien apporter.
- **La génération 4 ne fait pas mieux que la génération 1** : leur ordre change d'un budget à l'autre. C'est cohérent avec le plafonnement de l'apprentissage.

## Limites et plan B

**Limites :**

- **Taille de plateau.** Toutes les mesures sont faites en 6×6. En Python pur, le MCTS coûte environ 1,5 s pour 1 000 itérations en 8×8, ce qui rendait le self-play et le tournoi trop longs. Le 8×8 fonctionne dans la démo, mais sans politique apprise : la politique dépend de la taille du plateau.
- **Politique minimale.** Le modèle n'a que 7 paramètres : un poids par type de case et un pour les pions retournés. L'apprentissage plafonne dès la génération 1. Une politique plus riche, ou une fonction de valeur apprise qui remplacerait les rollouts, serait l'étape suivante.
- **Pas de table de transposition** dans alpha-beta (option du plan non faite). L'arbre du MCTS n'est pas réutilisé d'un coup à l'autre.
- **Alpha-beta est déterministe.** Son ouverture est toujours la même avec les Noirs, et les MCTS, qui varient, tombent parfois sur les suites qu'il juge mal : 15 de ses 20 défaites sont avec les Noirs.
- **Bruit statistique.** 40 parties par case donnent environ ±15 points d'incertitude par case. Les conclusions s'appuient sur les intervalles de confiance, pas sur des écarts isolés.
- **Choix de réglage.** La température τ = 0,25 de la cible d'apprentissage est un réglage, pas une valeur optimisée.

**Coût :** aucune dépendance externe, aucun GPU. Les mesures principales prennent environ 35 min sur un portable, plus environ 3 h 30 pour les tournois à 0,2, 0,5 et 1 s par coup.

**Plan B de la démonstration :**

- `python -m src.demo --rejouer demo/partie_secours.json` relit coup par coup une partie enregistrée (alpha-beta contre MCTS appris). Cette relecture ne lance aucune recherche, et la partie est validée par le vérificateur à la fin. Un test vérifie que ce fichier reste valide.
- Le notebook est livré exécuté : tous les graphiques sont visibles sans rien relancer.

## Répartition du travail

Projet réalisé seul par @Shinigamy12 : choix du jeu et du découpage, pilotage étape par étape (voir `PLAN.md`), relecture et validation de chaque livrable.

**Usage d'un agent de code (déclaration).** Le code, les tests, le notebook et la documentation ont été écrits avec l'assistance de **Claude Code** (Anthropic). Chaque commit concerné porte la mention `Co-Authored-By: Claude`. Les choix de conception ont été discutés avec l'agent avant d'être retenus. Par exemple, l'idée de pénaliser les coups illégaux pendant l'apprentissage a été écartée au profit du vérificateur. Les affirmations de l'agent ont été contrôlées par l'exécution des tests et des scripts de mesure.

## Licence et références

- **Code :** licence MIT, comme le dépôt du cours (`LICENSE` à la racine).
- **Données et modèles :** aucune donnée externe. Les parties et les politiques (`data/`, non commité) sont générées par les scripts du projet. La partie de secours `demo/partie_secours.json` a été produite par la démo.
- **Bibliothèques :** numpy (BSD-3), matplotlib (licence PSF/matplotlib), pytest (MIT), ipykernel et nbconvert (BSD-3).

Références :

- Browne et al., *A Survey of Monte Carlo Tree Search Methods*, IEEE TCIAIG, 2012 (UCT, UCB1).
- Silver et al., *Mastering the game of Go without human knowledge*, Nature, 2017 : self-play, imitation des visites MCTS, température τ.
- Knuth et Moore, *An analysis of alpha-beta pruning*, Artificial Intelligence, 1975.
- Feinstein, résolution d'Othello 6×6 (1993) : victoire des Blancs 16-20 en jeu parfait.
- Cours CoursIA : Search-06-AdversarialSearch, Search-07-MCTS-And-Beyond, App-14b-ConnectFour.
