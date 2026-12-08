import random
import time
from functools import lru_cache

from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts import MCTS
from src.jeu.othello import NOIR, PASSE, VIDE, Etat, etat_initial
from src.jeu.partie import jouer_partie
from src.verification.verificateur import verifier_partie


def positions_aleatoires(n, nb, graine=0):
    rng = random.Random(graine)
    res = []
    while len(res) < nb:
        e = etat_initial(n)
        for _ in range(rng.randint(0, n * n)):
            if e.est_terminal():
                break
            e = e.jouer(rng.choice(e.coups_legaux()))
        if not e.est_terminal():
            res.append(e)
    return res


def test_racine_visitee_autant_que_d_iterations():
    racine = MCTS(300, graine=0).rechercher(etat_initial(6))
    assert racine.n == 300
    assert sum(e.n for e in racine.enfants) == 300
    assert {e.coup for e in racine.enfants} == set(etat_initial(6).coups_legaux())


def test_gains_coherents():
    racine = MCTS(300, graine=0).rechercher(etat_initial(6))
    for e in racine.enfants:
        assert 0 <= e.w <= e.n


@lru_cache(maxsize=None)
def valeur_exacte(e):
    """Résolution complète (petits plateaux) : +1 gagné, 0 nul, -1 perdu pour le joueur au trait."""
    if e.est_terminal():
        return e.gagnant() * e.joueur
    return max(-valeur_exacte(e.jouer(c)) for c in e.coups_legaux())


def test_joue_un_coup_gagnant_quand_il_en_existe():
    """Fin de partie 4x4 résolue exactement : s'il existe des coups gagnants ET des coups
    qui ne gagnent pas, MCTS doit choisir un coup gagnant (pas forcément le plus rapide)."""
    testees = 0
    for e in positions_aleatoires(4, 1500, graine=1):
        if e.plateau.count(VIDE) > 8:
            continue
        valeurs = {c: -valeur_exacte(e.jouer(c)) for c in e.coups_legaux()}
        if max(valeurs.values()) == 1 and min(valeurs.values()) < 1:
            testees += 1
            assert valeurs[MCTS(300, graine=0)(e)] == 1
    assert testees >= 20


def test_reproductible_avec_graine():
    a = jouer_partie(MCTS(50, graine=3), agent_aleatoire(3), 6).coups
    b = jouer_partie(MCTS(50, graine=3), agent_aleatoire(3), 6).coups
    assert a == b


def test_parties_validees_par_le_verificateur():
    for g in range(4):
        p = jouer_partie(MCTS(50, graine=g), agent_glouton(g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []
        p = jouer_partie(agent_aleatoire(g), MCTS(50, graine=g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []


def test_bat_l_aleatoire():
    victoires = sum(jouer_partie(MCTS(100, graine=g), agent_aleatoire(g), 6).gagnant == NOIR
                    for g in range(10))
    assert victoires >= 8


def test_budget_en_temps_respecte():
    agent = MCTS(temps=0.2, graine=0)
    e = etat_initial(8)
    debut = time.perf_counter()
    coup = agent(e)
    assert time.perf_counter() - debut < 0.5
    assert coup in e.coups_legaux()
    assert agent.stats.iterations > 0


def test_coup_unique_joue_sans_recherche():
    p = [VIDE] * 16
    p[0], p[1] = -NOIR, NOIR
    agent = MCTS(100)
    assert agent(Etat(tuple(p), NOIR, 4)) == PASSE
    assert agent.stats.iterations == 0
