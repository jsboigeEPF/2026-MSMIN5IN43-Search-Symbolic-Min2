"""Agent MCTS guidé par une politique apprise (étape 4).

Même arbre et même UCB1 que le MCTS pur ; deux phases changent :
- expansion  : les coups sont développés du plus probable au moins probable ;
- simulation : chaque coup du rollout est tiré selon la politique (softmax) au lieu
               d'être uniforme. Des parties simulées plus réalistes donnent un signal
               de victoire moins bruité.
Avec la politique uniforme (theta = 0), l'agent joue comme le MCTS pur.
"""
from __future__ import annotations

from src.agents.mcts import MCTS, Noeud
from src.apprentissage.politique import Politique
from src.jeu.othello import PASSE, Etat


class MCTSPolitique(MCTS):
    def __init__(self, politique: Politique, iterations: int = 500, nom: str | None = None, **kw):
        super().__init__(iterations=iterations, nom=nom or f"mcts_politique_{iterations}", **kw)
        self.politique = politique

    def _noeud(self, etat: Etat, parent: Noeud | None, coup: int | None) -> Noeud:
        coups = etat.coups_et_retournes()
        if not coups:  # passe ou fin de partie
            return Noeud(etat, parent, coup, etat.coups_legaux())
        w = self.politique.poids(coups)
        self.rng.shuffle(ordre := list(range(len(coups))))         # départage les égalités
        ordre.sort(key=lambda i: w[i])                              # pop() prend le plus probable
        return Noeud(etat, parent, coup, [coups[i][0] for i in ordre])

    def _simuler(self, etat: Etat) -> int:
        while True:
            coups = etat.coups_et_retournes()
            if not coups:
                if etat.est_terminal():
                    return etat.gagnant()
                etat = etat.jouer(PASSE)
                continue
            coup = self.rng.choices(coups, weights=self.politique.poids(coups))[0][0]
            etat = etat.jouer(coup)
