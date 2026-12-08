"""Bounded memory of combinations already proved inconsistent."""

from collections.abc import Callable, Mapping

Nogood = frozenset[tuple[str, int]]


class NogoodMemory:
    def __init__(self, capacity: int) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 0:
            raise ValueError("Nogood capacity must be a nonnegative integer")
        self.capacity = capacity
        self._entries: dict[Nogood, None] = {}
        self.additions = 0
        self.hits = 0

    def add(self, conflict: Mapping[str, int]) -> None:
        """Store a proven conflict supplied by the solver, using FIFO eviction."""
        nogood = frozenset(conflict.items())
        if self.capacity == 0 or nogood in self._entries:
            return
        if len(self._entries) == self.capacity:
            del self._entries[next(iter(self._entries))]
        self._entries[nogood] = None
        self.additions += 1

    def matches(
        self, assignment: Mapping[str, int], expired: Callable[[], bool]
    ) -> bool | None:
        """Return a full match, or None if the deadline interrupts lookup."""
        for nogood in self._entries:
            if expired():
                return None
            matched = True
            for var, value in nogood:
                if expired():
                    return None
                if var not in assignment or assignment[var] != value:
                    matched = False
                    break
            if matched:
                if expired():
                    return None
                self.hits += 1
                return True
        return False
