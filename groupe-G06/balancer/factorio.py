"""Données de recettes de Factorio (version 1.1, mode « normal ») et scénarios prêts à l'emploi.

Source : wiki officiel de Factorio (pages des recettes et des machines). Les durées sont
celles d'un craft à vitesse 1 ; une machine de vitesse ``s`` réalise un craft en ``time / s``
secondes. Les coûts des machines sont des unités arbitraires choisies pour refléter
l'ordre de grandeur de leur coût de fabrication (ils ne viennent pas du jeu).
"""
from __future__ import annotations

from typing import Dict, Optional

from .model import (BeltTier, Item, Machine, Problem, Recipe, MAX_OUTPUT, MIN_MACHINES)

MACHINES = [
    Machine("assembling-machine-1", "crafting", 0.5, cost=2),
    Machine("assembling-machine-2", "crafting", 0.75, cost=4),
    Machine("assembling-machine-3", "crafting", 1.25, cost=10),
    Machine("stone-furnace", "smelting", 1.0, cost=1),
    Machine("steel-furnace", "smelting", 2.0, cost=3),
    Machine("electric-furnace", "smelting", 2.0, cost=5),
    Machine("chemical-plant", "chemistry", 1.0, cost=5),
    Machine("oil-refinery", "oil-processing", 1.0, cost=10),
]

FLUIDS = {"crude-oil", "water", "petroleum-gas", "heavy-oil", "light-oil"}

# (nom, entrées, sorties, durée, catégorie)
RECIPES = [
    ("iron-plate", {"iron-ore": 1}, {"iron-plate": 1}, 3.2, "smelting"),
    ("copper-plate", {"copper-ore": 1}, {"copper-plate": 1}, 3.2, "smelting"),
    ("steel-plate", {"iron-plate": 5}, {"steel-plate": 1}, 16, "smelting"),
    ("iron-gear-wheel", {"iron-plate": 2}, {"iron-gear-wheel": 1}, 0.5, "crafting"),
    ("copper-cable", {"copper-plate": 1}, {"copper-cable": 2}, 0.5, "crafting"),
    ("electronic-circuit", {"iron-plate": 1, "copper-cable": 3}, {"electronic-circuit": 1}, 0.5, "crafting"),
    ("advanced-circuit", {"plastic-bar": 2, "copper-cable": 4, "electronic-circuit": 2},
     {"advanced-circuit": 1}, 6, "crafting"),
    ("pipe", {"iron-plate": 1}, {"pipe": 1}, 0.5, "crafting"),
    ("engine-unit", {"steel-plate": 1, "iron-gear-wheel": 1, "pipe": 2}, {"engine-unit": 1}, 10, "crafting"),
    ("transport-belt", {"iron-plate": 1, "iron-gear-wheel": 1}, {"transport-belt": 2}, 0.5, "crafting"),
    ("inserter", {"electronic-circuit": 1, "iron-gear-wheel": 1, "iron-plate": 1}, {"inserter": 1}, 0.5, "crafting"),
    ("automation-science-pack", {"copper-plate": 1, "iron-gear-wheel": 1}, {"automation-science-pack": 1}, 5, "crafting"),
    ("logistic-science-pack", {"inserter": 1, "transport-belt": 1}, {"logistic-science-pack": 1}, 6, "crafting"),
    ("chemical-science-pack", {"engine-unit": 2, "advanced-circuit": 3, "sulfur": 1},
     {"chemical-science-pack": 2}, 24, "crafting"),
    ("plastic-bar", {"petroleum-gas": 20, "coal": 1}, {"plastic-bar": 2}, 1, "chemistry"),
    ("sulfur", {"water": 30, "petroleum-gas": 30}, {"sulfur": 2}, 1, "chemistry"),
    ("basic-oil-processing", {"crude-oil": 100}, {"petroleum-gas": 45}, 5, "oil-processing"),
    ("advanced-oil-processing", {"crude-oil": 100, "water": 50},
     {"heavy-oil": 25, "light-oil": 45, "petroleum-gas": 55}, 5, "oil-processing"),
    ("heavy-oil-cracking", {"water": 30, "heavy-oil": 40}, {"light-oil": 30}, 2, "chemistry"),
    ("light-oil-cracking", {"water": 30, "light-oil": 30}, {"petroleum-gas": 20}, 2, "chemistry"),
]

RAW = ["iron-ore", "copper-ore", "coal", "crude-oil", "water"]

BELTS = [
    BeltTier("transport-belt (jaune)", 15.0, 1.0),
    BeltTier("fast-transport-belt (rouge)", 30.0, 2.5),
    BeltTier("express-transport-belt (bleu)", 45.0, 4.5),
]


def base_problem(name: str, mode: str, targets: Dict[str, float], *,
                 supply: Optional[Dict[str, Optional[float]]] = None,
                 loss: float = 0.0,
                 machine_limits: Optional[Dict[str, int]] = None,
                 machine_limit_total: Optional[int] = None,
                 belts: bool = False,
                 productivity: Optional[Dict[str, float]] = None) -> Problem:
    """Construit un problème sur l'arbre technologique vanilla.

    ``loss`` est appliqué à tous les items solides (pertes de manutention),
    ``machine_limits`` restreint le nombre de machines de chaque type.
    Seules les recettes utiles aux cibles sont conservées.
    """
    machines = {}
    for m in MACHINES:
        mm = Machine(m.name, m.category, m.speed, m.cost, None)
        if machine_limits and m.name in machine_limits:
            mm.limit = machine_limits[m.name]
        machines[m.name] = mm

    recipes = {n: Recipe(n, dict(i), dict(o), t, c) for n, i, o, t, c in RECIPES}
    if productivity:
        for n, p in productivity.items():
            recipes[n].productivity = p

    # ne garder que les recettes atteignables depuis les cibles (descente dans l'arbre)
    needed_items, stack = set(), list(targets)
    keep = {}
    while stack:
        it = stack.pop()
        if it in needed_items:
            continue
        needed_items.add(it)
        for r in recipes.values():
            if it in r.outputs and r.name not in keep:
                keep[r.name] = r
                stack.extend(r.inputs)
                stack.extend(r.outputs)
    all_items = set()
    for r in keep.values():
        all_items |= set(r.inputs) | set(r.outputs)
    all_items |= set(targets)

    items = {it: Item(it, fluid=it in FLUIDS, loss=(0.0 if it in FLUIDS or it in RAW else loss))
             for it in sorted(all_items)}
    sup = {it: None for it in RAW if it in items}
    if supply:
        sup.update({k: v for k, v in supply.items() if k in items})

    p = Problem(name=name, machines=machines, items=items, recipes=keep, supply=sup, mode=mode,
                targets=dict(targets), machine_limit_total=machine_limit_total,
                belts=list(BELTS) if belts else None)
    p.validate()
    return p


# ---------------------------------------------------------------------------- scénarios
def scenario(name: str) -> Problem:
    """Scénarios de démonstration utilisés dans le rapport et les tests."""
    if name == "red-science":
        # 1 pack rouge / s au moindre coût
        return base_problem("red-science", MIN_MACHINES, {"automation-science-pack": 1.0})
    if name == "red-green":
        # plusieurs produits : 1 rouge/s et 1 vert/s, avec convoyeurs par paliers
        return base_problem("red-green", MIN_MACHINES,
                            {"automation-science-pack": 1.0, "logistic-science-pack": 1.0}, belts=True)
    if name == "red-green-lossy":
        # même chose avec 2 % de pertes de manutention sur les solides
        return base_problem("red-green-lossy", MIN_MACHINES,
                            {"automation-science-pack": 1.0, "logistic-science-pack": 1.0}, loss=0.02)
    if name == "electronic-limited":
        # max de circuits verts avec un parc de machines limité et un minerai plafonné
        return base_problem("electronic-limited", MAX_OUTPUT, {"electronic-circuit": 1.0},
                            supply={"iron-ore": 20.0, "copper-ore": 30.0},
                            machine_limits={"assembling-machine-3": 4, "assembling-machine-2": 6,
                                            "assembling-machine-1": 20, "steel-furnace": 12,
                                            "electric-furnace": 0, "stone-furnace": 30})
    if name == "science-mix-limited":
        # plusieurs produits à ratio fixe 1:1 avec budget total de 60 machines
        return base_problem("science-mix-limited", MAX_OUTPUT,
                            {"automation-science-pack": 1.0, "logistic-science-pack": 1.0},
                            machine_limit_total=60)
    if name == "plastic":
        # choix entre traitement basique / avancé du pétrole et craquage
        return base_problem("plastic", MIN_MACHINES, {"plastic-bar": 10.0},
                            supply={"crude-oil": None, "water": None, "coal": None})
    if name == "chemical-science":
        return base_problem("chemical-science", MIN_MACHINES, {"chemical-science-pack": 0.5})
    raise KeyError(f"scénario inconnu : {name}")


SCENARIOS = ["red-science", "red-green", "red-green-lossy", "electronic-limited",
             "science-mix-limited", "plastic", "chemical-science"]
