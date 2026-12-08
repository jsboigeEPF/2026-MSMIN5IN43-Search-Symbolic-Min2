"""Boucle de self-play : l'agent joue contre lui-même, apprend de ses parties, recommence.

Une génération k :
1. self-play  : `parties` parties de MCTSPolitique(politique_k) contre lui-même ; à chaque
                position on enregistre (caractéristiques des coups, distribution des visites
                à la racine) ;
2. contrôle   : chaque partie est rejouée par le vérificateur indépendant ; une partie refusée
                est écartée des données (l'agent n'apprend jamais d'un bug du moteur) ;
3. entraînement : la politique part de theta_k et apprend sur toutes les données collectées
                jusqu'ici -> theta_{k+1} ;
4. sauvegarde : data/politiques/gen_{k+1}.npz, plus un journal JSON des générations.

Usage (depuis groupe-G07/) :
    python -m src.apprentissage.selfplay --generations 4 --parties 40 --iterations 200
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import numpy as np

from src.agents.mcts_politique import MCTSPolitique
from src.apprentissage.politique import Politique, caracteristiques
from src.jeu.othello import etat_initial
from src.verification.verificateur import verifier_partie

Exemple = tuple[np.ndarray, np.ndarray]  # (caractéristiques des coups, cible pi)


def partie_selfplay(politique: Politique, iterations: int, n: int, graine: int,
                    coups_exploratoires: int = 6, temperature: float = 0.25
                    ) -> tuple[list[int], tuple[int, int], list[Exemple]]:
    """Une partie de l'agent contre lui-même. Renvoie (coups, score, exemples).

    Pendant les `coups_exploratoires` premiers coups, le coup est tiré proportionnellement
    aux visites (diversité des parties) ; ensuite on joue le plus visité.

    Cible d'apprentissage : visites^(1/temperature), normalisées. Avec des rollouts aléatoires
    les visites sont presque uniformes (signal faible) ; temperature < 1 accentue l'écart
    entre les coups préférés par la recherche et les autres (comme le τ d'AlphaZero)."""
    agent = MCTSPolitique(politique, iterations, graine=graine)
    rng = random.Random(graine)
    etat, coups_joues, exemples = etat_initial(n), [], []
    while not etat.est_terminal():
        legaux = etat.coups_legaux()
        if len(legaux) == 1:
            coup = legaux[0]
        else:
            racine = agent.rechercher(etat)
            visites = {e.coup: e.n for e in racine.enfants}
            coups = etat.coups_et_retournes()
            pi = np.array([visites.get(c, 0) for c, _ in coups], dtype=float)
            pi /= pi.sum()
            cible = pi ** (1 / temperature)
            exemples.append((caracteristiques(etat, coups), cible / cible.sum()))
            if len(coups_joues) < coups_exploratoires:
                coup = rng.choices([c for c, _ in coups], weights=pi)[0]
            else:
                coup = max(racine.enfants, key=lambda e: e.n).coup
        etat = etat.jouer(coup)
        coups_joues.append(coup)
    return coups_joues, etat.score(), exemples


def generation(politique: Politique, parties: int, iterations: int, graine: int,
               temperature: float = 0.25) -> tuple[list[Exemple], int]:
    """Self-play d'une génération. Renvoie (exemples validés, nombre de parties rejetées)."""
    exemples, rejetees = [], 0
    for g in range(parties):
        coups, score, ex = partie_selfplay(politique, iterations, politique.n, graine + g,
                                           temperature=temperature)
        if verifier_partie(politique.n, coups, score):
            rejetees += 1
            continue
        exemples.extend(ex)
    return exemples, rejetees


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--generations", type=int, default=4)
    ap.add_argument("--parties", type=int, default=40)
    ap.add_argument("--iterations", type=int, default=200)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--temperature", type=float, default=0.25)
    ap.add_argument("--dossier", type=Path, default=Path("data/politiques"))
    args = ap.parse_args()

    politique = Politique.uniforme(args.n)
    politique.sauver(args.dossier / "gen_0.npz")
    donnees: list[Exemple] = []
    journal = []
    for k in range(args.generations):
        debut = time.perf_counter()
        nouvelles, rejetees = generation(politique, args.parties, args.iterations, graine=1000 * k,
                                         temperature=args.temperature)
        donnees.extend(nouvelles)
        suivante = Politique(args.n, politique.theta.copy())
        pertes = suivante.entrainer(donnees)
        suivante.sauver(args.dossier / f"gen_{k + 1}.npz")
        entree = {
            "generation": k + 1, "exemples_nouveaux": len(nouvelles), "exemples_total": len(donnees),
            "parties_rejetees": rejetees, "perte_avant": pertes[0], "perte_apres": pertes[-1],
            "duree_s": round(time.perf_counter() - debut, 1), "poids": suivante.table_apprise(),
        }
        journal.append(entree)
        print(f"gen {k + 1}: {len(nouvelles)} exemples (+{rejetees} parties rejetées), "
              f"perte {pertes[0]:.3f} -> {pertes[-1]:.3f}, {entree['duree_s']} s")
        print("   poids :", {c: round(v, 2) for c, v in entree["poids"].items()})
        politique = suivante
    (args.dossier / "journal.json").write_text(json.dumps(journal, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
