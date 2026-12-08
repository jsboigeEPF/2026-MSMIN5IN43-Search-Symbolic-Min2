import random
import unittest
from itertools import product
from operator import eq, lt, ne
from unittest.mock import patch

from csp.constraints import AllDifferent, BinaryConstraint, SumEquals
from csp.model import Problem
from csp.learning import NogoodMemory
from csp.propagation import propagate
from csp.solver import SolverOptions, Status, solve
from instances.nqueens import nqueens


class PropagationTests(unittest.TestCase):
    def test_arcs_both_directions_and_chain(self):
        problem = Problem(
            ("x", "y", "z"), {"x": (1, 2, 3), "y": (1, 2, 3), "z": (2,)},
            (BinaryConstraint("x", "y", lt), BinaryConstraint("y", "z", eq)),
        )
        domains = dict(problem.domains)
        self.assertTrue(propagate(problem, domains))
        self.assertEqual(domains, {"x": (1,), "y": (2,), "z": (2,)})
        reverse = Problem(("x", "y"), {"x": (2,), "y": (1, 2, 3)},
                          (BinaryConstraint("x", "y", lt),))
        domains = dict(reverse.domains)
        self.assertTrue(propagate(reverse, domains))
        self.assertEqual(domains["y"], (3,))

    def test_multiple_constraints_on_pair(self):
        problem = Problem(("x", "y"), {"x": (1, 2), "y": (1,)},
                          (BinaryConstraint("x", "y", eq), BinaryConstraint("y", "x", ne)))
        self.assertFalse(propagate(problem, dict(problem.domains)))

    def test_globals_and_mixed_fixed_point(self):
        problem = Problem(
            ("x", "y", "z"), {"x": (-3, 0, 4), "y": (2,), "z": (-3, 2)},
            (AllDifferent(("y", "z")), BinaryConstraint("x", "z", eq),
             SumEquals(("x", "y"), -1)),
        )
        domains = dict(problem.domains)
        self.assertTrue(propagate(problem, domains))
        self.assertEqual(domains, {"x": (-3,), "y": (2,), "z": (-3,)})
        duplicate = Problem(("x", "y"), {"x": (1,), "y": (1,)},
                            (AllDifferent(("x", "y")),))
        self.assertFalse(propagate(duplicate, dict(duplicate.domains)))
        holes = Problem(("x", "y"), {"x": (-2, 2), "y": (-2, 2)},
                        (SumEquals(("x", "y"), 1),))
        self.assertEqual(solve(holes, SolverOptions(propagation=True)).status, Status.UNSAT)

    def test_restore_after_backtracking(self):
        problem = nqueens(4)
        original = dict(problem.domains)
        # The first row (0) fails, the second row has a solution.
        for enabled in (True, False, True):
            result = solve(problem, SolverOptions(propagation=enabled))
            self.assertEqual(result.status, Status.SAT)
            self.assertEqual(result.assignment["q0"], 1)
            self.assertEqual(dict(problem.domains), original)

    def test_empty_scopes_and_partial_checks(self):
        self.assertFalse(AllDifferent(("x", "y", "z")).is_consistent({"x": 1, "y": 1}))
        for enabled in (False, True):
            for target in (0, 1):
                result = solve(Problem((), {}, (AllDifferent(()), SumEquals((), target))),
                               SolverOptions(propagation=enabled))
                self.assertEqual(result.status, Status.SAT if target == 0 else Status.UNSAT)
        for scope in (("x", "x"), "xy", { "x", "y" }):
            with self.assertRaises(ValueError):
                AllDifferent(scope)
        with self.assertRaises(ValueError):
            SumEquals(("x",), True)
        with self.assertRaises(ValueError):
            Problem(("x",), {"x": (1,)}, (AllDifferent(("y",)),))

    def test_timeout_during_initial_propagation(self):
        now = 0.0
        def late(x, y):
            nonlocal now
            now = 2.0
            return False
        problem = Problem(("x", "y"), {"x": (1,), "y": (2,)},
                          (BinaryConstraint("x", "y", late),))
        with patch("csp.solver.monotonic", side_effect=lambda: now):
            result = solve(problem, SolverOptions(1, propagation=True))
        self.assertEqual(result.status, Status.TIMEOUT)
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (0, 0))

    def test_exhaustive_oracle(self):
        rng = random.Random(42)
        for case in range(150):
            domains = {var: tuple(rng.sample((-2, 0, 1, 3), rng.randint(1, 4)))
                       for var in ("x", "y", "z")}
            target = rng.randint(-6, 9)
            distinct = bool(rng.getrandbits(1))
            constraints = [BinaryConstraint("y", "x", lt), SumEquals(("x", "y", "z"), target)]
            if distinct:
                constraints.append(AllDifferent(("x", "y", "z")))
            problem = Problem(("x", "y", "z"), domains, constraints)
            solutions = [
                values for values in product(*domains.values())
                if values[1] < values[0] and sum(values) == target
                and (not distinct or len(set(values)) == 3)
            ]
            filtered = dict(domains)
            consistent = propagate(problem, filtered)
            for solution in solutions:
                self.assertTrue(consistent)
                self.assertTrue(all(value in filtered[var] for var, value in zip(domains, solution)))
            original_add = NogoodMemory.add

            def verify_nogood(memory, conflict):
                for values in solutions:
                    self.assertFalse(conflict.items() <= dict(zip(domains, values)).items())
                original_add(memory, conflict)

            for enabled, heuristics, learning in product((False, True), repeat=3):
                with self.subTest(case=case, propagation=enabled, heuristics=heuristics, learning=learning):
                    with patch.object(NogoodMemory, "add", verify_nogood):
                        result = solve(problem, SolverOptions(
                            propagation=enabled, heuristics=heuristics, learning=learning,
                            nogood_limit=2,
                        ))
                    self.assertEqual(result.status, Status.SAT if solutions else Status.UNSAT)
                    if solutions:
                        self.assertIn(tuple(result.assignment[var] for var in domains), solutions)
