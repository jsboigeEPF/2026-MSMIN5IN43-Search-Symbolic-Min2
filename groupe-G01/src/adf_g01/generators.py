"""Instances : générateurs aléatoires reproductibles et exemples commentés.

Toutes les instances sont synthétiques (aucune donnée externe) ; la graine
fixe rend chaque expérience rejouable.
"""
from __future__ import annotations

import random
from typing import Dict, List, Optional

from .adf import ADF
from .dung import AF
from .formula import BOTTOM, TOP, And, Formula, Iff, Imp, Not, Or, Var, Xor, conj, disj


def random_af(n: int, p_attack: float = 0.2, seed: Optional[int] = None) -> AF:
    """AF d'Erdős–Rényi : chaque attaque (a, b) existe avec probabilité p."""
    rng = random.Random(seed)
    args = [f"a{i}" for i in range(n)]
    attacks = {(a, b) for a in args for b in args if rng.random() < p_attack}
    return AF(args, attacks)


def _random_formula(rng: random.Random, parents: List[str], depth: int,
                    connectives: str) -> Formula:
    if not parents:
        return rng.choice([TOP, BOTTOM, TOP])
    if depth == 0 or len(parents) == 1:
        v = Var(rng.choice(parents))
        return Not(v) if rng.random() < 0.5 else v
    op = rng.choice(connectives)
    split = rng.randint(1, len(parents) - 1)
    rng.shuffle(parents)
    left = _random_formula(rng, parents[:split], depth - 1, connectives)
    right = _random_formula(rng, parents[split:], depth - 1, connectives)
    return {"&": lambda: And((left, right)), "|": lambda: Or((left, right)),
            ">": lambda: Imp(left, right), "=": lambda: Iff(left, right),
            "^": lambda: Xor(left, right)}[op]()


def random_adf(n: int, max_parents: int = 3, seed: Optional[int] = None,
               depth: int = 3, connectives: str = "&|&|>=^",
               p_self: float = 0.05) -> ADF:
    """ADF aléatoire : chaque argument tire 0..max_parents parents et une
    condition aléatoire sur ces parents (tous les parents apparaissent)."""
    rng = random.Random(seed)
    args = [f"s{i}" for i in range(n)]
    conds: Dict[str, Formula] = {}
    for a in args:
        k = rng.randint(0, max_parents)
        pool = [b for b in args if b != a or rng.random() < p_self]
        parents = rng.sample(pool, min(k, len(pool)))
        conds[a] = _random_formula(rng, list(parents), depth, connectives)
    return ADF(args, conds)


def random_bipolar_adf(n: int, max_parents: int = 3, seed: Optional[int] = None) -> ADF:
    """ADF bipolaire : chaque lien est soit un support soit une attaque.

    φ_s = (∨ supports, ou ⊤ s'il n'y en a pas) ∧ (∧ ¬attaquants).
    """
    rng = random.Random(seed)
    args = [f"b{i}" for i in range(n)]
    conds = {}
    for a in args:
        parents = rng.sample([b for b in args if b != a], min(rng.randint(0, max_parents), n - 1))
        sup = [Var(p) for p in parents if rng.random() < 0.4]
        att = [Not(Var(p)) for p in parents if Var(p) not in sup]
        conds[a] = conj(disj(*sup) if sup else TOP, *att)
    return ADF(args, conds)


# ---------------------------------------------------------------- exemples
#: Exemples commentés (fichiers équivalents dans ``data/examples``).
EXAMPLES: Dict[str, str] = {
    # a est un fait ; a SOUTIENT b (b n'est acceptable que si a l'est) ;
    # c est attaqué par b. Impossible à dire avec la seule attaque de Dung.
    "support": "s(a). s(b). s(c).\nac(a,c(v)).\nac(b,a).\nac(c,neg(b)).\n",
    # attaque conjointe : c n'est rejeté que si a ET b sont acceptés.
    "joint_attack": "s(a). s(b). s(c).\nac(a,c(v)).\nac(b,c(v)).\nac(c,neg(and(a,b))).\n",
    # attaque conjointe avec un des deux attaquants contesté par d.
    "joint_attack_contested": ("s(a). s(b). s(c). s(d).\nac(a,c(v)).\nac(b,neg(d)).\n"
                                "ac(c,neg(and(a,b))).\nac(d,neg(b)).\n"),
    # dépendance « au moins deux soutiens sur trois » (seuil, non bipolaire simple).
    "threshold": ("s(x). s(y). s(z). s(r).\nac(x,c(v)).\nac(y,neg(z)).\nac(z,neg(y)).\n"
                  "ac(r,or(and(x,y),or(and(x,z),and(y,z)))).\n"),
    # auto-support : a ← a. Γ ne peut pas « bootstrapper » a.
    "self_support": "s(a). s(b).\nac(a,a).\nac(b,neg(a)).\n",
    # condition non bipolaire (xor) : ni support ni attaque.
    "xor": "s(a). s(b). s(c).\nac(a,neg(b)).\nac(b,neg(a)).\nac(c,xor(a,b)).\n",
    # cycle impair de Dung : seule l'interprétation vide est complète.
    "odd_cycle": "s(a). s(b). s(c).\nac(a,neg(c)).\nac(b,neg(a)).\nac(c,neg(b)).\n",
    # exemple livré avec Tweety (src/main/resources/adf_example.txt)
    "tweety_example": "s(a). s(b). s(c).\nac(a,neg(b)).\nac(b,neg(a)).\nac(c,or(neg(a),neg(b))).\n",
}
