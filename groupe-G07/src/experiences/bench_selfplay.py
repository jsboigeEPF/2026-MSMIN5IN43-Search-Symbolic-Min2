"""Mesures de l'étape 4 : les générations de self-play progressent-elles ?

Pour chaque génération k (politique data/politiques/gen_k.npz), à budget d'itérations égal :
- gen k contre le MCTS pur (référence fixe) ;
- gen k contre gen k-1 (progrès d'une génération à la suivante) ;
puis la dernière génération contre alpha-beta p=2.

Usage (depuis groupe-G07/) : python -m src.experiences.bench_selfplay [--parties 40]
Prérequis : python -m src.apprentissage.selfplay (crée les fichiers gen_k.npz).
"""
from __future__ import annotations

import argparse
from pathlib import Path

from src.agents.alphabeta import AlphaBeta
from src.agents.mcts import MCTS
from src.agents.mcts_politique import MCTSPolitique
from src.apprentissage.politique import Politique
from src.experiences.bench_alphabeta import taux_victoire


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parties", type=int, default=40)
    ap.add_argument("--iterations", type=int, default=200)
    ap.add_argument("--dossier", type=Path, default=Path("data/politiques"))
    args = ap.parse_args()

    gens = sorted(args.dossier.glob("gen_*.npz"), key=lambda p: int(p.stem.split("_")[1]))
    if len(gens) < 2:
        raise SystemExit(f"Aucune génération entraînée dans {args.dossier} : "
                         "lancez d'abord python -m src.apprentissage.selfplay")
    pols = [Politique.charger(p) for p in gens]
    n, it, parties = pols[0].n, args.iterations, args.parties

    def agent(k):
        return lambda g: MCTSPolitique(pols[k], it, graine=g)

    print(f"## Générations de self-play, {n}x{n}, {it} itérations par coup, {parties} parties par case\n")
    print("| Génération | vs MCTS pur | vs génération précédente | temps moyen / partie |")
    print("|---|---|---|---|")
    for k in range(1, len(pols)):
        t_pur, temps = taux_victoire(agent(k), lambda g: MCTS(it, graine=10_000 + g), n, parties)
        t_prec, _ = taux_victoire(agent(k), lambda g: MCTSPolitique(pols[k - 1], it, graine=10_000 + g),
                                  n, parties)
        print(f"| {k} | {t_pur:.0%} | {t_prec:.0%} | {temps:.1f} s |")

    dernier = len(pols) - 1
    t_ab, _ = taux_victoire(agent(dernier), lambda g: AlphaBeta(2), n, parties)
    t_pur_ab, _ = taux_victoire(lambda g: MCTS(it, graine=g), lambda g: AlphaBeta(2), n, parties)
    print(f"\nContre alpha-beta p=2 : génération {dernier} {t_ab:.0%}, MCTS pur {t_pur_ab:.0%}")


if __name__ == "__main__":
    main()
