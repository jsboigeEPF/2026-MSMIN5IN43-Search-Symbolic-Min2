"""Deterministic backtracking with a cooperative time limit."""

from collections.abc import Iterator
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from time import monotonic

from csp.constraints import Constraint
from csp.heuristics import order_values, select_variable
from csp.learning import NogoodMemory
from csp.model import Problem
from csp.propagation import PropagationTimeout, propagate


class Status(StrEnum):
    SAT = "SAT"
    UNSAT = "UNSAT"
    TIMEOUT = "TIMEOUT"


@dataclass(frozen=True)
class SolverOptions:
    time_limit_s: float | None = None
    propagation: bool = False
    heuristics: bool = False
    learning: bool = False
    nogood_limit: int = 1024


@dataclass(frozen=True)
class SearchStats:
    nodes: int
    backtracks: int
    elapsed_s: float
    nogoods_added: int = 0
    nogood_hits: int = 0


@dataclass(frozen=True)
class SolveResult:
    status: Status
    assignment: dict[str, int] | None
    stats: SearchStats


@dataclass
class _Frame:
    variable: str
    candidates: Iterator[int]
    domains: dict[str, tuple[int, ...]]


def solve(problem: Problem, options: SolverOptions = SolverOptions()) -> SolveResult:
    started = monotonic()
    if not isinstance(options.propagation, bool):
        raise ValueError("Propagation must be a boolean")
    if not isinstance(options.heuristics, bool):
        raise ValueError("Heuristics must be a boolean")
    if not isinstance(options.learning, bool):
        raise ValueError("Learning must be a boolean")
    memory = NogoodMemory(options.nogood_limit)
    limit = options.time_limit_s
    if limit is not None and (
        isinstance(limit, bool)
        or not isinstance(limit, (int, float))
        or limit < 0
        or (isinstance(limit, float) and not isfinite(limit))
    ):
        raise ValueError("Time limit must be finite and nonnegative")

    nodes = backtracks = 0

    def expired() -> bool:
        return limit is not None and monotonic() - started >= limit

    def result(status: Status, solution: dict[str, int] | None = None) -> SolveResult:
        return SolveResult(status, solution, SearchStats(
            nodes, backtracks, monotonic() - started, memory.additions, memory.hits,
        ))

    if expired():
        return result(Status.TIMEOUT)
    domains = dict(problem.domains)
    has_empty_domain = any(not domain for domain in domains.values())
    if expired():
        return result(Status.TIMEOUT)
    if has_empty_domain:
        if options.learning:
            memory.add({})
        backtracks = 1
        return result(Status.UNSAT)

    checks: dict[str, list[Constraint]] = {var: [] for var in problem.variables}
    neighbors: dict[str, dict[str, list[Constraint]]] = {var: {} for var in problem.variables}
    for constraint in problem.constraints:
        consistent = constraint.is_consistent({})
        if expired():
            return result(Status.TIMEOUT)
        if not consistent:
            if options.learning:
                memory.add({})
            backtracks = 1
            return result(Status.UNSAT)
        for var in constraint.scope:
            checks[var].append(constraint)
            if options.heuristics:
                for other in constraint.scope:
                    if other != var:
                        neighbors[var].setdefault(other, []).append(constraint)
                if expired():
                    return result(Status.TIMEOUT)

    if options.propagation:
        try:
            consistent = propagate(problem, domains, expired)
        except PropagationTimeout:
            return result(Status.TIMEOUT)
        if expired():
            return result(Status.TIMEOUT)
        if not consistent:
            if options.learning:
                memory.add({})
            backtracks = 1
            return result(Status.UNSAT)
    if not problem.variables:
        return result(Status.SAT, {})

    assignment: dict[str, int] = {}

    def make_frame(branch_domains: dict[str, tuple[int, ...]]) -> _Frame | None:
        if options.heuristics:
            var = select_variable(branch_domains, assignment, neighbors)
            values = order_values(var, branch_domains, assignment, neighbors[var], expired)
            if values is None:
                return None
        else:
            var = problem.variables[len(assignment)]
            values = branch_domains[var]
        return _Frame(var, iter(values), branch_domains)

    # The assignment holds decisions from the frames preceding the active one.
    root = make_frame(domains)
    if root is None:
        return result(Status.TIMEOUT)
    frames = [root]
    while frames:
        if expired():
            return result(Status.TIMEOUT)
        frame = frames[-1]
        value = next(frame.candidates, None)
        if value is None:
            backtracks += 1
            frames.pop()
            if frames:
                del assignment[frames[-1].variable]
            continue

        var = frame.variable
        nodes += 1
        assignment[var] = value
        if options.learning:
            matched = memory.matches(assignment, expired)
            if matched is None:
                return result(Status.TIMEOUT)
            if matched:
                del assignment[var]
                continue
        for constraint in checks[var]:
            consistent = constraint.is_consistent(assignment)
            if expired():
                return result(Status.TIMEOUT)
            if not consistent:
                if options.learning:
                    # Restriction to this scope suffices for the observed violation.
                    memory.add({key: assignment[key] for key in constraint.scope if key in assignment})
                del assignment[var]
                break
        else:
            branch_domains = frame.domains
            if options.propagation:
                branch_domains = frame.domains.copy()
                branch_domains[var] = (value,)
                try:
                    consistent = propagate(problem, branch_domains, expired)
                except PropagationTimeout:
                    return result(Status.TIMEOUT)
                if expired():
                    return result(Status.TIMEOUT)
                if not consistent:
                    if options.learning:
                        # Domains follow only from the model and these active decisions.
                        memory.add(assignment)
                    del assignment[var]
                    continue
            if expired():
                return result(Status.TIMEOUT)
            if len(assignment) == len(problem.variables):
                return result(Status.SAT, assignment)
            child = make_frame(branch_domains)
            if child is None:
                return result(Status.TIMEOUT)
            frames.append(child)

    return result(Status.UNSAT)
