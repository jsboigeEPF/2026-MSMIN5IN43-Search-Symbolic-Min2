"""Agents de base (baselines) : aléatoire et glouton."""
from __future__ import annotations

import random

from src.jeu.othello import Etat
from src.jeu.partie import Agent


def agent_aleatoire(graine: int | None = None) -> Agent:
    """Joue un coup légal au hasard (uniforme)."""
    rng = random.Random(graine)

    def jouer(etat: Etat) -> int:
        return rng.choice(etat.coups_legaux())

    jouer.__name__ = "aleatoire"
    return jouer


def agent_glouton(graine: int | None = None) -> Agent:
    """Joue le coup qui retourne le plus de pions ; égalités départagées au hasard."""
    rng = random.Random(graine)

    def jouer(etat: Etat) -> int:
        coups = etat.coups_legaux()
        meilleur = max(etat.nb_retournes(c) for c in coups)
        return rng.choice([c for c in coups if etat.nb_retournes(c) == meilleur])

    jouer.__name__ = "glouton"
    return jouer
