"""Mesures de l'étape 2 : alpha-beta contre les baselines, et gain de l'élagage / du tri.

Usage (depuis groupe-G07/) : python -m src.experiences.bench_alphabeta [--parties 20]
Tout est déterministe (graines fixées) ; chaque partie est validée par le vérificateur.
"""
from __future__ import annotations

import argparse
import random
import time

from src.agents.baselines import agent_aleatoire, agent_glouton
from src.jeu.partie import jouer_partie
from src.agents.alphabeta import AlphaBeta
from src.jeu.othello import etat_initial
from src.verification.verificateur import verifier_partie


def taux_victoire(fabrique_agent, fabrique_adversaire, n: int, parties: int) -> tuple[float, float]:
    """(victoires + 0.5 nuls) / parties, couleurs alternées ; renvoie aussi le temps moyen par partie.

    Les fabriques reçoivent le numéro de partie g (pour varier les graines)."""
    points, debut = 0.0, time.perf_counter()
    for g in range(parties):
        agent, adv = fabrique_agent(g), fabrique_adversaire(g)
        noir = g % 2 == 0
        p = jouer_partie(agent, adv, n) if noir else jouer_partie(adv, agent, n)
        erreurs = verifier_partie(p.n, p.coups, p.score)
        assert not erreurs, erreurs
        resultat = p.gagnant if noir else -p.gagnant
        points += 1.0 if resultat > 0 else 0.5 if resultat == 0 else 0.0
    return points / parties, (time.perf_counter() - debut) / parties


def positions(n: int, nb: int, graine: int = 0) -> list:
    rng, res = random.Random(graine), []
    while len(res) < nb:
        e = etat_initial(n)
        for _ in range(rng.randint(2, n * n // 2)):
            if e.est_terminal():
                break
            e = e.jouer(rng.choice(e.coups_legaux()))
        if not e.est_terminal():
            res.append(e)
    return res


def noeuds(n: int, profondeur: int, nb_positions: int) -> tuple[int, int, int]:
    """Nœuds visités sur les mêmes positions : sans élagage, élagage seul, élagage + tri."""
    res = []
    for elagage, ordonner in ((False, False), (True, False), (True, True)):
        a = AlphaBeta(profondeur, elagage=elagage, ordonner=ordonner)
        for e in positions(n, nb_positions):
            a.chercher(e, profondeur)
        res.append(a.stats.noeuds)
    return tuple(res)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parties", type=int, default=20)
    ap.add_argument("--n", type=int, default=6)
    args = ap.parse_args()

    print(f"## Taux de victoire en {args.n}x{args.n} ({args.parties} parties, couleurs alternées)\n")
    print("| Agent | vs aléatoire | vs glouton | temps moyen / partie |")
    print("|---|---|---|---|")
    for prof in (1, 2, 3):
        tr, t1 = taux_victoire(lambda g: AlphaBeta(prof), agent_aleatoire, args.n, args.parties)
        tg, t2 = taux_victoire(lambda g: AlphaBeta(prof), agent_glouton, args.n, args.parties)
        print(f"| alpha-beta p={prof} | {tr:.0%} | {tg:.0%} | {(t1 + t2) / 2:.2f} s |")
    tg, _ = taux_victoire(lambda g: agent_glouton(123), agent_aleatoire, args.n, args.parties)
    print(f"| glouton (repère) | {tg:.0%} | – | – |")

    print("\n## Nœuds visités (somme sur 10 positions aléatoires)\n")
    print("| Plateau | Profondeur | Sans élagage | Élagage | Élagage + tri | Gain total |")
    print("|---|---|---|---|---|---|")
    for n, profs in ((6, (2, 3, 4)), (8, (2, 3, 4))):
        for prof in profs:
            sans, elag, tri = noeuds(n, prof, 10)
            print(f"| {n}x{n} | {prof} | {sans:,} | {elag:,} | {tri:,} | x{sans / tri:.1f} |")


if __name__ == "__main__":
    main()
