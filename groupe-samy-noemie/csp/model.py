"""Immutable inputs shared by all search configurations."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from csp.constraints import AllDifferent, BinaryConstraint, Constraint, SumEquals


@dataclass(frozen=True, init=False)
class Problem:
    variables: tuple[str, ...]
    domains: Mapping[str, tuple[int, ...]]
    constraints: tuple[Constraint, ...]

    def __init__(
        self,
        variables: Sequence[str],
        domains: Mapping[str, Sequence[int]],
        constraints: Sequence[Constraint],
    ) -> None:
        if not isinstance(variables, Sequence) or isinstance(variables, str):
            raise ValueError("Variables must be an ordered sequence")
        ordered = tuple(variables)
        if any(not isinstance(var, str) for var in ordered):
            raise ValueError("Variable identifiers must be strings")
        declared = set(ordered)
        if len(declared) != len(ordered):
            raise ValueError("Variable identifiers must be unique")
        if not isinstance(domains, Mapping) or set(domains) != declared:
            raise ValueError("Each declared variable must have exactly one domain")

        copied_domains = {}
        for var in ordered:
            if not isinstance(domains[var], Sequence):
                raise ValueError(f"Domain for {var!r} must be an ordered sequence")
            values = tuple(domains[var])
            if isinstance(domains[var], (str, bytes, bytearray)) or any(
                not isinstance(value, int) or isinstance(value, bool) for value in values
            ):
                raise ValueError(f"Domain for {var!r} must contain integers")
            if len(set(values)) != len(values):
                raise ValueError(f"Domain for {var!r} contains duplicates")
            copied_domains[var] = values

        if not isinstance(constraints, Sequence) or isinstance(constraints, (str, bytes)):
            raise ValueError("Constraints must be an ordered sequence")
        copied_constraints = tuple(constraints)
        for constraint in copied_constraints:
            if not isinstance(constraint, (BinaryConstraint, AllDifferent, SumEquals)):
                raise ValueError("Unsupported constraint")
            if any(var not in declared for var in constraint.scope):
                raise ValueError("Constraint refers to an undeclared variable")

        object.__setattr__(self, "variables", ordered)
        object.__setattr__(self, "domains", MappingProxyType(copied_domains))
        object.__setattr__(self, "constraints", copied_constraints)
