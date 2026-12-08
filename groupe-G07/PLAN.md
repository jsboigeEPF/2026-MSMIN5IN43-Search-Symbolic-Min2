# Plan de réalisation — G07, A3 Othello (self-play et MCTS)

Fiche du sujet : `docs/CATALOGUE.md` § A3. Cours de référence : CoursIA Search-06, Search-07, App-14.

Principe : chaque étape se termine par un état **qui tourne et qui est testé**, puis un commit.
Chaque agent est d'abord mesuré contre les baselines dès qu'il existe ; le tournoi final les confronte tous.

---

## Étape 1 — Moteur de jeu Othello

- [x] Plateau de taille paramétrable (6×6 pour les expériences, 8×8 pour la démo), position initiale
- [x] Coups légaux : encadrement dans les 8 directions, retournement des pions
- [x] Passe obligatoire quand aucun coup légal ; fin de partie quand aucun des deux ne peut jouer
- [x] Vainqueur à la majorité de pions, match nul possible
- [x] Affichage texte du plateau
- [x] **Vérificateur indépendant** : module séparé, écrit sans réutiliser le code du moteur, qui rejoue une partie (liste de coups) et signale tout coup illégal ou score faux
- [x] **Agents de base** : aléatoire et glouton (maximise les pions retournés) — ce sont les baselines exigées
- [x] Interface commune des agents : `agent(état) -> coup`, avec un budget (profondeur, itérations ou temps)
- [x] Fonction `jouer_partie(agent_noir, agent_blanc)` qui renvoie la liste des coups et le résultat
- [x] Tests : positions connues, passe, fin de partie, parties aléatoires validées par le vérificateur

Fichiers : `src/jeu/othello.py`, `src/jeu/partie.py`, `src/verification/verificateur.py`, `src/agents/baselines.py`, `tests/`. Premier repère : le glouton (Noir, 6×6) bat l'aléatoire 65 fois sur 100.

## Étape 2 — Agent alpha-beta (référence)

- [x] Negamax + élagage alpha-beta, profondeur limitée
- [x] Évaluation heuristique : coins, mobilité, parité (poids réglables) — la stabilité n'est pas calculée, elle est approchée par la table de poids (coins +100, cases X −50, cases C −20)
- [x] Ordonnancement des coups (coins d'abord) et compteur de nœuds visités
- [x] Iterative deepening (budget en temps par coup)
- [ ] Optionnel : table de transposition (Zobrist)
- [x] Tests : coup toujours légal, trouve un gain immédiat évident, parties validées par le vérificateur, élagage = même valeur que negamax sans coupure
- [x] Mesure : taux de victoire contre aléatoire et glouton ; nœuds visités avec / sans ordonnancement

Fichiers : `src/agents/alphabeta.py`, `src/experiences/bench_alphabeta.py`, `tests/test_alphabeta.py`. Résultats dans le README.

## Étape 3 — Agent MCTS UCT pur

- [x] Sélection UCB1, expansion, rollout aléatoire, rétropropagation
- [x] Paramètre d'exploration `c`, budget en itérations ou en temps, graine fixe
- [x] Tests : coup toujours légal (vérificateur), choisit un coup gagnant quand il en existe (fins de partie 4×4 résolues exactement), budget respecté, reproductible
- [x] Mesure : taux de victoire contre les baselines et alpha-beta selon le budget ; effet de `c`

Fichiers : `src/agents/mcts.py`, `src/experiences/bench_mcts.py`, `tests/test_mcts.py`. Résultats dans le README.
Non fait : réutilisation de l'arbre d'un coup à l'autre (l'arbre est reconstruit à chaque coup).

## Étape 4 — Agent MCTS + politique apprise par self-play

Le cœur « apprentissage » du sujet.

- [x] Politique légère en `numpy` : softmax linéaire sur la classe de symétrie de la case (= poids par case appris) + pions retournés
- [x] Utilisation dans MCTS : rollouts tirés selon la politique + expansion du coup le plus probable d'abord
- [x] Boucle de self-play : parties MCTS contre lui-même → données (position, distribution des visites à la racine, accentuée par une température τ = 0,25) → entraînement → nouvelle version
- [x] Parties de self-play rejouées par le vérificateur ; une partie refusée est écartée des données
- [x] Sauvegarde des versions successives (`data/politiques/gen_k.npz` + `journal.json`)
- [x] Tests : la politique renvoie une distribution valide sur les coups légaux ; l'entraînement fait baisser la perte et apprend le coin sur une cible synthétique
- [x] Mesure : version N contre version N-1, contre MCTS pur à budget égal

Fichiers : `src/apprentissage/`, `src/agents/mcts_politique.py`, `src/experiences/bench_selfplay.py`, `tests/test_selfplay.py`. Résultats dans le README.

## Étape 5 — Tournoi et comparaison

- [x] Tournoi round-robin automatisé : couleurs alternées, 40 parties par paire, graines fixées
- [x] **Classement Elo** (Bradley-Terry, IC bootstrap) + taux de victoire avec intervalles de Wilson
- [x] Participants : aléatoire, glouton, alpha-beta, MCTS pur, MCTS appris (génération 1 et dernière)
- [x] Mesures à budget de temps égal : temps par coup, nœuds/itérations
- [x] Toutes les parties du tournoi validées par le vérificateur
- [x] Analyse : prises de coin, cases X jouées coin vide, coups non gloutons, parties perdues du premier

Fichiers : `src/experiences/tournoi.py`, `tests/test_tournoi.py`. Parties enregistrées dans `data/tournoi/parties.json` (non commité). Résultats dans le README.

## Étape 6 — Livrables

- [x] Notebook d'analyse avec graphiques (Elo, progression du self-play, temps/qualité, sacrifices, défaites)
- [x] README complet (installation, commandes, résultats, limites, déclaration de l'usage de Claude Code)
- [x] `requirements.txt` avec versions figées ; `.env.example` (vide, aucune variable)
- [x] Slides (PDF) dans `slides/`
- [x] Démo jouable (humain vs agent en terminal) + plan B : partie enregistrée rejouable (`demo/partie_secours.json`)
- [x] PR vers le dépôt du cours, diff limité à `groupe-G07/`

---

## Différences par rapport au découpage initial (et pourquoi)

1. **Vérificateur et baselines dès l'étape 1** : exigés par le catalogue ; les avoir tôt sert à tester tous les agents suivants.
2. **Un agent par étape (2, 3, 4)** : chacun est livrable, testé et mesuré seul avant de passer au suivant.
3. **Seul l'agent de l'étape 4 apprend** : alpha-beta et MCTS pur cherchent sans s'entraîner ; le self-play est le cœur du sujet.
4. **Tournoi + Elo comme étape à part** : c'est la mesure que le jury attend.
5. **Livrables comptés comme une étape** : notebook, slides et README demandent un vrai travail.

## Risques

| Risque | Parade |
|---|---|
| Python trop lent pour MCTS en 8×8 | Expériences en 6×6, 8×8 seulement pour la démo |
| Le self-play n'apporte pas de gain mesurable | Résultat à présenter honnêtement ; garder MCTS pur + heuristique de rollout comme repli |
| Manque de temps | Couper d'abord : table de transposition, iterative deepening, 8×8 complet ; garder Elo et vérificateur |
