"""Démo en terminal : humain contre agent, agent contre agent, ou relecture d'une partie.

Exemples (depuis groupe-G07/) :
    python -m src.demo                                   # vous (Noir) contre alpha-beta, 6x6
    python -m src.demo --noir alphabeta --blanc mcts_appris --pause 0.5
    python -m src.demo --n 8 --blanc mcts --temps 1
    python -m src.demo --enregistrer ma_partie.json      # garde la partie pour la rejouer
    python -m src.demo --rejouer demo/partie_secours.json  # plan B : aucune recherche lancée

Agents : humain, aleatoire, glouton, alphabeta, mcts, mcts_appris (politique 6x6 apprise
en self-play, data/politiques ; le plateau doit avoir la taille de la politique).
Chaque partie finie est rejouée par le vérificateur indépendant.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent  # groupe-G07/
sys.path.insert(0, str(RACINE))  # permet aussi `python src/demo.py` ou le bouton « Run » d'un éditeur

from src.agents.alphabeta import AlphaBeta
from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts import MCTS
from src.agents.mcts_politique import MCTSPolitique
from src.apprentissage.politique import Politique
from src.jeu.othello import NOIR, PASSE, etat_initial, nom_case
from src.verification.verificateur import verifier_partie

AGENTS = ("humain", "aleatoire", "glouton", "alphabeta", "mcts", "mcts_appris")


def agent_humain(lire=input, ecrire=print):
    """Demande un coup au clavier (ex. 'd3') ; 'q' abandonne la partie."""
    def jouer(etat):
        coups = etat.coups_legaux()
        if coups == [PASSE]:
            lire("Aucun coup possible : vous passez (Entrée). ")
            return PASSE
        noms = {nom_case(c, etat.n): c for c in coups}
        while True:
            texte = lire(f"Votre coup ({', '.join(sorted(noms))}) : ").strip().lower()
            if texte in ("q", "quitter"):
                raise KeyboardInterrupt
            if texte in noms:
                return noms[texte]
            ecrire("Coup illégal ou mal écrit, recommencez.")
    jouer.__name__ = "humain"
    return jouer


def creer_agent(nom: str, n: int, temps: float, politiques: Path, graine: int):
    if nom == "humain":
        return agent_humain()
    if nom == "aleatoire":
        return agent_aleatoire(graine)
    if nom == "glouton":
        return agent_glouton(graine)
    if nom == "alphabeta":
        return AlphaBeta(temps=temps)
    if nom == "mcts":
        return MCTS(temps=temps, graine=graine)
    gens = sorted(politiques.glob("gen_*.npz"), key=lambda f: int(f.stem.split("_")[1]))
    if not gens:
        raise SystemExit(f"Pas de politique dans {politiques} : lancez python -m src.apprentissage.selfplay")
    pol = Politique.charger(gens[-1])
    if pol.n != n:
        raise SystemExit(f"La politique {gens[-1].name} est apprise en {pol.n}x{pol.n} : utilisez --n {pol.n}")
    return MCTSPolitique(pol, temps=temps, graine=graine, nom=f"mcts_appris ({gens[-1].stem})")


def afficher(etat, dernier: int | None, ecrire=print) -> None:
    ecrire("")
    ecrire(str(etat))
    if dernier is not None:
        ecrire(f"Dernier coup : {nom_case(dernier, etat.n)}")


def jouer(noir, blanc, n: int, pause: float = 0.0, ecrire=print) -> tuple[list[int], tuple[int, int]]:
    etat, coups = etat_initial(n), []
    afficher(etat, None, ecrire)
    while not etat.est_terminal():
        agent = noir if etat.joueur == NOIR else blanc
        debut = time.perf_counter()
        coup = agent(etat)
        if agent.__name__ != "humain":
            ecrire(f"{'Noir (X)' if etat.joueur == NOIR else 'Blanc (O)'} - {agent.__name__} joue "
                   f"{nom_case(coup, n)} ({time.perf_counter() - debut:.2f} s)")
            time.sleep(pause)
        etat = etat.jouer(coup)
        coups.append(coup)
        afficher(etat, coup, ecrire)
    return coups, etat.score()


def rejouer(chemin: Path, pause: float, ecrire=print) -> tuple[list[int], tuple[int, int], int]:
    """Plan B : relit une partie enregistrée, coup par coup, sans lancer aucune recherche."""
    p = json.loads(chemin.read_text(encoding="utf-8"))
    ecrire(f"Relecture : {p['noir']} (Noir) contre {p['blanc']} (Blanc), {p['n']}x{p['n']}")
    etat = etat_initial(p["n"])
    afficher(etat, None, ecrire)
    for coup in p["coups"]:
        time.sleep(pause)
        etat = etat.jouer(coup)
        afficher(etat, coup, ecrire)
    return p["coups"], etat.score(), p["n"]


def conclure(n: int, coups: list[int], score: tuple[int, int], ecrire=print) -> None:
    noirs, blancs = score
    ecrire(f"\nFin de partie : Noir {noirs} - Blanc {blancs} : "
           + ("match nul" if noirs == blancs else ("Noir gagne" if noirs > blancs else "Blanc gagne")))
    erreurs = verifier_partie(n, coups, score)
    ecrire("Partie validée par le vérificateur indépendant." if not erreurs
           else "Le vérificateur refuse la partie : " + "; ".join(erreurs))


def main() -> None:
    ap = argparse.ArgumentParser(description="Othello en terminal")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--noir", choices=AGENTS, default="humain")
    ap.add_argument("--blanc", choices=AGENTS, default="alphabeta")
    ap.add_argument("--temps", type=float, default=0.5, help="secondes par coup des agents de recherche")
    ap.add_argument("--pause", type=float, default=0.0, help="pause après chaque coup d'agent (s)")
    ap.add_argument("--graine", type=int, default=0)
    ap.add_argument("--politiques", type=Path, default=RACINE / "data" / "politiques")
    ap.add_argument("--enregistrer", type=Path, help="fichier JSON où sauver la partie")
    ap.add_argument("--rejouer", type=Path, help="relit une partie enregistrée (plan B)")
    args = ap.parse_args()

    if args.rejouer:
        if not args.rejouer.exists() and (RACINE / args.rejouer).exists():
            args.rejouer = RACINE / args.rejouer  # chemin donné depuis groupe-G07/ mais lancé d'ailleurs
        coups, score, n = rejouer(args.rejouer, args.pause or 0.3)
        conclure(n, coups, score)
        return
    noir = creer_agent(args.noir, args.n, args.temps, args.politiques, args.graine)
    blanc = creer_agent(args.blanc, args.n, args.temps, args.politiques, args.graine + 1)
    try:
        coups, score = jouer(noir, blanc, args.n, args.pause)
    except (KeyboardInterrupt, EOFError):
        print("\nPartie abandonnée.")
        return
    conclure(args.n, coups, score)
    if args.enregistrer:
        args.enregistrer.parent.mkdir(parents=True, exist_ok=True)
        args.enregistrer.write_text(json.dumps(
            {"n": args.n, "noir": noir.__name__, "blanc": blanc.__name__, "coups": coups,
             "score": list(score)}, indent=1), encoding="utf-8")
        print(f"Partie enregistrée dans {args.enregistrer}")


if __name__ == "__main__":
    main()
