"""Protocoles de mesure utilisés par le notebook et ``scripts/run_benchmarks.py``.

Chaque fonction renvoie un ``pandas.DataFrame`` (une ligne par exécution)
et vérifie au passage que toutes les méthodes renvoient le même résultat :
une mesure de temps sur une réponse fausse n'aurait aucune valeur.
"""
from __future__ import annotations

import random
import time
from typing import Callable, Iterable, List, Optional

import pandas as pd

from .adf import ADF
from .formula import And, Formula, Iff, Imp, Var
from .generators import _random_formula, random_adf, random_af
from .semantics import Stats, compute


def _timed(fn: Callable[[], list]):
    t0 = time.perf_counter()
    out = fn()
    return out, time.perf_counter() - t0


def _tweety():
    try:
        from . import tweety_bridge
        tweety_bridge.start()
        return tweety_bridge
    except Exception:
        return None


def scaling(sizes: Iterable[int], kinds=("complete", "preferred"), seeds=range(5),
            methods=("naive", "backtracking"), naive_max: int = 9,
            with_tweety: bool = True, max_parents: int = 3,
            budget_s: float = 5.0) -> pd.DataFrame:
    """Temps et nœuds explorés en fonction du nombre d'arguments.

    Garde-fou : dès qu'une exécution d'un couple (méthode, sémantique) dépasse
    ``budget_s`` secondes, ce couple n'est plus lancé sur les tailles suivantes
    (on le signale par une ligne ``abandon``)."""
    tw = _tweety() if with_tweety else None
    rows = []
    stopped = set()
    all_methods = list(methods) + (["tweety"] if tw is not None else [])
    for n in sizes:
        for kind in kinds:
            for m in all_methods:
                if (m, kind) in stopped:
                    continue
                if m == "naive" and n > naive_max:
                    continue
                slow = False
                for seed in seeds:
                    adf = random_adf(n, max_parents, seed=10_000 * n + seed)
                    ref = compute(adf, kind) if m != "backtracking" else None
                    st = Stats()
                    if m == "tweety":
                        res, dt = _timed(lambda: tw.compute(adf, kind))
                    else:
                        res, dt = _timed(lambda: compute(adf, kind, m, st))
                    assert ref is None or res == ref, (n, seed, kind, m)
                    rows.append(dict(n=n, seed=seed, semantics=kind, method=m, time_s=dt,
                                     nodes=st.nodes if m != "tweety" else None, count=len(res)))
                    slow |= dt > budget_s
                if slow:
                    stopped.add((m, kind))
                    rows.append(dict(n=n, seed=-1, semantics=kind, method=m, time_s=None,
                                     nodes=None, count=None, note="abandon"))
    return pd.DataFrame(rows)


def wide_conditions(ks: Iterable[int], seeds=range(3), enum_limit: int = 30) -> pd.DataFrame:
    """Un argument r dont la condition porte sur k parents restant indécis.

    Cas difficile pour l'énumération : φ_r est une **tautologie** (une chaîne
    d'implications circulaire entraîne p_0 ↔ p_{k-1}), donc les 2^k complétions
    doivent toutes être examinées avant de conclure Γ(v)(r) = t. Les parents
    sont mélangés aléatoirement selon la graine. On compare au calcul par SAT
    (deux appels : φ satisfiable ? ¬φ satisfiable ?).
    """
    rows = []
    for k in ks:
        for seed in seeds:
            rng = random.Random(seed * 101 + k)
            parents = [f"p{i}" for i in range(k)]
            order = parents[:]
            rng.shuffle(order)
            chain = And(tuple(Imp(Var(a), Var(b)) for a, b in zip(order, order[1:] + order[:1])))
            phi: Formula = Imp(chain, Iff(Var(order[0]), Var(order[-1])))
            conds = {p: Var(p) for p in parents}  # auto-support : restent indécis
            conds["r"] = phi
            adf = ADF(parents + ["r"], conds)
            ref = None
            for label, limit in (("énumération", enum_limit), ("SAT", 0)):
                st = Stats()
                res, dt = _timed(lambda: compute(adf, "grounded", stats=st, enum_limit=limit))
                ref = res if ref is None else ref
                assert res == ref and res[0][-1] is True
                rows.append(dict(k=k, seed=seed, method=label, time_s=dt, sat_calls=st.sat_calls))
    return pd.DataFrame(rows)


def two_valued(sizes: Iterable[int], seeds=range(3), bt_max: int = 40,
               with_tweety: bool = True) -> pd.DataFrame:
    """Modèles à deux valeurs : encodage SAT direct vs recherche vs Tweety."""
    tw = _tweety() if with_tweety else None
    rows = []
    for n in sizes:
        for seed in seeds:
            adf = random_adf(n, 3, seed=777 * n + seed)
            res, dt = _timed(lambda: compute(adf, "model", "sat"))
            rows.append(dict(n=n, seed=seed, method="sat", time_s=dt, count=len(res)))
            if n <= bt_max:
                r2, dt = _timed(lambda: compute(adf, "model", "backtracking"))
                assert r2 == res
                rows.append(dict(n=n, seed=seed, method="backtracking", time_s=dt, count=len(r2)))
            if tw is not None:
                r3, dt = _timed(lambda: tw.compute(adf, "model"))
                assert r3 == res
                rows.append(dict(n=n, seed=seed, method="tweety", time_s=dt, count=len(r3)))
    return pd.DataFrame(rows)


def dung_baseline(sizes: Iterable[int], seeds=range(5), p: float = 0.25) -> pd.DataFrame:
    """Baseline Dung (extensions par force brute) vs moteur ADF sur la traduction."""
    rows = []
    for n in sizes:
        for seed in seeds:
            af = random_af(n, p, seed=31 * n + seed)
            adf = af.to_adf()
            ext, dt = _timed(af.preferred_extensions)
            rows.append(dict(n=n, seed=seed, method="Dung (ensembles)", time_s=dt, count=len(ext)))
            res, dt = _timed(lambda: compute(adf, "preferred"))
            assert set(res) == {af.labelling(e) for e in ext}
            rows.append(dict(n=n, seed=seed, method="ADF (backtracking)", time_s=dt, count=len(res)))
    return pd.DataFrame(rows)
