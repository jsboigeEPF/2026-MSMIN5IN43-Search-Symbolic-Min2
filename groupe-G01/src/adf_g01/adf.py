"""Structure d'un Abstract Dialectical Framework et interprétations à trois valeurs.

Un ADF est un triplet D = (S, L, C) : S les arguments (« statements »),
L ⊆ S×S les liens (parent → enfant) et C = {φ_s} une condition d'acceptation
propositionnelle par argument, portant sur ses parents. Les liens sont déduits
des variables des conditions, comme dans Brewka et al. (2013).

Une interprétation à trois valeurs associe à chaque argument
``True`` (t, accepté), ``False`` (f, rejeté) ou ``None`` (u, indécis).
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .formula import Formula, Not, Var, conj

TruthValue = Optional[bool]


class Interpretation(Tuple[TruthValue, ...]):
    """Interprétation immuable : un tuple de valeurs aligné sur ``adf.arguments``.

    Immuable et hachable : on peut la mettre dans des ensembles pour comparer
    les résultats de plusieurs solveurs.
    """

    def __new__(cls, values: Iterable[TruthValue]):
        return super().__new__(cls, tuple(values))

    def is_two_valued(self) -> bool:
        return all(v is not None for v in self)

    def leq_info(self, other: "Interpretation") -> bool:
        """Ordre informationnel ≤_i : ``other`` complète ``self``."""
        return all(a is None or a == b for a, b in zip(self, other))

    def lt_info(self, other: "Interpretation") -> bool:
        return self != other and self.leq_info(other)


def value_char(v: TruthValue) -> str:
    return "u" if v is None else ("t" if v else "f")


class ADF:
    """Abstract Dialectical Framework."""

    def __init__(self, arguments: Sequence[str], conditions: Mapping[str, Formula]):
        self.arguments: List[str] = list(arguments)
        if len(set(self.arguments)) != len(self.arguments):
            raise ValueError("arguments dupliqués")
        self.index: Dict[str, int] = {a: i for i, a in enumerate(self.arguments)}
        self._conditions: Dict[str, Formula] = {a: conditions[a] for a in self.arguments}
        self.parents: Dict[str, Tuple[str, ...]] = {}
        for a in self.arguments:
            vars_ = self._conditions[a].variables()
            unknown = vars_ - set(self.arguments)
            if unknown:
                raise ValueError(f"ac({a}) utilise des arguments inconnus {sorted(unknown)}")
            self.parents[a] = tuple(sorted(vars_, key=self.index.__getitem__))
        self.children: Dict[str, List[str]] = {a: [] for a in self.arguments}
        for a in self.arguments:
            for p in self.parents[a]:
                self.children[p].append(a)

    # ------------------------------------------------------------------ accès
    def __len__(self) -> int:
        return len(self.arguments)

    def condition(self, a: str) -> Formula:
        return self._conditions[a]

    @property
    def links(self) -> List[Tuple[str, str]]:
        return [(p, a) for a in self.arguments for p in self.parents[a]]

    def interpretation(self, mapping: Mapping[str, TruthValue]) -> Interpretation:
        """Construit une interprétation depuis un dict (arguments absents = u)."""
        return Interpretation(mapping.get(a) for a in self.arguments)

    def as_dict(self, v: Interpretation) -> Dict[str, TruthValue]:
        return dict(zip(self.arguments, v))

    def format(self, v: Interpretation) -> str:
        """Écriture compacte, ex. ``{a:t, b:f, c:u}``."""
        return "{" + ", ".join(f"{a}:{value_char(x)}" for a, x in zip(self.arguments, v)) + "}"

    def all_undecided(self) -> Interpretation:
        return Interpretation([None] * len(self.arguments))

    # ---------------------------------------------------------- constructions
    @classmethod
    def from_af(cls, arguments: Sequence[str], attacks: Iterable[Tuple[str, str]]) -> "ADF":
        """Traduction standard AF de Dung → ADF : φ_s = ∧_{(b,s) ∈ R} ¬b."""
        attackers: Dict[str, List[str]] = {a: [] for a in arguments}
        for b, a in attacks:
            if b not in attackers or a not in attackers:
                raise ValueError(f"attaque ({b},{a}) sur un argument inconnu")
            if b not in attackers[a]:
                attackers[a].append(b)
        return cls(arguments, {a: conj(*(Not(Var(b)) for b in attackers[a])) for a in arguments})

    def __repr__(self) -> str:
        acs = "; ".join(f"φ_{a} = {self._conditions[a]}" for a in self.arguments)
        return f"ADF({acs})"


def link_type(adf: ADF, parent: str, child: str) -> str:
    """Nature d'un lien (Brewka et al. 2013) déterminée par énumération :

    * ``support``   : passer ``parent`` de f à t ne rend jamais φ_child fausse ;
    * ``attaque``   : passer ``parent`` de f à t ne rend jamais φ_child vraie ;
    * ``redondant`` : les deux (le parent n'a aucun effet) ;
    * ``dépendant`` : ni l'un ni l'autre (ex. ou exclusif) — inexprimable
      en AF de Dung comme en cadre bipolaire.
    """
    import itertools

    phi = adf.condition(child)
    others = [p for p in adf.parents[child] if p != parent]
    supporting = attacking = True
    for bits in itertools.product((False, True), repeat=len(others)):
        w = dict(zip(others, bits))
        low = phi.evaluate({**w, parent: False})
        high = phi.evaluate({**w, parent: True})
        if low and not high:
            supporting = False
        if high and not low:
            attacking = False
    if supporting and attacking:
        return "redondant"
    return "support" if supporting else ("attaque" if attacking else "dépendant")


def link_types(adf: ADF) -> Dict[Tuple[str, str], str]:
    return {(p, c): link_type(adf, p, c) for p, c in adf.links}
