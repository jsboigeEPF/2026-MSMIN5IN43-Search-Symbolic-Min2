"""AC-3 arcs and simple global filters sharing a work queue."""

from collections import defaultdict, deque
from collections.abc import Callable

from csp.constraints import AllDifferent, BinaryConstraint, SumEquals
from csp.model import Problem


class PropagationTimeout(Exception):
    """The cooperative deadline expired during filtering."""


def propagate(
    problem: Problem,
    domains: dict[str, tuple[int, ...]],
    expired: Callable[[], bool] = lambda: False,
) -> bool:
    """Filter domains in place. False proves contradiction; timeout raises."""
    def check_time() -> None:
        if expired():
            raise PropagationTimeout

    check_time()
    if any(not values for values in domains.values()):
        return False
    tasks = []
    for constraint in problem.constraints:
        check_time()
        if isinstance(constraint, BinaryConstraint):
            tasks.extend(((constraint, constraint.x), (constraint, constraint.y)))
        else:
            tasks.append((constraint, None))
    affected = defaultdict(list)
    for index, (constraint, _) in enumerate(tasks):
        for var in constraint.scope:
            affected[var].append(index)
    queue = deque(range(len(tasks)))
    queued = set(queue)
    while queue:
        check_time()
        index = queue.popleft()
        queued.remove(index)
        constraint, revised = tasks[index]
        targets = (revised,) if revised is not None else constraint.scope
        if isinstance(constraint, SumEquals) and not targets and constraint.target != 0:
            return False
        for var in targets:
            kept = []
            others = [other for other in constraint.scope if other != var]
            if isinstance(constraint, AllDifferent):
                fixed = {domains[other][0] for other in others if len(domains[other]) == 1}
            elif isinstance(constraint, SumEquals):
                lower = sum(min(domains[other]) for other in others)
                upper = sum(max(domains[other]) for other in others)
            for value in domains[var]:
                check_time()
                if isinstance(constraint, BinaryConstraint):
                    other = others[0]
                    supported = False
                    for candidate in domains[other]:
                        supported = constraint.is_consistent({var: value, other: candidate})
                        check_time()
                        if supported:
                            break
                elif isinstance(constraint, AllDifferent):
                    supported = value not in fixed
                else:
                    supported = lower <= constraint.target - value <= upper
                if supported:
                    kept.append(value)
            updated = tuple(kept)
            if updated != domains[var]:
                domains[var] = updated
                if not updated:
                    return False
                for task in affected[var]:
                    if task not in queued:
                        queue.append(task)
                        queued.add(task)
    check_time()
    return True
