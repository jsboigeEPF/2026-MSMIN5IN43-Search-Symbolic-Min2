"""Deterministic fixtures, reproducible parameters and independent solution checks."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from operator import ne

from csp.constraints import AllDifferent, BinaryConstraint, SumEquals
from csp.model import Problem
from instances.nqueens import nqueens


@dataclass
class Instance:
    id: str
    family: str
    parameters: dict
    problem: Problem
    check_rules: Callable[[Mapping[str, int]], bool]

    def verify(self, assignment: Mapping[str, int] | None) -> bool:
        if not isinstance(assignment, Mapping) or assignment.keys() != set(self.problem.variables):
            return False
        return all(type(v) is int for v in assignment.values()) and self.check_rules(assignment)


def queens_case(n: int) -> Instance:
    def valid(a):
        rows = [a[f"q{i}"] for i in range(n)]
        return (set(rows) == set(range(n))
                and len({i + r for i, r in enumerate(rows)}) == n
                and len({i - r for i, r in enumerate(rows)}) == n)

    return Instance(f"queens-{n}", "nqueens", {"size": n}, nqueens(n), valid)


GRID = ("530070000", "600195000", "098000060", "800060003", "400803001",
        "700020006", "060000280", "000419005", "000080079")


def sudoku_case(name, grid):
    grid = tuple(grid)
    if len(grid) != 9 or any(len(row) != 9 or any(c not in "0123456789" for c in row)
                             for row in grid):
        raise ValueError("Expected nine rows of nine digits")
    cells = [[f"r{r}c{c}" for c in range(9)] for r in range(9)]
    digits = tuple(range(1, 10))
    domains = {cells[r][c]: (int(clue),) if clue != "0" else digits
               for r, row in enumerate(grid) for c, clue in enumerate(row)}
    groups = [*cells, *zip(*cells)]
    for r in (0, 3, 6):
        for c in (0, 3, 6):
            groups.append([cells[i][j] for i in range(r, r+3) for j in range(c, c+3)])
    problem = Problem(tuple(domains), domains, [AllDifferent(tuple(g)) for g in groups])

    def valid(a):
        rows, cols, boxes = ([set() for _ in range(9)] for _ in range(3))
        for r, row in enumerate(grid):
            for c, clue in enumerate(row):
                value = a[cells[r][c]]
                if clue != "0" and value != int(clue):
                    return False
                rows[r].add(value)
                cols[c].add(value)
                boxes[3 * (r // 3) + c // 3].add(value)
        return all(unit == set(digits) for unit in rows + cols + boxes)

    return Instance(name, "sudoku", {"grid": grid}, problem, valid)


def triangle_case(colors):
    vertices = ("a", "b", "c")
    edges = (("a", "b"), ("b", "c"), ("c", "a"))
    palette = tuple(range(colors))
    problem = Problem(vertices, dict.fromkeys(vertices, palette),
                      [BinaryConstraint(u, v, ne) for u, v in edges])

    def valid(a):
        return all(v in palette for v in a.values()) and all(a[u] != a[v] for u, v in edges)

    return Instance(f"triangle-{colors}", "coloring",
                    {"vertices": vertices, "edges": edges, "colors": colors}, problem, valid)


def sum_case():
    domains = {"x": (-3, 0, 4), "y": (2, 5)}
    target = -1
    problem = Problem(tuple(domains), domains, (SumEquals(tuple(domains), target),))

    def valid(a):
        return all(a[k] in values for k, values in domains.items()) and sum(a.values()) == target

    return Instance("sum-negative", "sum", {"domains": domains.copy(), "target": target}, problem, valid)


def catalog() -> tuple[Instance, ...]:
    return (
        *(queens_case(n) for n in (3, 4, 6, 8)),
        sudoku_case("sudoku-classic", GRID),
        sudoku_case("sudoku-conflict", ("550070000", *GRID[1:])),
        triangle_case(2), triangle_case(3), sum_case(),
    )


if __name__ == "__main__":
    import json
    from csp.solver import SolverOptions, Status, solve

    for case in catalog():
        result = solve(case.problem, SolverOptions(propagation=True))
        if result.status == Status.SAT and not case.verify(result.assignment):
            raise ValueError(f"Invalid solution for {case.id}")
        print(json.dumps({"id": case.id, "family": case.family, "parameters": case.parameters,
                          "status": result.status, "assignment": result.assignment}))
