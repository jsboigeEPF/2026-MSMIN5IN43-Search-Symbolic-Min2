"""Binary constraints evaluated in the declared argument order."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class BinaryConstraint:
    x: str
    y: str
    predicate: Callable[[int, int], bool]

    @property
    def scope(self) -> tuple[str, str]:
        return (self.x, self.y)

    def __post_init__(self) -> None:
        if not isinstance(self.x, str) or not isinstance(self.y, str) or self.x == self.y:
            raise ValueError("A binary constraint needs two distinct variable identifiers")
        if not callable(self.predicate):
            raise ValueError("A binary constraint needs a callable predicate")

    def is_consistent(self, assignment: Mapping[str, int]) -> bool:
        if self.x not in assignment or self.y not in assignment:
            return True
        return self.predicate(assignment[self.x], assignment[self.y])


def _validated_scope(scope: Sequence[str]) -> tuple[str, ...]:
    if not isinstance(scope, Sequence) or isinstance(scope, (str, bytes)):
        raise ValueError("Scope must be an ordered sequence")
    copied = tuple(scope)
    if any(not isinstance(var, str) for var in copied) or len(set(copied)) != len(copied):
        raise ValueError("Scope must contain distinct variable identifiers")
    return copied


@dataclass(frozen=True)
class AllDifferent:
    scope: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "scope", _validated_scope(self.scope))

    def is_consistent(self, assignment: Mapping[str, int]) -> bool:
        values = [assignment[var] for var in self.scope if var in assignment]
        return len(values) == len(set(values))


@dataclass(frozen=True)
class SumEquals:
    scope: tuple[str, ...]
    target: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "scope", _validated_scope(self.scope))
        if not isinstance(self.target, int) or isinstance(self.target, bool):
            raise ValueError("Sum target must be an integer")

    def is_consistent(self, assignment: Mapping[str, int]) -> bool:
        return any(var not in assignment for var in self.scope) or (
            sum(assignment[var] for var in self.scope) == self.target
        )


Constraint = BinaryConstraint | AllDifferent | SumEquals
