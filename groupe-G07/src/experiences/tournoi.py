"""Étape 5 : tournoi round-robin à budget de temps égal, classement Elo, analyse des parties.

- chaque paire d'agents joue `parties` parties, couleurs alternées, graine = numéro de partie ;
- les agents de recherche (alpha-beta, MCTS pur, MCTS + politique) ont le même budget en
  secondes par coup ; aléatoire et glouton jouent instantanément ;
- chaque partie est rejouée par le vérificateur indépendant (une erreur arrête le tournoi) ;
- Elo : modèle de Bradley-Terry ajusté sur tous les résultats (indépendant de l'ordre des
  parties), intervalle à 95 % par bootstrap ; taux de victoire avec intervalle de Wilson ;
- les parties sont enregistrées dans data/tournoi/parties.json pour l'analyse et le notebook.

Usage (depuis groupe-G07/) : python -m src.experiences.tournoi [--parties 40] [--temps 0.05]
Prérequis pour les agents appris : python -m src.apprentissage.selfplay (gen_k.npz).
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import statistics
import time
from pathlib import Path

from src.agents.alphabeta import AlphaBeta
from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts import MCTS
from src.agents.mcts_politique import MCTSPolitique
from src.apprentissage.politique import Politique
from src.jeu.othello import PASSE, etat_initial, nom_case
from src.jeu.partie import jouer_partie
from src.verification.verificateur import verifier_partie


# --- participants ------------------------------------------------------------------
def participants(temps: float, dossier: Path) -> dict:
    """nom -> fabrique(graine) -> agent. Les politiques gen_1 et la dernière, si elles existent."""
    p = {
        "aleatoire": agent_aleatoire,
        "glouton": agent_glouton,
        "alphabeta": lambda g: AlphaBeta(temps=temps),
        "mcts_pur": lambda g: MCTS(temps=temps, graine=g),
    }
    gens = sorted(dossier.glob("gen_*.npz"), key=lambda f: int(f.stem.split("_")[1]))
    appris = [f for f in gens if f.stem != "gen_0"]
    for f in dict.fromkeys(appris[:1] + appris[-1:]):
        pol = Politique.charger(f)
        p[f"mcts_{f.stem}"] = lambda g, pol=pol: MCTSPolitique(pol, temps=temps, graine=g)
    return p


class Chrono:
    """Enveloppe un agent pour mesurer le temps de chaque appel."""

    def __init__(self, agent):
        self.agent, self.temps = agent, []

    def __call__(self, etat):
        debut = time.perf_counter()
        coup = self.agent(etat)
        self.temps.append(time.perf_counter() - debut)
        return coup


def effort(agent) -> float | None:
    """Nœuds (alpha-beta) ou itérations (MCTS) moyens par coup cherché ; None pour les baselines."""
    stats = getattr(agent, "stats", None)
    if stats is None or not stats.historique:
        return None
    total = getattr(stats, "noeuds", None) or getattr(stats, "iterations", 0)
    return total / len(stats.historique)


# --- tournoi -----------------------------------------------------------------------
def tournoi(fabriques: dict, n: int, parties: int, journal=print) -> list[dict]:
    """Round-robin ; renvoie la liste des parties (dict sérialisable en JSON)."""
    res = []
    for a, b in itertools.combinations(fabriques, 2):
        debut = time.perf_counter()
        for g in range(parties):
            noir, blanc = (a, b) if g % 2 == 0 else (b, a)
            agents = {noir: Chrono(fabriques[noir](g)), blanc: Chrono(fabriques[blanc](g))}
            p = jouer_partie(agents[noir], agents[blanc], n)
            erreurs = verifier_partie(p.n, p.coups, p.score)
            assert not erreurs, (noir, blanc, g, erreurs)
            res.append({
                "noir": noir, "blanc": blanc, "graine": g, "n": n, "coups": p.coups,
                "score": list(p.score), "gagnant": p.gagnant,
                "temps": {c: agents[c].temps for c in (noir, blanc)},
                "effort": {c: effort(agents[c].agent) for c in (noir, blanc)},
            })
        journal(f"  {a} - {b} : {parties} parties en {time.perf_counter() - debut:.0f} s")
    return res


def points(partie: dict, nom: str) -> float:
    """1 victoire, ½ nul, 0 défaite, du point de vue de `nom`."""
    signe = 1 if partie["noir"] == nom else -1
    r = signe * partie["gagnant"]
    return 1.0 if r > 0 else 0.5 if r == 0 else 0.0


# --- classement --------------------------------------------------------------------
def elo(noms: list[str], parties: list[dict], iterations: int = 500) -> dict[str, float]:
    """Elo par Bradley-Terry (algorithme MM de Hunter), moyenne fixée à 1500.

    shortcut: chaque paire reçoit un nul fictif (prior) pour qu'un agent qui perd tout ait
    un Elo fini ; effet négligeable dès 20 parties par paire."""
    idx = {x: i for i, x in enumerate(noms)}
    k = len(noms)
    gains = [0.0] * k
    matchs = [[0.0] * k for _ in range(k)]
    for i, j in itertools.combinations(range(k), 2):
        matchs[i][j] = matchs[j][i] = 1.0
        gains[i] += 0.5
        gains[j] += 0.5
    for p in parties:
        i, j = idx[p["noir"]], idx[p["blanc"]]
        matchs[i][j] += 1
        matchs[j][i] += 1
        s = points(p, p["noir"])
        gains[i] += s
        gains[j] += 1 - s
    force = [1.0] * k
    for _ in range(iterations):
        force = [gains[i] / sum(matchs[i][j] / (force[i] + force[j]) for j in range(k) if j != i)
                 for i in range(k)]
        moy = math.exp(sum(math.log(f) for f in force) / k)
        force = [f / moy for f in force]
    return {x: 1500 + 400 * math.log10(force[idx[x]]) for x in noms}


def elo_intervalle(noms, parties, tirages: int = 200, graine: int = 0) -> dict[str, tuple[float, float]]:
    """Intervalle à 95 % par bootstrap : on retire les parties avec remise, paire par paire."""
    rng = random.Random(graine)
    par_paire: dict[tuple, list] = {}
    for p in parties:
        par_paire.setdefault(frozenset((p["noir"], p["blanc"])), []).append(p)
    echantillons = {x: [] for x in noms}
    for _ in range(tirages):
        tirage = [rng.choice(lot) for lot in par_paire.values() for _ in lot]
        for x, v in elo(noms, tirage, iterations=200).items():
            echantillons[x].append(v)
    bornes = {}
    for x, v in echantillons.items():
        v.sort()
        bornes[x] = (v[int(0.025 * tirages)], v[int(0.975 * tirages) - 1])
    return bornes


def wilson(succes: float, total: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de Wilson à 95 % pour une proportion (un nul compte ½)."""
    if total == 0:
        return 0.0, 1.0
    p = succes / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    marge = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return max(0.0, centre - marge), min(1.0, centre + marge)


# --- analyse des coups ---------------------------------------------------------------
def analyser(parties: list[dict]) -> dict[str, dict]:
    """Par agent, sur les coups où il avait le choix (≥ 2 coups légaux) :
    coins pris par partie, cases X jouées coin vide (pour 100 coups), coups non gloutons (%)."""
    acc: dict[str, dict] = {}
    for p in parties:
        n = p["n"]
        coins = {0, n - 1, n * (n - 1), n * n - 1}
        x_vers_coin = {n + 1: 0, 2 * n - 2: n - 1, n * (n - 2) + 1: n * (n - 1),
                       n * (n - 1) - 2: n * n - 1}
        for nom in (p["noir"], p["blanc"]):
            a = acc.setdefault(nom, {"parties": 0, "coups": 0, "coins": 0, "x": 0, "non_glouton": 0})
            a["parties"] += 1
        etat = etat_initial(n)
        for coup in p["coups"]:
            nom = p["noir"] if etat.joueur == 1 else p["blanc"]
            if coup != PASSE and len(etat.coups_legaux()) > 1:
                a = acc[nom]
                a["coups"] += 1
                a["coins"] += coup in coins
                a["x"] += coup in x_vers_coin and etat.plateau[x_vers_coin[coup]] == 0
                a["non_glouton"] += etat.nb_retournes(coup) < max(
                    etat.nb_retournes(c) for c in etat.coups_legaux())
            etat = etat.jouer(coup)
    return {nom: {"coins_par_partie": a["coins"] / a["parties"],
                  "x_pour_100": 100 * a["x"] / max(a["coups"], 1),
                  "non_glouton": a["non_glouton"] / max(a["coups"], 1)}
            for nom, a in acc.items()}


def defaites(parties: list[dict], nom: str) -> list[str]:
    """Parties perdues par `nom` : adversaire, couleur, score final et ouverture."""
    res = []
    for p in parties:
        if nom in (p["noir"], p["blanc"]) and points(p, nom) == 0:
            adv = p["blanc"] if p["noir"] == nom else p["noir"]
            couleur = "noir" if p["noir"] == nom else "blanc"
            ouverture = " ".join(nom_case(c, p["n"]) if c != PASSE else "passe" for c in p["coups"][:4])
            res.append(f"contre {adv} ({couleur}), {p['score'][0]}-{p['score'][1]}, ouverture {ouverture}")
    return res


# --- rapport -----------------------------------------------------------------------
def rapport(parties: list[dict]) -> str:
    noms = list(dict.fromkeys(x for p in parties for x in (p["noir"], p["blanc"])))
    cote, bornes = elo(noms, parties), elo_intervalle(noms, parties)
    noms.sort(key=lambda x: -cote[x])
    l = ["| Rang | Agent | Elo | IC 95 % | Score | IC 95 % (Wilson) | temps / coup (moy., max) | nœuds ou itérations / coup |",
         "|---|---|---|---|---|---|---|---|"]
    for r, x in enumerate(noms, 1):
        mes = [p for p in parties if x in (p["noir"], p["blanc"])]
        s = sum(points(p, x) for p in mes)
        lo, hi = wilson(s, len(mes))
        t = [v for p in mes for v in p["temps"][x]]
        e = [p["effort"][x] for p in mes if p["effort"][x] is not None]
        eff = f"{statistics.mean(e):,.0f}".replace(",", " ") if e else "–"
        l.append(f"| {r} | {x} | {cote[x]:.0f} | {bornes[x][0]:.0f} – {bornes[x][1]:.0f} | "
                 f"{s / len(mes):.0%} | {lo:.0%} – {hi:.0%} | "
                 f"{1000 * statistics.mean(t):.0f} ms, {1000 * max(t):.0f} ms | {eff} |")
    l += ["", "Score de la ligne contre la colonne :", "",
          "| | " + " | ".join(noms) + " |", "|---" * (len(noms) + 1) + "|"]
    for x in noms:
        cases = []
        for y in noms:
            mes = [p for p in parties if {p["noir"], p["blanc"]} == {x, y}]
            cases.append("–" if x == y else f"{sum(points(p, x) for p in mes) / len(mes):.0%}")
        l.append(f"| {x} | " + " | ".join(cases) + " |")
    l += ["", "| Agent | coins pris / partie | cases X coin vide (/100 coups) | coups non gloutons |",
          "|---|---|---|---|"]
    an = analyser(parties)
    for x in noms:
        a = an[x]
        l.append(f"| {x} | {a['coins_par_partie']:.2f} | {a['x_pour_100']:.1f} | {a['non_glouton']:.0%} |")
    perdues = defaites(parties, noms[0])
    l += ["", f"Parties perdues par {noms[0]} ({len(perdues)}) :", ""] + [f"- {d}" for d in perdues]
    return "\n".join(l)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parties", type=int, default=40)
    ap.add_argument("--temps", type=float, default=0.05)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--politiques", type=Path, default=Path("data/politiques"))
    ap.add_argument("--sortie", type=Path, default=Path("data/tournoi/parties.json"))
    ap.add_argument("--agents", nargs="+", help="ne garder que ces participants (ex. alphabeta mcts_pur)")
    args = ap.parse_args()

    fabriques = participants(args.temps, args.politiques)
    if args.agents:
        inconnus = set(args.agents) - set(fabriques)
        if inconnus:
            raise SystemExit(f"Agents inconnus {sorted(inconnus)} ; disponibles : {', '.join(fabriques)}")
        fabriques = {k: v for k, v in fabriques.items() if k in args.agents}
    print(f"Tournoi {args.n}x{args.n}, {args.parties} parties par paire, {args.temps} s par coup : "
          + ", ".join(fabriques))
    parties = tournoi(fabriques, args.n, args.parties)
    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    args.sortie.write_text(json.dumps(parties), encoding="utf-8")
    print(f"\n{len(parties)} parties, toutes validées par le vérificateur -> {args.sortie}\n")
    print(rapport(parties))


if __name__ == "__main__":
    main()
