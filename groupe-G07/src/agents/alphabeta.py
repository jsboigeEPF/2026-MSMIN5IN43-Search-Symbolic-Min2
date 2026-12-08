"""Agent alpha-beta (référence) pour Othello.

Negamax avec élagage alpha-beta : la valeur d'une position est toujours donnée du point de
vue du joueur qui a le trait, et la valeur d'un fils est l'opposé de sa propre valeur.

Évaluation heuristique (poids réglables, voir POIDS_DEFAUT) :
- position : table de poids par case (coins très bons, cases X/C voisines d'un coin mauvaises,
  bords bons) — capture l'essentiel de la stabilité sans la calculer ;
- mobilité : nombre de coups légaux du joueur moins ceux de l'adversaire ;
- parité : différence de pions, de plus en plus importante quand le plateau se remplit.
Une position terminale vaut ±GAGNE (+ l'écart de pions), au-dessus de toute évaluation.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache

from src.jeu.othello import PASSE, Etat

GAGNE = 1_000_000
POIDS_DEFAUT = {"position": 1.0, "mobilite": 5.0, "parite": 1.0}


@lru_cache(maxsize=None)
def table_positions(n: int) -> tuple[int, ...]:
    """Poids par case pour un plateau n×n : coin 100, X -50, C -20, bord 10, intérieur 1."""
    coins = {(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)}
    table = []
    for case in range(n * n):
        l, c = divmod(case, n)
        coin_proche = min(coins, key=lambda k: abs(k[0] - l) + abs(k[1] - c))
        dl, dc = abs(coin_proche[0] - l), abs(coin_proche[1] - c)
        if (dl, dc) == (0, 0):
            table.append(100)
        elif (dl, dc) == (1, 1):
            table.append(-50)
        elif (dl, dc) in ((0, 1), (1, 0)):
            table.append(-20)
        elif l in (0, n - 1) or c in (0, n - 1):
            table.append(10)
        else:
            table.append(1)
    return tuple(table)


def evaluer(etat: Etat, poids: dict[str, float] = POIDS_DEFAUT) -> float:
    """Valeur heuristique du point de vue du joueur qui a le trait."""
    moi = etat.joueur
    if etat.est_terminal():
        noirs, blancs = etat.score()
        ecart = (noirs - blancs) * moi
        return (GAGNE + ecart) if ecart > 0 else (-GAGNE + ecart) if ecart < 0 else 0
    table = table_positions(etat.n)
    position = sum(w * v for w, v in zip(table, etat.plateau)) * moi
    mobilite = etat.nb_coups(moi) - etat.nb_coups(-moi)
    remplissage = 1 - etat.plateau.count(0) / len(etat.plateau)
    parite = sum(etat.plateau) * moi * remplissage
    return poids["position"] * position + poids["mobilite"] * mobilite + poids["parite"] * parite


class _TempsEcoule(Exception):
    pass


@dataclass
class Statistiques:
    noeuds: int = 0
    profondeur_atteinte: int = 0
    historique: list[tuple[int, int]] = field(default_factory=list)  # (profondeur, noeuds) par coup


class AlphaBeta:
    """Agent alpha-beta. Appelable : `agent(etat) -> coup`.

    profondeur : profondeur fixe (en demi-coups) si `temps` est None ;
    temps      : budget en secondes par coup -> iterative deepening jusqu'à épuisement ;
    ordonner   : trie les coups par poids de case (coins d'abord) pour couper plus tôt ;
    elagage    : False -> negamax sans coupure (référence pour mesurer le gain).
    """

    def __init__(self, profondeur: int = 3, temps: float | None = None,
                 poids: dict[str, float] | None = None, ordonner: bool = True,
                 elagage: bool = True, nom: str | None = None):
        self.profondeur = profondeur
        self.temps = temps
        self.poids = poids or POIDS_DEFAUT
        self.ordonner = ordonner
        self.elagage = elagage
        self.stats = Statistiques()
        self.__name__ = nom or (f"alphabeta_t{temps}" if temps else f"alphabeta_p{profondeur}")
        self._limite = float("inf")

    # --- interface agent -------------------------------------------------------
    def __call__(self, etat: Etat) -> int:
        coups = etat.coups_legaux()
        if len(coups) == 1:
            return coups[0]
        avant = self.stats.noeuds
        if self.temps is None:
            _, coup = self.chercher(etat, self.profondeur)
            prof = self.profondeur
        else:
            coup, prof = self._approfondissement(etat)
        self.stats.profondeur_atteinte = prof
        self.stats.historique.append((prof, self.stats.noeuds - avant))
        return coup

    def chercher(self, etat: Etat, profondeur: int) -> tuple[float, int]:
        """(valeur, meilleur coup) à profondeur fixe."""
        return self._negamax(etat, profondeur, -float("inf"), float("inf"))

    # --- recherche -------------------------------------------------------------
    def _approfondissement(self, etat: Etat) -> tuple[int, int]:
        """Iterative deepening : on garde le coup de la dernière profondeur terminée."""
        self._limite = time.perf_counter() + self.temps
        meilleur, prof_ok = etat.coups_legaux()[0], 0
        prof = 1
        try:
            while prof <= len(etat.plateau):
                valeur, coup = self._negamax(etat, prof, -float("inf"), float("inf"))
                meilleur, prof_ok = coup, prof
                if abs(valeur) >= GAGNE:  # issue certaine : inutile d'aller plus loin
                    break
                prof += 1
        except _TempsEcoule:
            pass
        finally:
            self._limite = float("inf")
        return meilleur, prof_ok

    def _trier(self, etat: Etat, coups: list[int]) -> list[int]:
        if not self.ordonner or coups == [PASSE]:
            return coups
        table = table_positions(etat.n)
        return sorted(coups, key=lambda c: -table[c])

    def _negamax(self, etat: Etat, profondeur: int, alpha: float, beta: float) -> tuple[float, int]:
        self.stats.noeuds += 1
        if self.stats.noeuds % 256 == 0 and time.perf_counter() > self._limite:
            raise _TempsEcoule
        coups = etat.coups_legaux()
        if not coups or profondeur == 0:
            return evaluer(etat, self.poids), PASSE
        meilleur_valeur, meilleur_coup = -float("inf"), coups[0]
        for coup in self._trier(etat, coups):
            valeur = -self._negamax(etat.jouer(coup), profondeur - 1, -beta, -alpha)[0]
            if valeur > meilleur_valeur:
                meilleur_valeur, meilleur_coup = valeur, coup
            if self.elagage:
                alpha = max(alpha, valeur)
                if alpha >= beta:
                    break
        return meilleur_valeur, meilleur_coup
