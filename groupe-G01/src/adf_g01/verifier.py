"""Vérificateur indépendant des interprétations produites par les solveurs.

Ce module ne réutilise **ni** ``semantics.gamma`` **ni** ``formula.simplify``,
**ni** l'encodage SAT : il réévalue les définitions mathématiques au plus près
du texte de Brewka et al. (2013), par énumération brute de [v]_2 (toutes les
complétions à deux valeurs de v, sur *tous* les arguments indécis et pas
seulement les parents). Son évaluateur de formules est lui aussi réécrit.
Il est volontairement lent : il sert de juge, pas de solveur.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence

from . import formula as F
from .adf import ADF, Interpretation

MAX_UNDECIDED = 16  # 2^16 complétions : limite de sécurité


def _eval(f: F.Formula, w: Dict[str, bool]) -> bool:
    """Évaluateur récursif écrit indépendamment de ``Formula.evaluate``."""
    if isinstance(f, F.Const):
        return f.value
    if isinstance(f, F.Var):
        return w[f.name]
    if isinstance(f, F.Not):
        return not _eval(f.operand, w)
    if isinstance(f, F.And):
        return all(_eval(o, w) for o in f.operands)
    if isinstance(f, F.Or):
        return any(_eval(o, w) for o in f.operands)
    if isinstance(f, F.Imp):
        return (not _eval(f.left, w)) or _eval(f.right, w)
    if isinstance(f, F.Iff):
        return _eval(f.left, w) == _eval(f.right, w)
    if isinstance(f, F.Xor):
        return _eval(f.left, w) != _eval(f.right, w)
    raise TypeError(f"formule inconnue {f!r}")


def completions(adf: ADF, v: Interpretation) -> List[Dict[str, bool]]:
    """[v]_2 : toutes les interprétations à deux valeurs qui étendent v."""
    undecided = [a for a, x in zip(adf.arguments, v) if x is None]
    if len(undecided) > MAX_UNDECIDED:
        raise ValueError(f"trop d'arguments indécis pour le vérificateur ({len(undecided)})")
    fixed = {a: x for a, x in zip(adf.arguments, v) if x is not None}
    out = []
    for bits in itertools.product((True, False), repeat=len(undecided)):
        w = dict(fixed)
        w.update(zip(undecided, bits))
        out.append(w)
    return out


def gamma_reference(adf: ADF, v: Interpretation) -> Interpretation:
    """Γ_D(v) calculé à la lettre de la définition."""
    ws = completions(adf, v)
    res = []
    for a in adf.arguments:
        vals = {_eval(adf.condition(a), w) for w in ws}
        res.append(True if vals == {True} else (False if vals == {False} else None))
    return Interpretation(res)


def _leq(v: Sequence, w: Sequence) -> bool:
    return all(x is None or x == y for x, y in zip(v, w))


@dataclass
class Report:
    """Résultat d'une vérification : ``ok`` et la liste des violations."""

    ok: bool
    violations: List[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.ok


def check(adf: ADF, v: Interpretation, kind: str) -> Report:
    """Vérifie que ``v`` appartient à la sémantique ``kind``."""
    if len(v) != len(adf):
        return Report(False, [f"taille {len(v)} ≠ {len(adf)} arguments"])
    viol: List[str] = []
    if kind == "model":
        if any(x is None for x in v):
            return Report(False, ["un modèle doit être à deux valeurs"])
        w = dict(zip(adf.arguments, v))
        for a in adf.arguments:
            if _eval(adf.condition(a), w) != w[a]:
                viol.append(f"{a} vaut {w[a]} mais φ_{a} vaut {not w[a]}")
        return Report(not viol, viol)
    g = gamma_reference(adf, v)
    for a, x, y in zip(adf.arguments, v, g):
        if kind == "admissible" and x is not None and x != y:
            viol.append(f"{a} : v={_c(x)} mais Γ(v)={_c(y)} (pas v ≤_i Γ(v))")
        if kind in ("complete", "grounded", "preferred") and x != y:
            viol.append(f"{a} : v={_c(x)} mais Γ(v)={_c(y)} (pas un point fixe)")
    if viol:
        return Report(False, viol)
    if kind == "grounded":
        # minimalité : aucun point fixe strictement plus petit en information
        for smaller in _below(v):
            if gamma_reference(adf, smaller) == smaller:
                return Report(False, [f"point fixe plus petit : {adf.format(smaller)}"])
    if kind == "preferred":
        for bigger in _above(v):
            if _leq(bigger, gamma_reference(adf, bigger)):
                return Report(False, [f"interprétation admissible plus grande : {adf.format(bigger)}"])
    return Report(True)


def _below(v: Interpretation):
    decided = [i for i, x in enumerate(v) if x is not None]
    for r in range(len(decided)):
        for drop in itertools.combinations(decided, r + 1):
            yield Interpretation(None if i in drop else x for i, x in enumerate(v))


def _above(v: Interpretation):
    undecided = [i for i, x in enumerate(v) if x is None]
    for vals in itertools.product((True, False, None), repeat=len(undecided)):
        if all(x is None for x in vals):
            continue
        w = list(v)
        for i, x in zip(undecided, vals):
            w[i] = x
        yield Interpretation(w)


def _c(x) -> str:
    return "u" if x is None else ("t" if x else "f")


def check_all(adf: ADF, interps: Iterable[Interpretation], kind: str) -> Report:
    """Vérifie chaque interprétation d'une liste ; agrège les violations."""
    viol = []
    for v in interps:
        r = check(adf, v, kind)
        viol += [f"{adf.format(v)} : {m}" for m in r.violations]
    return Report(not viol, viol)


def check_exhaustive(adf: ADF, interps: Iterable[Interpretation], kind: str) -> Report:
    """Vérifie la **complétude** de la liste : aucune solution manquante.

    Énumère les 3^n interprétations avec le juge ; réservé aux petits ADF.
    """
    if len(adf) > 10:
        raise ValueError("vérification exhaustive limitée à 10 arguments")
    claimed = set(interps)
    domain = (True, False) if kind == "model" else (True, False, None)
    expected = {Interpretation(t) for t in itertools.product(domain, repeat=len(adf))
                if check(adf, Interpretation(t), kind)}
    viol = [f"manquante : {adf.format(v)}" for v in expected - claimed]
    viol += [f"en trop : {adf.format(v)}" for v in claimed - expected]
    return Report(not viol, viol)


def check_or_raise(adf: ADF, interps: Iterable[Interpretation], kind: str,
                   exhaustive: Optional[bool] = None) -> None:
    interps = list(interps)
    rep = check_all(adf, interps, kind)
    if rep and (exhaustive or (exhaustive is None and len(adf) <= 8)):
        rep = check_exhaustive(adf, interps, kind)
    if not rep:
        raise AssertionError("; ".join(rep.violations[:5]))
