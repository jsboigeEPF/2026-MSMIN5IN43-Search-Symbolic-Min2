import unittest

from csp.solver import SolverOptions, solve
from instances.catalog import catalog, sudoku_case


class InstanceTests(unittest.TestCase):
    def test_control_cases(self):
        expected = {"queens-3": "UNSAT", "queens-4": "SAT", "queens-6": "SAT",
                    "queens-8": "SAT", "sudoku-classic": "SAT", "sudoku-conflict": "UNSAT",
                    "triangle-2": "UNSAT", "triangle-3": "SAT", "sum-negative": "SAT"}
        cases = catalog()
        self.assertCountEqual([c.id for c in cases], expected.keys())
        for case in cases:
            with self.subTest(case=case.id):
                result = solve(case.problem, SolverOptions(propagation=True))
                self.assertEqual(result.status, expected[case.id])
                if result.status == "SAT":
                    self.assertTrue(case.verify(result.assignment))
                    self.assertFalse(case.verify({}))
                    self.assertFalse(case.verify(dict.fromkeys(result.assignment, 0)))
                else:
                    self.assertIsNone(result.assignment)

    def test_invalid_assignments(self):
        cases = {c.id: c for c in catalog()}
        self.assertFalse(cases["queens-4"].verify({f"q{i}": i for i in range(4)}))
        self.assertFalse(cases["triangle-3"].verify({"a": 0, "b": 1, "c": 3}))
        self.assertFalse(cases["sum-negative"].verify({"x": -4, "y": 3}))
        blank = sudoku_case("blank", ("000000000",) * 9)
        latin = {f"r{r}c{c}": 1 + (r+c) % 9 for r in range(9) for c in range(9)}
        self.assertFalse(blank.verify(latin))  # Valid rows and columns, invalid boxes.
