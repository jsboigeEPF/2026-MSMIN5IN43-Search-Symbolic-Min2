import random
import time

import pytest

from src.agents.baselines import agent_aleatoire, agent_glouton
from src.jeu.partie import jouer_partie
from src.agents.alphabeta import GAGNE, AlphaBeta, evaluer, table_positions
from src.jeu.othello import NOIR, PASSE, VIDE, Etat, etat_initial
from src.verification.verificateur import verifier_partie


def positions_aleatoires(n, nb, graine=0, max_coups=None):
    """Positions non terminales atteintes par des coups au hasard."""
    rng = random.Random(graine)
    res = []
    while len(res) < nb:
        e = etat_initial(n)
        for _ in range(rng.randint(0, max_coups or n * n)):
            if e.est_terminal():
                break
            e = e.jouer(rng.choice(e.coups_legaux()))
        if not e.est_terminal():
            res.append(e)
    return res


def test_table_positions_8x8():
    t = table_positions(8)
    assert t[0] == t[7] == t[56] == t[63] == 100      # coins
    assert t[9] == -50                                 # case X (b2)
    assert t[1] == t[8] == -20                         # cases C (b1, a2)
    assert t[3] == 10 and t[27] == 1                   # bord, centre


def test_evaluation_terminale():
    p = [VIDE] * 16
    p[0] = p[5] = NOIR
    e = Etat(tuple(p), NOIR, 4)                        # partie finie, Noir gagne 2-0
    assert evaluer(e) == GAGNE + 2
    assert evaluer(Etat(tuple(p), -NOIR, 4)) == -GAGNE - 2


@pytest.mark.parametrize("profondeur", [1, 2, 3])
def test_elagage_ne_change_pas_la_valeur(profondeur):
    """Invariant d'alpha-beta : même valeur que negamax sans coupure, avec ou sans tri."""
    for e in positions_aleatoires(6, 15, graine=profondeur):
        ref = AlphaBeta(profondeur, elagage=False, ordonner=False).chercher(e, profondeur)[0]
        assert AlphaBeta(profondeur).chercher(e, profondeur)[0] == pytest.approx(ref)
        assert AlphaBeta(profondeur, ordonner=False).chercher(e, profondeur)[0] == pytest.approx(ref)


def test_elagage_visite_moins_de_noeuds():
    sans, avec = AlphaBeta(3, elagage=False), AlphaBeta(3)
    for e in positions_aleatoires(6, 10):
        sans.chercher(e, 3)
        avec.chercher(e, 3)
    assert avec.stats.noeuds < sans.stats.noeuds


def test_trouve_un_coup_gagnant_immediat():
    """Sur des positions 4x4 où un coup termine la partie en gagnant, l'agent le joue."""
    trouvees = 0
    for e in positions_aleatoires(4, 1500, graine=1):
        coups = [c for c in e.coups_legaux() if c != PASSE]
        gagnants = [c for c in coups if (f := e.jouer(c)).est_terminal() and f.gagnant() == e.joueur]
        if gagnants and len(gagnants) < len(coups):
            trouvees += 1
            assert AlphaBeta(1)(e) in gagnants
    assert trouvees >= 5  # le test porte bien sur des cas réels


def test_coups_legaux_et_parties_validees():
    for g in range(5):
        p = jouer_partie(AlphaBeta(2), agent_aleatoire(g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []
        p = jouer_partie(agent_glouton(g), AlphaBeta(2), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []


def test_bat_largement_l_aleatoire():
    victoires = sum(jouer_partie(AlphaBeta(2), agent_aleatoire(g), 6).gagnant == NOIR for g in range(20))
    assert victoires >= 16


def test_budget_en_temps_respecte():
    agent = AlphaBeta(temps=0.2)
    e = etat_initial(8)
    debut = time.perf_counter()
    coup = agent(e)
    assert time.perf_counter() - debut < 0.6
    assert coup in e.coups_legaux()
    assert agent.stats.profondeur_atteinte >= 1


def test_coup_unique_joue_sans_recherche():
    p = [VIDE] * 16
    p[0], p[1] = -NOIR, NOIR
    e = Etat(tuple(p), NOIR, 4)                        # Noir doit passer
    agent = AlphaBeta(3)
    assert agent(e) == PASSE
    assert agent.stats.noeuds == 0
