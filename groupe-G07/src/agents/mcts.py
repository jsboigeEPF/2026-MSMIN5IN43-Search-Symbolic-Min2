"""Agent MCTS UCT « pur » pour Othello (aucune connaissance du jeu au-delà des règles).

Une itération = 4 phases :
1. sélection   : depuis la racine, on descend vers l'enfant de meilleur score UCB1
                 tant que le nœud est entièrement développé ;
2. expansion   : on ajoute un enfant pour un coup pas encore essayé ;
3. simulation  : partie au hasard (rollout uniforme) jusqu'à la fin ;
4. rétropropagation : on remonte le résultat jusqu'à la racine.

Récompense dans [0, 1] : 1 victoire, 0,5 nul, 0 défaite. Chaque nœud stocke ses gains du
point de vue du joueur qui a CHOISI ce nœud (le joueur au trait chez le parent), si bien que
UCB1 se lit toujours comme « ce coup est-il bon pour celui qui le joue ? ».

    UCB1(enfant) = W/N + c * sqrt(ln(N_parent) / N)

Coup final : l'enfant le plus visité (plus robuste que le meilleur taux sur peu de visites).
L'arbre est reconstruit à chaque coup (pas de réutilisation entre deux coups).
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field

from src.jeu.othello import Etat

C_DEFAUT = math.sqrt(2)


class Noeud:
    __slots__ = ("etat", "parent", "coup", "enfants", "a_essayer", "n", "w")

    def __init__(self, etat: Etat, parent: "Noeud | None", coup: int | None, a_essayer: list[int]):
        self.etat = etat
        self.parent = parent
        self.coup = coup
        self.enfants: list[Noeud] = []
        self.a_essayer = a_essayer  # coups pas encore développés ; pop() prend le dernier
        self.n = 0
        self.w = 0.0

    def ucb1(self, c: float) -> float:
        return self.w / self.n + c * math.sqrt(math.log(self.parent.n) / self.n)


@dataclass
class Statistiques:
    iterations: int = 0
    historique: list[tuple[int, float]] = field(default_factory=list)  # (itérations, valeur) par coup


class MCTS:
    """Agent MCTS UCT. Appelable : `agent(etat) -> coup`.

    iterations : nombre d'itérations par coup (si `temps` est None) ;
    temps      : budget en secondes par coup (prioritaire sur `iterations`) ;
    c          : constante d'exploration de UCB1 (sqrt(2) par défaut) ;
    graine     : rend l'agent reproductible.
    """

    def __init__(self, iterations: int = 500, temps: float | None = None, c: float = C_DEFAUT,
                 graine: int | None = None, nom: str | None = None):
        self.iterations = iterations
        self.temps = temps
        self.c = c
        self.rng = random.Random(graine)
        self.stats = Statistiques()
        self.__name__ = nom or (f"mcts_t{temps}" if temps else f"mcts_{iterations}")

    def __call__(self, etat: Etat) -> int:
        coups = etat.coups_legaux()
        if len(coups) == 1:
            return coups[0]
        racine = self.rechercher(etat)
        meilleur = max(racine.enfants, key=lambda e: e.n)
        self.stats.historique.append((racine.n, meilleur.w / meilleur.n))
        return meilleur.coup

    def rechercher(self, etat: Etat) -> Noeud:
        racine = self._noeud(etat, None, None)
        limite = time.perf_counter() + self.temps if self.temps is not None else None
        i = 0
        while (i < self.iterations) if limite is None else (i == 0 or time.perf_counter() < limite):
            self._iteration(racine)
            i += 1
        self.stats.iterations += i
        return racine

    # --- les 4 phases -------------------------------------------------------------
    def _iteration(self, racine: Noeud) -> None:
        noeud = racine
        while not noeud.a_essayer and noeud.enfants:                       # 1. sélection
            noeud = max(noeud.enfants, key=lambda e: e.ucb1(self.c))
        if noeud.a_essayer:                                                # 2. expansion
            coup = noeud.a_essayer.pop()
            enfant = self._noeud(noeud.etat.jouer(coup), noeud, coup)
            noeud.enfants.append(enfant)
            noeud = enfant
        gagnant = self._simuler(noeud.etat)                                # 3. simulation
        while noeud is not None:                                           # 4. rétropropagation
            noeud.n += 1
            if noeud.parent is not None:
                joueur = noeud.parent.etat.joueur  # celui qui a choisi ce nœud
                noeud.w += 1.0 if gagnant == joueur else 0.5 if gagnant == 0 else 0.0
            noeud = noeud.parent

    # --- points d'extension (redéfinis par l'agent guidé par une politique) ----------
    def _noeud(self, etat: Etat, parent: Noeud | None, coup: int | None) -> Noeud:
        """Nouveau nœud ; ordre d'expansion aléatoire mais reproductible."""
        a_essayer = etat.coups_legaux()
        self.rng.shuffle(a_essayer)
        return Noeud(etat, parent, coup, a_essayer)

    def _simuler(self, etat: Etat) -> int:
        """Partie au hasard jusqu'à la fin ; renvoie NOIR, BLANC ou 0."""
        while True:
            coups = etat.coups_legaux()
            if not coups:
                return etat.gagnant()
            etat = etat.jouer(self.rng.choice(coups))
