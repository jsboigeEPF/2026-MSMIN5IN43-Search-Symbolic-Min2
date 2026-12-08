"""Build and solve a binary N-queens instance."""

import argparse
from itertools import combinations

from csp.constraints import BinaryConstraint
from csp.model import Problem
from csp.solver import solve


def nqueens(size: int) -> Problem:
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValueError("Board size must be a positive integer")
    columns = tuple(f"q{i}" for i in range(size))
    rows = tuple(range(size))
    constraints = [
        BinaryConstraint(columns[i], columns[j], _compatible_rows(j - i))
        for i, j in combinations(range(size), 2)
    ]
    return Problem(columns, dict.fromkeys(columns, rows), constraints)


def _compatible_rows(column_distance: int):
    def compatible(first: int, second: int) -> bool:
        return first != second and abs(first - second) != column_distance

    return compatible


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", type=int)
    args = parser.parse_args()
    if args.size <= 0:
        parser.error("size must be a positive integer")
    result = solve(nqueens(args.size))
    print(result.status)
    if result.assignment is not None:
        print(result.assignment)


if __name__ == "__main__":
    main()
