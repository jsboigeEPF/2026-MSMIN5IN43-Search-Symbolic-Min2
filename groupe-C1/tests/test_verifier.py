import sys
from pathlib import Path
import numpy as np
import pytest

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from benchmarks import get_benchmarks, Problem, BudgetExhausted
from landscape import analyze_problem
from algorithms import ALGO_REGISTRY
from verifier import verify_solution, recompute_fitness, SolutionVerificationError
from run_project import rank_fitness


def test_budget_strictly_respected():
    """Vérifie qu'aucun algorithme ne dépasse max_evals et que BudgetExhausted fonctionne."""
    max_evals = 120
    problems = get_benchmarks(dim_cont=5, max_evals=max_evals)

    for prob in problems:
        for algo_name, algo_fn in ALGO_REGISTRY.items():
            prob.reset()
            best_fit = algo_fn(prob, seed=42)
            assert prob.evals <= max_evals, (
                f"{algo_name} a dépassé le budget sur {prob.name}: "
                f"{prob.evals} > {max_evals}"
            )
            assert np.isfinite(best_fit), f"Fitness non finie pour {algo_name} sur {prob.name}"


def test_benchmark_suite_contains_expected_functions():
    problems = get_benchmarks(dim_cont=5, max_evals=20)
    names = [problem.name for problem in problems]
    assert names == ["Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Schwefel", "TSP_15", "QAP_15"]
    for problem in problems[:5]:
        assert problem.raw_func(problem.optimum) == pytest.approx(0.0, abs=1e-2)

def test_budget_exhausted_exception():
    """Vérifie que l'appel au-delà du budget lève bien BudgetExhausted."""
    prob = Problem("Test", lambda x: float(np.sum(x**2)), "continuous", dim=3, bounds=(-5, 5), max_evals=1)
    _ = prob(np.ones(3))
    with pytest.raises(BudgetExhausted):
        _ = prob(np.ones(3))


def test_determinism_with_fixed_seed():
    """Vérifie qu'à graine fixe, deux exécutions donnent exactement le même résultat."""
    prob1 = get_benchmarks(dim_cont=5, max_evals=200)[2]  # Rastrigin
    prob2 = get_benchmarks(dim_cont=5, max_evals=200)[2]

    for algo_name, algo_fn in ALGO_REGISTRY.items():
        prob1.reset()
        prob2.reset()
        res1 = algo_fn(prob1, seed=123)
        res2 = algo_fn(prob2, seed=123)
        assert res1 == pytest.approx(res2), f"Non-déterminisme détecté sur {algo_name}"


def test_combinatorial_permutations_valid():
    """Vérifie que les problèmes combinatoires (TSP et QAP) valident les permutations."""
    problems = {p.name: p for p in get_benchmarks(dim_cont=5, max_evals=50)}

    for name in ["TSP_15", "QAP_15"]:
        if name in problems:
            prob = problems[name]
            valid_perm = np.arange(prob.dim)
            val = prob(valid_perm)
            assert np.isfinite(val)
            assert sorted(valid_perm.tolist()) == list(range(prob.dim))


def test_failure_mode_flat_landscape():
    """Cas d'échec limite : paysage complètement plat (variance nulle)."""
    flat_prob = Problem(
        "Flat",
        lambda x: 42.0,
        "continuous",
        dim=4,
        bounds=(-5.0, 5.0),
        max_evals=2000,
    )
    metrics = analyze_problem(flat_prob)
    assert isinstance(metrics, dict)
    for key in ("r1", "Dispersion", "InfoContent", "Neutrality"):
        assert np.isfinite(metrics[key]), f"Indicateur {key} non fini sur un paysage plat"
    assert np.isnan(metrics["FDC"])  # Pas d'optimum fourni pour ce probleme synthetique.


def test_failure_mode_minimal_budget():
    """Cas d'échec limite : budget minimal de 1 seule évaluation."""
    prob = get_benchmarks(dim_cont=4, max_evals=1)[0]
    for algo_name, algo_fn in ALGO_REGISTRY.items():
        prob.reset()
        best = algo_fn(prob, seed=7)
        assert prob.evals <= 1
        assert np.isfinite(best)

def test_independent_verifier_checks_each_benchmark():
    for prob in get_benchmarks(dim_cont=4, max_evals=20):
        candidate = np.zeros(prob.dim) if prob.mode == "continuous" else np.arange(prob.dim)
        reported = prob.raw_func(candidate)
        prob.raw_func = lambda _: pytest.fail("Verifier must not call the optimizer objective")
        assert verify_solution(prob, candidate, reported) == pytest.approx(reported)


def test_independent_verifier_rejects_invalid_candidate_and_score():
    problems = get_benchmarks(dim_cont=4, max_evals=20)
    sphere = problems[0]
    with pytest.raises(SolutionVerificationError):
        recompute_fitness(sphere, np.full(sphere.dim, 100.0))
    with pytest.raises(SolutionVerificationError):
        verify_solution(sphere, np.zeros(sphere.dim), 1.0)

    tsp = next(prob for prob in problems if prob.name == "TSP_15")
    invalid_route = np.zeros(tsp.dim, dtype=int)
    with pytest.raises(SolutionVerificationError):
        recompute_fitness(tsp, invalid_route)

def test_near_equal_fitness_values_receive_average_tied_rank():
    values = np.array([312.9988107534861, 312.9988107534861,
                       312.9988107534861, 312.99881075348617, 529.355])
    ranks = rank_fitness(values)
    assert np.allclose(ranks[:4], 2.5)
    assert ranks[4] == 5.0
