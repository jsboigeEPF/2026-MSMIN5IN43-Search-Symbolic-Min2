"""Argumentation de Dung (AF), implémentée indépendamment des ADF.

Sert de **baseline** et de **référence croisée** : pour un AF F, l'ADF
D_F = ADF.from_af(F) doit avoir les mêmes interprétations admissibles,
complètes, préférées et fondée que les labellings de F (Brewka et al. 2013,
théorème 2). Ici tout est calculé par ensembles d'arguments, sans formule
ni opérateur Γ.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Set, Tuple

from .adf import ADF, Interpretation

Extension = FrozenSet[str]


@dataclass
class AF:
    arguments: List[str]
    attacks: Set[Tuple[str, str]] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.attacks = set(self.attacks)
        self.attackers: Dict[str, Set[str]] = {a: set() for a in self.arguments}
        for b, a in self.attacks:
            self.attackers[a].add(b)

    # ---------------------------------------------------------- prédicats
    def conflict_free(self, s: Iterable[str]) -> bool:
        s = set(s)
        return not any((a, b) in self.attacks for a in s for b in s)

    def defends(self, s: Iterable[str], a: str) -> bool:
        s = set(s)
        return all(self.attackers[b] & s for b in self.attackers[a])

    def admissible(self, s: Iterable[str]) -> bool:
        s = set(s)
        return self.conflict_free(s) and all(self.defends(s, a) for a in s)

    def characteristic(self, s: Iterable[str]) -> Extension:
        return frozenset(a for a in self.arguments if self.defends(s, a))

    def complete(self, s: Iterable[str]) -> bool:
        s = frozenset(s)
        return self.admissible(s) and self.characteristic(s) == s

    # ----------------------------------------------------- énumérations
    def _subsets(self):
        for r in range(len(self.arguments) + 1):
            for c in itertools.combinations(self.arguments, r):
                yield frozenset(c)

    def admissible_sets(self) -> List[Extension]:
        return [s for s in self._subsets() if self.admissible(s)]

    def complete_extensions(self) -> List[Extension]:
        return [s for s in self._subsets() if self.complete(s)]

    def preferred_extensions(self) -> List[Extension]:
        adm = self.admissible_sets()
        return [s for s in adm if not any(s < t for t in adm)]

    def grounded_extension(self) -> Extension:
        s: Extension = frozenset()
        while True:
            nxt = self.characteristic(s)
            if nxt == s:
                return s
            s = nxt

    def stable_extensions(self) -> List[Extension]:
        out = []
        for s in self._subsets():
            if self.conflict_free(s) and all(self.attackers[a] & s for a in self.arguments if a not in s):
                out.append(s)
        return out

    # ------------------------------------------------------- traductions
    def to_adf(self) -> ADF:
        return ADF.from_af(self.arguments, self.attacks)

    def labelling(self, s: Iterable[str]) -> Interpretation:
        """Extension → interprétation : in = t, attaqué par s = f, sinon u."""
        s = set(s)
        out = {a for a in self.arguments if self.attackers[a] & s}
        return Interpretation(True if a in s else (False if a in out else None) for a in self.arguments)

    def admissible_labellings(self) -> List[Interpretation]:
        """Labellings admissibles au sens des ADF (v ≤_i Γ(v)).

        Pour l'ADF d'un AF : un argument à t exige que tous ses attaquants
        soient à f, et un argument à f exige un attaquant à t. Donc, pour un
        ensemble admissible S, l'ensemble « out » doit contenir tous les
        attaquants de S et être inclus dans les arguments attaqués par S.
        Plusieurs labellings correspondent ainsi au même ensemble S.
        """
        result = set()
        for s in self.admissible_sets():
            required = {b for a in s for b in self.attackers[a]}
            optional = [a for a in self.arguments if self.attackers[a] & s and a not in required]
            for r in range(len(optional) + 1):
                for extra in itertools.combinations(optional, r):
                    out = required | set(extra)
                    result.add(Interpretation(True if a in s else (False if a in out else None)
                                              for a in self.arguments))
        return sorted(result, key=lambda v: tuple({True: 0, False: 1, None: 2}[x] for x in v))
