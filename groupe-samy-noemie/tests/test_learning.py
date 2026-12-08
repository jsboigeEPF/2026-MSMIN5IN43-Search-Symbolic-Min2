import unittest
from itertools import permutations
from operator import ne
from unittest.mock import patch

from csp.constraints import BinaryConstraint
from csp.learning import NogoodMemory
from csp.model import Problem
from csp.solver import SolverOptions, Status, solve
from instances.nqueens import nqueens


class LearningTests(unittest.TestCase):
    def test_reuse_across_branches_and_fresh_memory_per_call(self):
        calls = []

        def different(x, y):
            calls.append((x, y))
            return x != y

        problem = Problem(
            ("irrelevant", "x", "y"), {"irrelevant": (0, 1), "x": (0,), "y": (0,)},
            (BinaryConstraint("x", "y", different),),
        )
        for _ in range(2):
            calls.clear()
            result = solve(problem, SolverOptions(learning=True))
            self.assertEqual(result.status, Status.UNSAT)
            self.assertEqual((result.stats.nogoods_added, result.stats.nogood_hits), (1, 1))
            self.assertEqual(calls, [(0, 0)])
        reference = solve(problem)
        self.assertEqual((reference.stats.nogoods_added, reference.stats.nogood_hits), (0, 0))

    def test_partial_nogood_does_not_prune_solution(self):
        problem = Problem(
            ("x", "y"), {"x": (0, 1), "y": (0, 1)},
            (BinaryConstraint("x", "y", ne),),
        )
        result = solve(problem, SolverOptions(learning=True))
        self.assertEqual(result.assignment, {"x": 0, "y": 1})
        self.assertEqual((result.stats.nogoods_added, result.stats.nogood_hits), (1, 0))
        memory = NogoodMemory(2)
        memory.add({"x": 0, "y": 0})
        self.assertFalse(memory.matches({"x": 0}, lambda: False))
        self.assertFalse(memory.matches({"x": 0, "y": 1}, lambda: False))
        self.assertTrue(memory.matches({"x": 0, "y": 0, "z": 2}, lambda: False))

    def test_fifo_duplicates_zero_capacity_and_validation(self):
        memory = NogoodMemory(2)
        for conflict in ({"x": 0}, {"x": 1}, {"x": 0}, {"y": 0}):
            memory.add(conflict)
        self.assertEqual(memory.additions, 3)
        self.assertFalse(memory.matches({"x": 0}, lambda: False))
        self.assertTrue(memory.matches({"x": 1}, lambda: False))
        disabled = NogoodMemory(0)
        disabled.add({})
        self.assertFalse(disabled.matches({}, lambda: False))
        self.assertEqual(disabled.additions, 0)
        for limit in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                solve(Problem((), {}, ()), SolverOptions(learning=True, nogood_limit=limit))

    def test_timeout_creates_no_nogood(self):
        for propagation, heuristics in ((False, False), (True, False), (False, True)):
            now = 0.0

            def late(x, y):
                nonlocal now
                now = 2.0
                return False

            problem = Problem(("x", "y"), {"x": (0,), "y": (0,)},
                              (BinaryConstraint("x", "y", late),))
            with patch("csp.solver.monotonic", side_effect=lambda: now):
                result = solve(problem, SolverOptions(
                    time_limit_s=1, learning=True, propagation=propagation, heuristics=heuristics,
                ))
            self.assertEqual(result.status, Status.TIMEOUT)
            self.assertEqual((result.stats.nogoods_added, result.stats.nogood_hits), (0, 0))
        memory = NogoodMemory(2)
        memory.add({"x": 1})
        self.assertIsNone(memory.matches({"x": 1}, lambda: True))
        self.assertEqual(memory.hits, 0)

    def test_propagation_conflicts_have_no_solution_extension(self):
        recorded = []
        original_add = NogoodMemory.add

        def record(memory, conflict):
            recorded.append(dict(conflict))
            original_add(memory, conflict)

        with patch.object(NogoodMemory, "add", record):
            result = solve(nqueens(4), SolverOptions(propagation=True, learning=True))
        self.assertEqual(result.status, Status.SAT)
        self.assertTrue(recorded)
        solutions = [
            dict(zip(("q0", "q1", "q2", "q3"), rows))
            for rows in permutations(range(4))
            if all(abs(rows[i] - rows[j]) != j - i for i in range(4) for j in range(i + 1, 4))
        ]
        for nogood in recorded:
            for solution in solutions:
                self.assertFalse(nogood.items() <= solution.items())
