import unittest
from operator import eq, le, ne
from unittest.mock import patch

from csp.constraints import BinaryConstraint
from csp.heuristics import order_values
from csp.model import Problem
from csp.solver import SolverOptions, Status, solve


class HeuristicsTests(unittest.TestCase):
    def test_mrv_uses_filtered_domain(self):
        problem = Problem(
            ("x", "y", "z"), {"x": (1, 2), "y": (1, 2, 3), "z": (2,)},
            (BinaryConstraint("y", "z", eq),),
        )
        without_propagation = solve(problem, SolverOptions(heuristics=True))
        with_propagation = solve(problem, SolverOptions(propagation=True, heuristics=True))
        self.assertEqual(next(iter(without_propagation.assignment)), "z")
        # Propagation makes y a singleton too, with matching degree.
        self.assertEqual(next(iter(with_propagation.assignment)), "y")

    def test_degree_ignores_assigned_neighbors_and_breaks_ties_stably(self):
        problem = Problem(
            ("a", "b", "c", "d", "x"),
            {"a": (1, 2), "b": (1, 2), "c": (1, 2), "d": (1, 2), "x": (0,)},
            (BinaryConstraint("x", "a", ne), BinaryConstraint("x", "b", ne),
             BinaryConstraint("c", "d", ne)),
        )
        result = solve(problem, SolverOptions(heuristics=True))
        self.assertEqual(result.status, Status.SAT)
        self.assertEqual(list(result.assignment)[:2], ["x", "c"])

    def test_lcv_prefers_fewer_eliminations_and_leaves_inputs_intact(self):
        domains = {"x": (2, 0, 1), "y": (1, 2), "z": (0,)}
        assignment = {"z": 0}
        constraint = BinaryConstraint("x", "y", le)
        values = order_values("x", domains, assignment, {"y": (constraint,)}, lambda: False)
        self.assertEqual(values, (0, 1, 2))
        self.assertEqual(domains, {"x": (2, 0, 1), "y": (1, 2), "z": (0,)})
        self.assertEqual(assignment, {"z": 0})

        problem = Problem(("x", "y"), {"x": (2, 1), "y": (1, 2)}, (constraint,))
        self.assertEqual(solve(problem).assignment, {"x": 2, "y": 2})
        self.assertEqual(solve(problem, SolverOptions(heuristics=True)).assignment,
                         {"x": 1, "y": 1})

    def test_expiry_during_lcv_is_not_a_search_node(self):
        now = 0.0

        def late(x, y):
            nonlocal now
            now = 2.0
            return x == y

        problem = Problem(
            ("x", "y"), {"x": (1,), "y": (1,)}, (BinaryConstraint("x", "y", late),),
        )
        with patch("csp.solver.monotonic", side_effect=lambda: now):
            result = solve(problem, SolverOptions(time_limit_s=1, heuristics=True))
        self.assertEqual(result.status, Status.TIMEOUT)
        self.assertEqual((result.stats.nodes, result.stats.backtracks), (0, 0))
