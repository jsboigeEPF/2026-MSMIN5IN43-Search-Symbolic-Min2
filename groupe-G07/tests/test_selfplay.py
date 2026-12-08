import numpy as np
import pytest

from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts_politique import MCTSPolitique
from src.apprentissage.politique import Politique, caracteristiques, classes_symetrie
from src.apprentissage.selfplay import generation, partie_selfplay
from src.jeu.othello import etat_initial
from src.jeu.partie import jouer_partie
from src.verification.verificateur import verifier_partie


def test_classes_de_symetrie():
    cls, k = classes_symetrie(8)
    assert k == 10
    assert cls[0] == cls[7] == cls[56] == cls[63]          # 4 coins
    assert cls[1] == cls[8] == cls[6] == cls[15] == cls[57] == cls[62]  # cases C
    assert classes_symetrie(6)[1] == 6


def test_politique_uniforme():
    e = etat_initial(6)
    coups = e.coups_et_retournes()
    assert Politique.uniforme(6).probas(coups) == pytest.approx([0.25] * 4)


def test_probas_valides():
    pol = Politique(6, np.random.default_rng(0).normal(size=7))
    e = etat_initial(6).jouer(etat_initial(6).coups_legaux()[0])
    p = pol.probas(e.coups_et_retournes())
    assert all(x > 0 for x in p) and sum(p) == pytest.approx(1)


def test_coups_et_retournes_coherent_avec_le_moteur():
    e = etat_initial(8)
    for _ in range(10):
        assert [c for c, _ in e.coups_et_retournes()] == e.coups_legaux()
        assert all(e.nb_retournes(c) == nb for c, nb in e.coups_et_retournes())
        e = e.jouer(e.coups_legaux()[-1])


def test_entrainement_fait_baisser_la_perte_et_apprend_les_coins():
    """Cible synthétique : toute la masse sur le coin quand il est jouable."""
    cls, k = classes_symetrie(6)
    rng = np.random.default_rng(0)
    donnees = []
    for _ in range(50):
        cases = rng.choice(36, size=5, replace=False)
        cases[0] = 0                                       # le coin a1 fait partie des coups
        coups = [(int(c), int(rng.integers(1, 5))) for c in cases]
        pi = np.zeros(5)
        pi[0] = 1.0
        phi = caracteristiques(etat_initial(6), coups)
        donnees.append((phi, pi))
    pol = Politique.uniforme(6)
    pertes = pol.entrainer(donnees, epoques=200)
    assert pertes[-1] < pertes[0] * 0.5
    assert pol.theta[cls[0]] == max(pol.theta[:k])


def test_sauvegarde_aller_retour(tmp_path):
    pol = Politique(6, np.arange(7, dtype=float))
    pol.sauver(tmp_path / "p.npz")
    lu = Politique.charger(tmp_path / "p.npz")
    assert lu.n == 6 and np.array_equal(lu.theta, pol.theta)


def test_mcts_politique_parties_validees():
    pol = Politique(6, np.random.default_rng(1).normal(size=7))
    for g in range(3):
        p = jouer_partie(MCTSPolitique(pol, 40, graine=g), agent_glouton(g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []
        p = jouer_partie(agent_aleatoire(g), MCTSPolitique(pol, 40, graine=g), 6)
        assert verifier_partie(p.n, p.coups, p.score) == []


def test_partie_selfplay_produit_des_exemples_valides():
    coups, score, exemples = partie_selfplay(Politique.uniforme(6), 30, 6, graine=0)
    assert verifier_partie(6, coups, score) == []
    assert exemples
    for phi, pi in exemples:
        assert phi.shape == (len(pi), 7)
        assert pi.sum() == pytest.approx(1) and (pi >= 0).all()


def test_temperature_accentue_la_cible():
    _, _, chaud = partie_selfplay(Politique.uniforme(6), 60, 6, graine=0, temperature=1.0)
    _, _, froid = partie_selfplay(Politique.uniforme(6), 60, 6, graine=0, temperature=0.25)
    assert len(chaud) == len(froid)
    for (_, pi), (_, cible) in zip(chaud, froid):
        assert cible.max() >= pi.max() - 1e-12
        assert int(np.argmax(cible)) == int(np.argmax(pi))


def test_generation_reproductible():
    a, rej_a = generation(Politique.uniforme(6), 2, 20, graine=5)
    b, rej_b = generation(Politique.uniforme(6), 2, 20, graine=5)
    assert rej_a == rej_b == 0
    assert len(a) == len(b) and all(np.array_equal(x[1], y[1]) for x, y in zip(a, b))
