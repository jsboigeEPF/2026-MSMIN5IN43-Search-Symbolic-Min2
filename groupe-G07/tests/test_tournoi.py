import pytest

from src.agents.alphabeta import AlphaBeta
from src.agents.baselines import agent_aleatoire, agent_glouton
from src.agents.mcts import MCTS
from src.experiences.tournoi import analyser, defaites, elo, rapport, tournoi, wilson


def _partie(noir, blanc, gagnant):
    return {"noir": noir, "blanc": blanc, "gagnant": gagnant}


def test_elo_symetrique_et_centre():
    parties = [_partie("a", "b", 1), _partie("b", "a", 1)] * 10
    cote = elo(["a", "b"], parties)
    assert cote["a"] == pytest.approx(1500) and cote["b"] == pytest.approx(1500)


def test_elo_ordonne_et_fini_meme_sans_aucune_victoire():
    # a bat b, b bat c, a bat c : toujours (c ne gagne jamais)
    parties = []
    for x, y in (("a", "b"), ("b", "c"), ("a", "c")):
        parties += [_partie(x, y, 1), _partie(y, x, -1)] * 10
    cote = elo(["a", "b", "c"], parties)
    assert cote["a"] > cote["b"] > cote["c"] > 0
    assert sum(cote.values()) / 3 == pytest.approx(1500)


def test_elo_ecart_attendu():
    # 75 % de score <=> environ +191 Elo (400 * log10(3))
    parties = [_partie("a", "b", 1)] * 300 + [_partie("a", "b", -1)] * 100
    cote = elo(["a", "b"], parties)
    assert cote["a"] - cote["b"] == pytest.approx(191, abs=3)


def test_wilson():
    lo, hi = wilson(20, 40)
    assert lo < 0.5 < hi and hi - lo == pytest.approx(0.30, abs=0.02)
    assert wilson(40, 40)[1] == 1.0


def test_tournoi_round_robin_verifie_et_alterne():
    fabriques = {"aleatoire": agent_aleatoire, "glouton": agent_glouton,
                 "alphabeta": lambda g: AlphaBeta(temps=0.005),
                 "mcts": lambda g: MCTS(temps=0.005, graine=g)}
    parties = tournoi(fabriques, n=6, parties=4, journal=lambda _: None)
    assert len(parties) == 6 * 4                          # 6 paires, 4 parties chacune
    for nom in fabriques:
        mes = [p for p in parties if nom in (p["noir"], p["blanc"])]
        assert sum(p["noir"] == nom for p in mes) == len(mes) // 2   # couleurs alternées
    p = next(p for p in parties if p["noir"] == "alphabeta")
    assert p["effort"]["alphabeta"] > 0 and p["effort"].get("aleatoire", None) is None
    an = analyser(parties)
    assert an["glouton"]["non_glouton"] == 0              # par définition
    assert isinstance(defaites(parties, "alphabeta"), list)
    assert "| Rang |" in rapport(parties)
