"""Sémantiques des ADF par l'opérateur caractéristique à trois valeurs Γ_D.

Rappels (Brewka et al., IJCAI 2013) — pour une interprétation v :

* [v]_2 est l'ensemble des complétions à deux valeurs de v ;
* Γ_D(v)(s) = t si toute complétion w ∈ [v]_2 satisfait φ_s,
              f si aucune ne la satisfait, u sinon ;
* v est **admissible** si v ≤_i Γ_D(v), **complète** si v = Γ_D(v),
  **préférée** si elle est ≤_i-maximale parmi les admissibles,
  **fondée** (grounded) si c'est le plus petit point fixe de Γ_D,
  **modèle** (deux valeurs) si v est totale et v(s) = v(φ_s).

Γ_D est ≤_i-monotone : c'est ce qui permet l'itération du point fixe fondé
et l'élagage de la recherche arborescente (voir :func:`search`).
"""
from __future__ import annotations

import itertools
from typing import Callable, Dict, Iterator, List, Optional, Sequence

from . import sat as satmod
from .adf import ADF, Interpretation, TruthValue
from .formula import Const, Formula, Not, simplify

SEMANTICS = ("grounded", "admissible", "complete", "preferred", "model")
METHODS = ("naive", "backtracking", "sat")

#: au-delà de ce nombre de parents indécis, Γ passe par deux appels SAT
ENUM_LIMIT = 10


class Stats:
    """Compteurs pour les mesures (nœuds explorés, évaluations de Γ, appels SAT)."""

    def __init__(self) -> None:
        self.nodes = 0
        self.gamma_evals = 0
        self.sat_calls = 0

    def as_dict(self) -> Dict[str, int]:
        return {"nodes": self.nodes, "gamma_evals": self.gamma_evals, "sat_calls": self.sat_calls}


# --------------------------------------------------------------------- Γ_D
def decide(ac: Formula, partial: Dict[str, TruthValue], enum_limit: int = ENUM_LIMIT,
           stats: Optional[Stats] = None) -> TruthValue:
    """Valeur de Γ pour une condition : t (valide), f (insatisfiable) ou u.

    On simplifie d'abord la condition avec les valeurs connues ; s'il reste
    k variables, on énumère les 2^k complétions (k ≤ ``enum_limit``) ou on
    pose deux questions SAT : φ satisfiable ? ¬φ satisfiable ?
    """
    s = simplify(ac, partial)
    if isinstance(s, Const):
        return s.value
    names = sorted(s.variables())
    if len(names) <= enum_limit:
        seen_true = seen_false = False
        for bits in itertools.product((False, True), repeat=len(names)):
            if s.evaluate(dict(zip(names, bits))):
                seen_true = True
            else:
                seen_false = True
            if seen_true and seen_false:
                return None
        return True if seen_true else False
    if stats is not None:
        stats.sat_calls += 2
    can_be_true = satmod.satisfiable(s)
    if not can_be_true:
        return False
    can_be_false = satmod.satisfiable(Not(s))
    return None if can_be_false else True


def gamma(adf: ADF, v: Interpretation, enum_limit: int = ENUM_LIMIT,
          stats: Optional[Stats] = None) -> Interpretation:
    """Opérateur caractéristique Γ_D appliqué à ``v``."""
    if stats is not None:
        stats.gamma_evals += 1
    d = adf.as_dict(v)
    return Interpretation(
        decide(adf.condition(a), {p: d[p] for p in adf.parents[a]}, enum_limit, stats)
        for a in adf.arguments
    )


def is_admissible(adf: ADF, v: Interpretation, **kw) -> bool:
    return v.leq_info(gamma(adf, v, **kw))


def is_complete(adf: ADF, v: Interpretation, **kw) -> bool:
    return gamma(adf, v, **kw) == v


def is_model(adf: ADF, v: Interpretation) -> bool:
    if not v.is_two_valued():
        return False
    d = adf.as_dict(v)
    return all(adf.condition(a).evaluate(d) == d[a] for a in adf.arguments)


def grounded(adf: ADF, stats: Optional[Stats] = None, enum_limit: int = ENUM_LIMIT,
             trace: Optional[List[Interpretation]] = None) -> Interpretation:
    """Plus petit point fixe de Γ_D, obtenu en itérant depuis « tout indécis »."""
    v = adf.all_undecided()
    if trace is not None:
        trace.append(v)
    while True:
        nxt = gamma(adf, v, enum_limit, stats)
        if nxt == v:
            return v
        v = nxt
        if trace is not None:
            trace.append(v)


def maximal(interps: Sequence[Interpretation]) -> List[Interpretation]:
    """Éléments ≤_i-maximaux d'une collection."""
    return [v for v in interps if not any(v.lt_info(w) for w in interps)]


# ------------------------------------------------------ énumération naïve
def naive(adf: ADF, kind: str, stats: Optional[Stats] = None,
          enum_limit: int = ENUM_LIMIT) -> List[Interpretation]:
    """Baseline : on teste les 3^n interprétations (ou 2^n pour « model »)."""
    if kind == "grounded":
        return [grounded(adf, stats, enum_limit)]
    domain = (True, False) if kind == "model" else (True, False, None)
    found = []
    for values in itertools.product(domain, repeat=len(adf)):
        v = Interpretation(values)
        if stats is not None:
            stats.nodes += 1
        if kind == "model":
            ok = is_model(adf, v)
        elif kind == "admissible":
            ok = is_admissible(adf, v, enum_limit=enum_limit, stats=stats)
        else:  # complete / preferred
            ok = is_complete(adf, v, enum_limit=enum_limit, stats=stats)
        if ok:
            found.append(v)
    return maximal(found) if kind == "preferred" else found


# ------------------------------------------- recherche avec élagage par Γ
def search(adf: ADF, kind: str, stats: Optional[Stats] = None,
           enum_limit: int = ENUM_LIMIT) -> Iterator[Interpretation]:
    """Énumère les interprétations admissibles (``kind='admissible'``) ou
    complètes (``kind='complete'``) par retour arrière.

    Invariant : un nœud est une interprétation partielle v_p où les arguments
    non encore choisis valent u. Toute feuille v sous ce nœud vérifie
    v_p ≤_i v, donc Γ(v_p) ≤_i Γ(v) (monotonie). D'où :

    * si s est choisi à t (resp. f) et Γ(v_p)(s) = f (resp. t) → coupure ;
    * (complète) si s est choisi à u et Γ(v_p)(s) ≠ u → coupure ;
    * (complète) si s n'est pas choisi et Γ(v_p)(s) = x ≠ u → s est forcé à x ;
    * (admissible) même cas → la valeur ¬x est exclue pour s.
    """
    n = len(adf)
    parents_idx = [[adf.index[p] for p in adf.parents[a]] for a in adf.arguments]
    n_children = [len(adf.children[a]) for a in adf.arguments]

    def choose(assigned: List[bool]) -> int:
        """Heuristique « échec d'abord » : on vise l'argument non choisi dont il
        reste le moins de parents libres, et on branche sur l'un de ces parents
        (dès qu'ils sont tous fixés, Γ fixe la valeur de l'argument)."""
        best, best_key = -1, None
        for i in range(n):
            if assigned[i]:
                continue
            free_parents = [p for p in parents_idx[i] if not assigned[p]]
            key = (len(free_parents) if free_parents else n + 1, -n_children[i])
            if best_key is None or key < best_key:
                best_key = key
                best = max(free_parents, key=lambda p: n_children[p]) if free_parents else i
        return best

    children_idx = [[adf.index[c] for c in adf.children[a]] for a in adf.arguments]

    def gamma_at(values: List[TruthValue], i: int) -> TruthValue:
        a = adf.arguments[i]
        return decide(adf.condition(a), {adf.arguments[p]: values[p] for p in parents_idx[i]},
                      enum_limit, stats)

    def rec(values: List[TruthValue], assigned: List[bool], g: List[TruthValue],
            dirty: set) -> Iterator[Interpretation]:
        """Γ est maintenu incrémentalement : seuls les enfants des arguments
        nouvellement fixés (``dirty``) sont réévalués."""
        if stats is not None:
            stats.nodes += 1
            stats.gamma_evals += 1
        values, assigned, g = values[:], assigned[:], g[:]
        while dirty:  # propagation jusqu'à stabilité
            for i in dirty:
                g[i] = gamma_at(values, i)
            check, dirty = dirty, set()
            for i in check:
                if assigned[i]:
                    if values[i] is not None and g[i] is not None and g[i] != values[i]:
                        return
                    if kind == "complete" and values[i] is None and g[i] is not None:
                        return
                elif kind == "complete" and g[i] is not None:
                    values[i], assigned[i] = g[i], True
                    dirty.add(i)  # se revérifier soi-même (auto-dépendance)
                    dirty.update(children_idx[i])
        if all(assigned):
            v = Interpretation(values)
            if (kind == "complete" and Interpretation(g) == v) or \
                    (kind == "admissible" and v.leq_info(Interpretation(g))):
                yield v
            return
        i = choose(assigned)
        options: Sequence[TruthValue] = (True, False, None)
        if kind == "admissible" and g[i] is not None:
            options = (g[i], None)
        for x in options:
            values[i], assigned[i] = x, True
            yield from rec(values, assigned, g, {i, *children_idx[i]})
        values[i], assigned[i] = None, False

    yield from rec([None] * n, [False] * n, [None] * n, set(range(n)))


def backtracking(adf: ADF, kind: str, stats: Optional[Stats] = None,
                 enum_limit: int = ENUM_LIMIT) -> List[Interpretation]:
    if kind == "grounded":
        return [grounded(adf, stats, enum_limit)]
    if kind == "model":
        # un modèle à deux valeurs est exactement une interprétation complète totale
        return [v for v in search(adf, "complete", stats, enum_limit) if v.is_two_valued()]
    if kind == "preferred":
        # les préférées sont les complètes ≤_i-maximales (cf. README)
        return maximal(list(search(adf, "complete", stats, enum_limit)))
    return list(search(adf, kind, stats, enum_limit))


def sat_method(adf: ADF, kind: str, stats: Optional[Stats] = None,
               enum_limit: int = ENUM_LIMIT) -> List[Interpretation]:
    """Variante orientée passage à l'échelle.

    * modèles : encodage SAT direct (x_s ↔ φ_s) et clauses de blocage ;
    * autres sémantiques : recherche arborescente où Γ est *toujours*
      décidé par SAT (``enum_limit = 0``), utile quand les conditions ont
      beaucoup de parents.
    """
    if kind == "model":
        return [Interpretation(m) for m in satmod.two_valued_models_sat(adf)]
    return backtracking(adf, kind, stats, enum_limit=0)


_METHODS: Dict[str, Callable[..., List[Interpretation]]] = {
    "naive": naive, "backtracking": backtracking, "sat": sat_method,
}


def compute(adf: ADF, kind: str, method: str = "backtracking",
            stats: Optional[Stats] = None, enum_limit: int = ENUM_LIMIT) -> List[Interpretation]:
    """Point d'entrée : toutes les interprétations de la sémantique ``kind``.

    Le résultat est trié (ordre déterministe) pour faciliter les comparaisons.
    """
    if kind not in SEMANTICS:
        raise ValueError(f"sémantique inconnue {kind!r} ; choix : {SEMANTICS}")
    if method not in _METHODS:
        raise ValueError(f"méthode inconnue {method!r} ; choix : {METHODS}")
    result = _METHODS[method](adf, kind, stats, enum_limit)
    return sorted(set(result), key=_sort_key)


def _sort_key(v: Interpretation):
    return tuple({True: 0, False: 1, None: 2}[x] for x in v)


def credulously_accepted(adf: ADF, kind: str, **kw) -> List[str]:
    """Arguments acceptés (t) dans au moins une interprétation."""
    models = compute(adf, kind, **kw)
    return [a for i, a in enumerate(adf.arguments) if any(v[i] is True for v in models)]


def skeptically_accepted(adf: ADF, kind: str, **kw) -> List[str]:
    """Arguments acceptés (t) dans toutes les interprétations."""
    models = compute(adf, kind, **kw)
    if not models:
        return []
    return [a for i, a in enumerate(adf.arguments) if all(v[i] is True for v in models)]
