"""Boucle de partie entre deux agents.

Interface commune : un agent est un appelable `agent(etat) -> coup`, où `coup` fait partie
de `etat.coups_legaux()`. Les agents qui ont un budget (profondeur, itérations, temps)
le reçoivent à la construction, pas à chaque appel.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from src.jeu.othello import Etat, etat_initial

Agent = Callable[[Etat], int]


@dataclass
class Partie:
    n: int
    coups: list[int]
    score: tuple[int, int]  # (noirs, blancs)
    gagnant: int            # NOIR, BLANC ou 0


def jouer_partie(agent_noir: Agent, agent_blanc: Agent, n: int = 8) -> Partie:
    """Fait jouer deux agents jusqu'à la fin et renvoie l'enregistrement de la partie.

    Lève ValueError si un agent propose un coup illégal (Etat.jouer le refuse)."""
    etat = etat_initial(n)
    coups: list[int] = []
    while not etat.est_terminal():
        agent = agent_noir if etat.joueur == 1 else agent_blanc
        coup = agent(etat)
        etat = etat.jouer(coup)
        coups.append(coup)
    return Partie(n, coups, etat.score(), etat.gagnant())
