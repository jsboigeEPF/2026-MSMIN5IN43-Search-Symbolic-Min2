"""Mesures de l'étape 3 : MCTS pur selon le budget d'itérations, et effet de la constante c.

Usage (depuis groupe-G07/) : python -m src.experiences.bench_mcts [--parties 20]
Graines fixées (une par partie) ; chaque partie est validée par le vérificateur.
"""
from __future__ import annotations

import argparse
import math

from src.agents.alphabeta import AlphaBeta
from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts import MCTS
from src.experiences.bench_alphabeta import taux_victoire


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parties", type=int, default=20)
    ap.add_argument("--n", type=int, default=6)
    args = ap.parse_args()
    n, parties = args.n, args.parties

    adversaires = {
        "aléatoire": agent_aleatoire,
        "glouton": agent_glouton,
        "alpha-beta p=2": lambda g: AlphaBeta(2),
    }
    print(f"## MCTS pur selon le budget, {n}x{n} ({parties} parties par case, couleurs alternées)\n")
    print("| Itérations / coup | " + " | ".join(f"vs {a}" for a in adversaires) + " | temps moyen / partie |")
    print("|---|" + "---|" * len(adversaires) + "---|")
    for it in (50, 200, 800):
        cases, temps = [], []
        for fabrique in adversaires.values():
            taux, t = taux_victoire(lambda g: MCTS(it, graine=g), fabrique, n, parties)
            cases.append(f"{taux:.0%}")
            temps.append(t)
        print(f"| {it} | " + " | ".join(cases) + f" | {sum(temps) / len(temps):.1f} s |")

    print(f"\n## Effet de la constante d'exploration c (200 itérations, vs glouton, {parties} parties)\n")
    print("| c | vs glouton |")
    print("|---|---|")
    for c in (0.25, 0.7, math.sqrt(2), 2.5):
        taux, _ = taux_victoire(lambda g: MCTS(200, c=c, graine=g), agent_glouton, n, parties)
        print(f"| {c:.2f} | {taux:.0%} |")


if __name__ == "__main__":
    main()
