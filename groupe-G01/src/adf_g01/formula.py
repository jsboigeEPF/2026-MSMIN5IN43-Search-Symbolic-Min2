"""Formules propositionnelles utilisées comme conditions d'acceptation.

Une condition d'acceptation est un arbre immuable (dataclasses gelées) :
constantes, variables (= noms d'arguments parents), négation, conjonction,
disjonction, implication, équivalence et ou exclusif — exactement les
connecteurs du format k++ADF / DIAMOND (``c(v)``, ``c(f)``, ``neg``, ``and``,
``or``, ``imp``, ``iff``, ``xor``).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, FrozenSet, Mapping, Optional, Tuple, Union


class Formula(ABC):
    """Classe de base (abstraite) des formules."""

    @abstractmethod
    def variables(self) -> FrozenSet[str]:
        """Ensemble des noms de variables apparaissant dans la formule."""

    @abstractmethod
    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        """Valeur de vérité sous une affectation totale des variables."""

    @abstractmethod
    def to_kpp(self) -> str:
        """Écriture au format k++ADF."""

    # Sucre syntaxique pour écrire des formules dans les tests et le notebook.
    def __and__(self, other: "Formula") -> "Formula":
        return And((self, other))

    def __or__(self, other: "Formula") -> "Formula":
        return Or((self, other))

    def __invert__(self) -> "Formula":
        return Not(self)


@dataclass(frozen=True)
class Const(Formula):
    value: bool

    def variables(self) -> FrozenSet[str]:
        return frozenset()

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return self.value

    def to_kpp(self) -> str:
        return "c(v)" if self.value else "c(f)"

    def __str__(self) -> str:
        return "⊤" if self.value else "⊥"


TOP = Const(True)
BOTTOM = Const(False)


@dataclass(frozen=True)
class Var(Formula):
    name: str

    def variables(self) -> FrozenSet[str]:
        return frozenset((self.name,))

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return assignment[self.name]

    def to_kpp(self) -> str:
        return self.name

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Not(Formula):
    operand: Formula

    def variables(self) -> FrozenSet[str]:
        return self.operand.variables()

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return not self.operand.evaluate(assignment)

    def to_kpp(self) -> str:
        return f"neg({self.operand.to_kpp()})"

    def __str__(self) -> str:
        return f"¬{_paren(self.operand)}"


@dataclass(frozen=True)
class And(Formula):
    operands: Tuple[Formula, ...]

    def variables(self) -> FrozenSet[str]:
        return frozenset().union(*(o.variables() for o in self.operands))

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return all(o.evaluate(assignment) for o in self.operands)

    def to_kpp(self) -> str:
        return _nary_kpp("and", self.operands)

    def __str__(self) -> str:
        return " ∧ ".join(_paren(o) for o in self.operands)


@dataclass(frozen=True)
class Or(Formula):
    operands: Tuple[Formula, ...]

    def variables(self) -> FrozenSet[str]:
        return frozenset().union(*(o.variables() for o in self.operands))

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return any(o.evaluate(assignment) for o in self.operands)

    def to_kpp(self) -> str:
        return _nary_kpp("or", self.operands)

    def __str__(self) -> str:
        return " ∨ ".join(_paren(o) for o in self.operands)


@dataclass(frozen=True)
class Imp(Formula):
    left: Formula
    right: Formula

    def variables(self) -> FrozenSet[str]:
        return self.left.variables() | self.right.variables()

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return (not self.left.evaluate(assignment)) or self.right.evaluate(assignment)

    def to_kpp(self) -> str:
        return f"imp({self.left.to_kpp()},{self.right.to_kpp()})"

    def __str__(self) -> str:
        return f"{_paren(self.left)} → {_paren(self.right)}"


@dataclass(frozen=True)
class Iff(Formula):
    left: Formula
    right: Formula

    def variables(self) -> FrozenSet[str]:
        return self.left.variables() | self.right.variables()

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return self.left.evaluate(assignment) == self.right.evaluate(assignment)

    def to_kpp(self) -> str:
        return f"iff({self.left.to_kpp()},{self.right.to_kpp()})"

    def __str__(self) -> str:
        return f"{_paren(self.left)} ↔ {_paren(self.right)}"


@dataclass(frozen=True)
class Xor(Formula):
    left: Formula
    right: Formula

    def variables(self) -> FrozenSet[str]:
        return self.left.variables() | self.right.variables()

    def evaluate(self, assignment: Mapping[str, bool]) -> bool:
        return self.left.evaluate(assignment) != self.right.evaluate(assignment)

    def to_kpp(self) -> str:
        return f"xor({self.left.to_kpp()},{self.right.to_kpp()})"

    def __str__(self) -> str:
        return f"{_paren(self.left)} ⊕ {_paren(self.right)}"


def _paren(f: Formula) -> str:
    if isinstance(f, (Const, Var, Not)):
        return str(f)
    return f"({f})"


def _nary_kpp(op: str, operands: Tuple[Formula, ...]) -> str:
    """Le format k++ADF n'accepte que des connecteurs binaires : on imbrique."""
    if len(operands) == 1:
        return operands[0].to_kpp()
    head, *tail = operands
    if len(tail) == 1:
        return f"{op}({head.to_kpp()},{tail[0].to_kpp()})"
    return f"{op}({head.to_kpp()},{_nary_kpp(op, tuple(tail))})"


def conj(*fs: Formula) -> Formula:
    """Conjonction n-aire ; ``conj()`` vaut ⊤."""
    if not fs:
        return TOP
    if len(fs) == 1:
        return fs[0]
    return And(tuple(fs))


def disj(*fs: Formula) -> Formula:
    """Disjonction n-aire ; ``disj()`` vaut ⊥."""
    if not fs:
        return BOTTOM
    if len(fs) == 1:
        return fs[0]
    return Or(tuple(fs))


TruthValue = Optional[bool]  # True = t, False = f, None = u


def simplify(f: Formula, partial: Mapping[str, TruthValue]) -> Formula:
    """Remplace les variables décidées par leur valeur et propage les constantes.

    Le résultat est équivalent à ``f`` sur toute complétion de ``partial`` ;
    il ne contient plus que des variables non décidées (ou est une constante).
    Attention : une formule non constante peut encore être une tautologie
    (``a ∨ ¬a``) — la décision finale se fait par énumération ou SAT.
    """
    if isinstance(f, Const):
        return f
    if isinstance(f, Var):
        val = partial.get(f.name)
        return f if val is None else Const(val)
    if isinstance(f, Not):
        s = simplify(f.operand, partial)
        if isinstance(s, Const):
            return Const(not s.value)
        if isinstance(s, Not):
            return s.operand
        return Not(s)
    if isinstance(f, (And, Or)):
        absorbing = isinstance(f, Or)  # ⊤ absorbe Or, ⊥ absorbe And
        kept = []
        for o in f.operands:
            s = simplify(o, partial)
            if isinstance(s, Const):
                if s.value == absorbing:
                    return Const(absorbing)
                continue  # élément neutre
            kept.append(s)
        if not kept:
            return Const(not absorbing)
        if len(kept) == 1:
            return kept[0]
        return (Or if absorbing else And)(tuple(kept))
    if isinstance(f, Imp):
        return simplify(Or((Not(f.left), f.right)), partial)
    if isinstance(f, (Iff, Xor)):
        left, right = simplify(f.left, partial), simplify(f.right, partial)
        neg = isinstance(f, Xor)
        if isinstance(left, Const) and isinstance(right, Const):
            return Const((left.value == right.value) != neg)
        if isinstance(left, Const) or isinstance(right, Const):
            c, other = (left, right) if isinstance(left, Const) else (right, left)
            positive = c.value != neg
            return other if positive else simplify(Not(other), {})
        return (Xor if neg else Iff)(left, right)
    raise TypeError(f"Formule inconnue : {f!r}")  # pragma: no cover


Assignment = Dict[str, bool]
FormulaLike = Union[Formula, str]
