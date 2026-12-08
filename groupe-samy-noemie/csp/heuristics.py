"""Stable variable and value ordering for backtracking."""

from collections.abc import Callable, Mapping, Sequence

from csp.constraints import Constraint


def select_variable(
    domains: Mapping[str, tuple[int, ...]],
    assignment: Mapping[str, int],
    neighbors: Mapping[str, Mapping[str, Sequence[Constraint]]],
) -> str:
    """Choose minimum remaining values, then maximum unassigned degree."""
    return min(
        (var for var in domains if var not in assignment),
        key=lambda var: (
            len(domains[var]),
            -sum(other not in assignment for other in neighbors[var]),
        ),
    )


def order_values(
    var: str,
    domains: Mapping[str, tuple[int, ...]],
    assignment: Mapping[str, int],
    neighbors: Mapping[str, Sequence[Constraint]],
    expired: Callable[[], bool],
) -> tuple[int, ...] | None:
    """Rank by immediate neighbor values ruled out, or return None on timeout."""
    probe = dict(assignment)
    remaining = [(other, checks) for other, checks in neighbors.items() if other not in assignment]
    scores = {}
    for value in domains[var]:
        if expired():
            return None
        probe[var] = value
        eliminated = 0
        for other, checks in remaining:
            for candidate in domains[other]:
                probe[other] = candidate
                for constraint in checks:
                    consistent = constraint.is_consistent(probe)
                    if expired():
                        return None
                    if not consistent:
                        eliminated += 1
                        break
            del probe[other]
        scores[value] = eliminated
    return tuple(sorted(domains[var], key=scores.__getitem__))
