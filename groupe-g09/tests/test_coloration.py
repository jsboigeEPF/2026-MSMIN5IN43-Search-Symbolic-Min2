import networkx as nx
import pytest

from src.heuristiques import dsatur, glouton
from src.instances import generer_instance, graphe_interference
from src.solveur import decider, minimiser
from src.verification import verifier


@pytest.mark.parametrize(
    "graphe, optimum",
    [
        (nx.Graph(), 0),
        (nx.empty_graph(1), 1),
        (nx.empty_graph(5), 1),
        (nx.complete_graph(3), 3),
        (nx.cycle_graph(6), 2),
        (nx.cycle_graph(5), 3),
        (nx.complete_graph(5), 5),
        (nx.complete_bipartite_graph(3, 5), 2),
        (nx.disjoint_union(nx.cycle_graph(5), nx.empty_graph(4)), 3),
    ],
)
@pytest.mark.parametrize("symetrie", [False, True])
def test_optimum_et_preuve(graphe, optimum, symetrie):
    resultat = minimiser(graphe, symetrie=symetrie)

    assert resultat.statut == "OPTIMAL"
    assert resultat.borne_inferieure == resultat.borne_superieure == optimum
    assert verifier(graphe, resultat.couleurs, optimum).valide
    assert any(d.k == optimum - 1 and d.statut == "INFAISABLE" for d in resultat.decisions)
    for methode in (glouton, dsatur):
        coloration = methode(graphe)
        controle = verifier(graphe, coloration.couleurs)
        assert controle.valide
        assert coloration.frequences == controle.frequences >= optimum
        assert coloration.secondes >= 0


def test_verificateur_detecte_les_erreurs():
    resultat = verifier(nx.path_graph(5), {0: 0, 1: 0, 2: True, 3: 7, 9: -1}, k=1)

    assert not resultat.valide
    assert resultat.manquants == (4,)
    assert resultat.inconnus == (9,)
    assert resultat.invalides == (2,)
    assert resultat.conflits == ((0, 1),)
    assert resultat.nombre_conflits == 1
    assert resultat.frequences == 2
    assert not resultat.respecte_limite
    assert verifier(nx.path_graph(2), {0: 10, 1: 20}, k=2).valide


def test_generation_reproductible():
    a = generer_instance(12, 4, graine=9, cote=10)
    b = generer_instance(12, 4, graine=9, cote=10)
    c = generer_instance(12, 4, graine=10, cote=10)

    assert nx.utils.graphs_equal(a, b)
    assert nx.get_node_attributes(a, "position") != nx.get_node_attributes(c, "position")
    assert len(a) == 12
    assert all(0 <= coordonnee < 10 for _, position in a.nodes(data="position") for coordonnee in position)


def test_seuil_inclus_et_sommet_isole():
    graphe = graphe_interference({0: (0, 0), 1: (3, 4), 2: (10, 10)}, 5)
    assert list(graphe.edges) == [(0, 1)]
    assert set(graphe) == {0, 1, 2}


@pytest.mark.parametrize(
    "nombre, seuil, graine, cote",
    [(-1, 2, 0, 1), (True, 2, 0, 1), (1, -2, 0, 1), (1, float("nan"), 0, 1),
     (1, 2, 0.5, 1), (1, 2, 0, 0), (1, 2, 0, float("inf"))],
)
def test_parametres_invalides(nombre, seuil, graine, cote):
    with pytest.raises(ValueError):
        generer_instance(nombre, seuil, graine, cote)


def test_position_invalide():
    with pytest.raises(ValueError):
        graphe_interference({0: (0, float("inf"))}, 5)


def test_dichotomie_sur_clique():
    resultat = minimiser(nx.complete_graph(7))
    assert [d.k for d in resultat.decisions] == [4, 6]
    assert all(d.statut == "INFAISABLE" for d in resultat.decisions)


def test_dichotomie_ameliore_dsatur():
    graphe = nx.Graph()
    graphe.add_nodes_from(range(8))
    graphe.add_edges_from([
        (0, 3), (0, 6), (0, 7), (1, 2), (1, 3), (1, 4),
        (1, 5), (2, 4), (3, 5), (5, 6), (5, 7), (6, 7),
    ])
    assert dsatur(graphe).frequences == 4

    resultat = minimiser(graphe)

    assert [(d.k, d.statut) for d in resultat.decisions] == [
        (3, "FAISABLE"), (2, "INFAISABLE"),
    ]
    assert resultat.statut == "OPTIMAL"
    assert resultat.borne_inferieure == resultat.borne_superieure == 3
    assert verifier(graphe, resultat.couleurs, 3).valide


def test_dsatur_ameliore_glouton_sur_un_chemin():
    graphe = nx.Graph()
    graphe.add_nodes_from([0, 3, 1, 2])
    graphe.add_edges_from([(0, 1), (1, 2), (2, 3)])

    assert glouton(graphe).frequences == 3
    assert dsatur(graphe).frequences == 2


@pytest.mark.parametrize("k", range(6))
def test_coupes_conservent_faisabilite(k):
    graphe = nx.cycle_graph(5)
    avec = decider(graphe, k, symetrie=True)
    sans = decider(graphe, k, symetrie=False)

    assert avec.statut == sans.statut == ("FAISABLE" if k >= 3 else "INFAISABLE")
    if avec.couleurs is not None:
        assert verifier(graphe, avec.couleurs, k).valide


def test_budget_epuise_conserve_coloration_et_bornes():
    graphe = nx.complete_graph(4)
    resultat = minimiser(graphe, secondes=0)

    assert resultat.statut == "NON_PROUVE"
    assert (resultat.borne_inferieure, resultat.borne_superieure) == (2, 4)
    assert resultat.decisions[-1].statut == "INDETERMINE"
    assert verifier(graphe, resultat.couleurs, 4).valide


def test_statut_unknown_du_solveur(monkeypatch):
    from ortools.sat.python import cp_model

    monkeypatch.setattr(cp_model.CpSolver, "solve", lambda self, modele: cp_model.UNKNOWN)
    resultat = minimiser(nx.cycle_graph(5))
    assert resultat.statut == "NON_PROUVE"
    assert resultat.decisions[-1].origine == "UNKNOWN"


def test_statut_feasible_fournit_un_temoin(monkeypatch):
    from ortools.sat.python import cp_model

    resoudre = cp_model.CpSolver.solve

    def signaler_feasible(self, modele):
        assert resoudre(self, modele) in (cp_model.OPTIMAL, cp_model.FEASIBLE)
        return cp_model.FEASIBLE

    monkeypatch.setattr(cp_model.CpSolver, "solve", signaler_feasible)
    graphe = nx.path_graph(3)

    decision = decider(graphe, 2)

    assert decision.statut == "FAISABLE"
    assert decision.origine == "FEASIBLE"
    assert verifier(graphe, decision.couleurs, 2).valide


def test_modele_invalide_est_une_erreur(monkeypatch):
    from ortools.sat.python import cp_model

    monkeypatch.setattr(cp_model.CpSolver, "solve", lambda self, modele: cp_model.MODEL_INVALID)
    with pytest.raises(RuntimeError, match="MODEL_INVALID"):
        decider(nx.path_graph(2), 2)


def test_bornes_egales_sans_preuve_cpsat():
    resultat = minimiser(nx.path_graph(2), secondes=0)
    assert resultat.borne_inferieure == resultat.borne_superieure == 2
    assert resultat.statut == "NON_PROUVE"
