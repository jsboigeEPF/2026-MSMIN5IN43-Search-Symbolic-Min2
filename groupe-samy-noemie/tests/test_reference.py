import unittest
from itertools import combinations
from operator import ne
from unittest.mock import patch

from csp.constraints import BinaryConstraint
from csp.model import Problem
from csp.solver import SolverOptions, Status, solve
from instances.nqueens import nqueens


class ReferenceTests(unittest.TestCase):
    def test_orders_and_repeatability(self):
        variables = ["x", "y"]
        domains = {"y": [2, 1], "x": [2, 1]}
        constraints = [BinaryConstraint("x", "y", ne)]
        problem = Problem(variables, domains, constraints)
        variables.reverse()
        domains["x"].clear()
        constraints.clear()

        for _ in range(2):
            result = solve(problem)
            self.assertEqual(result.status, Status.SAT)
            self.assertEqual(list(result.assignment.items()), [("x", 2), ("y", 1)])
            self.assertNotEqual(result.assignment["x"], result.assignment["y"])
            self.assertEqual((result.stats.nodes, result.stats.backtracks), (3, 0))
            self.assertEqual(dict(problem.domains), {"x": (2, 1), "y": (2, 1)})

    def test_exhausted_frames_and_predicate_order(self):
        problem = Problem(
            ("x", "y"),
            {"x": (1, 2), "y": (2,)},
            (BinaryConstraint("y", "x", lambda y, x: y < x),),
        )
        result = solve(problem)
        self.assertEqual(result.status, Status.UNSAT)
        self.assertIsNone(result.assignment)
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (4, 3))

    def test_conjunction_and_early_pruning(self):
        problem = Problem(
            ("x", "y", "z"),
            {"x": (0,), "y": (0,), "z": (0, 1)},
            (
                BinaryConstraint("x", "y", lambda x, y: x == y),
                BinaryConstraint("y", "x", ne),
            ),
        )
        result = solve(problem)
        self.assertEqual(result.status, Status.UNSAT)
        self.assertEqual(result.stats.nodes, 2)

    def test_empty_domain_and_empty_problem(self):
        result = solve(Problem(("x",), {"x": ()}, ()))
        self.assertEqual(result.status, Status.UNSAT)
        self.assertIsNone(result.assignment)
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (0, 1))
        empty = solve(Problem((), {}, ()))
        self.assertEqual((empty.status, empty.assignment), (Status.SAT, {}))

    def test_zero_and_expiry_during_predicate(self):
        result = solve(Problem((), {}, ()), SolverOptions(0))
        self.assertEqual((result.status, result.assignment), (Status.TIMEOUT, None))
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (0, 0))

        now = 0.0

        def late_contradiction(x, y):
            nonlocal now
            now = 2.0
            return False

        problem = Problem(
            ("x", "y"), {"x": (1,), "y": (1,)},
            (BinaryConstraint("x", "y", late_contradiction),),
        )
        with patch("csp.solver.monotonic", side_effect=lambda: now):
            result = solve(problem, SolverOptions(1))
        self.assertEqual((result.status, result.assignment), (Status.TIMEOUT, None))
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (2, 0))
        self.assertEqual(result.stats.elapsed_s, 2.0)

    def test_invalid_inputs(self):
        for domain in ((True,), (1, 1), (1.0,), {1, 2}):
            with self.subTest(domain=domain), self.assertRaises(ValueError):
                Problem(("x",), {"x": domain}, ())
        with self.assertRaises(ValueError):
            Problem(("x",), {"x": (1,)}, (BinaryConstraint("x", "y", ne),))
        with self.assertRaises(ValueError):
            solve(Problem((), {}, ()), SolverOptions(float("nan")))

    def test_nqueens(self):
        result = solve(nqueens(4))
        self.assertEqual(result.status, Status.SAT)
        self.assertEqual(set(result.assignment), {"q0", "q1", "q2", "q3"})
        rows = [result.assignment[f"q{i}"] for i in range(4)]
        self.assertEqual(set(rows), set(range(4)))
        for i, j in combinations(range(4), 2):
            self.assertNotEqual(abs(rows[i] - rows[j]), j - i)
        result = solve(nqueens(3))
        self.assertEqual((result.status, result.assignment), (Status.UNSAT, None))
