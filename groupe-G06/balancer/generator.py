"""Générateur d'instances synthétiques « arbre de production ».

On construit l'arbre du haut vers le bas : la (ou les) cible(s) au niveau 0, chaque item
intermédiaire reçoit une recette dont les entrées sont soit de nouveaux items du niveau
suivant, soit des ressources brutes, soit (avec probabilité ``share_prob``) un item déjà créé
à un niveau plus profond — l'arbre devient alors un DAG avec des intermédiaires partagés,
sans cycle possible. Optionnellement on ajoute des recettes alternatives et des sous-produits.

Tous les tirages passent par ``random.Random(seed)`` : une instance est entièrement
reproductible à partir de ses paramètres.
"""
from __future__ import annotations

import random
from typing import Dict, List, Optional

from .model import BeltTier, Item, Machine, Problem, Recipe, MIN_MACHINES, MAX_OUTPUT

GEN_MACHINES = [
    Machine("asm-lent", "crafting", 0.5, cost=2),
    Machine("asm-moyen", "crafting", 0.75, cost=4),
    Machine("asm-rapide", "crafting", 1.25, cost=10),
    Machine("four-pierre", "smelting", 1.0, cost=1),
    Machine("four-acier", "smelting", 2.0, cost=3),
]
TIMES = [0.5, 1, 2, 3.2, 5, 10]
AMOUNTS = [1, 1, 1, 2, 2, 3, 4]


def generate(seed: int = 0, depth: int = 4, branching: int = 3, n_raw: int = 3,
             share_prob: float = 0.3, alt_prob: float = 0.15, byproduct_prob: float = 0.1,
             loss_max: float = 0.0, n_targets: int = 1, mode: str = MIN_MACHINES,
             demand: Optional[float] = None, budget_factor: Optional[float] = None,
             belts: bool = False, name: Optional[str] = None) -> Problem:
    """Génère une instance.

    ``budget_factor`` (mode max_output) : parc total = budget_factor × nombre de recettes,
    et un plafond est tiré pour chaque ressource brute.
    ``demand`` (mode min_machines) : si None, la demande est normalisée pour que la relaxation
    continue demande ≈ 5 machines par recette (les quantités se multipliant d'un niveau à
    l'autre, une demande fixe donnerait des parcs de taille absurde sur les arbres profonds).
    """
    rng = random.Random(seed)
    raws = [f"minerai-{k}" for k in range(n_raw)]
    items: Dict[str, Item] = {r: Item(r) for r in raws}
    level: Dict[str, int] = {}
    recipes: Dict[str, Recipe] = {}
    counter = [0]

    def new_item(lvl: int) -> str:
        counter[0] += 1
        name_ = f"item-{counter[0]}"
        items[name_] = Item(name_, loss=round(rng.uniform(0, loss_max), 3) if loss_max > 0 else 0.0)
        level[name_] = lvl
        return name_

    def make_recipe(out: str, lvl: int, suffix: str = "") -> Recipe:
        k = rng.randint(1, branching)
        inputs: Dict[str, float] = {}
        for _ in range(k):
            deeper = [it for it, l in level.items() if l > lvl]
            if lvl + 1 >= depth:
                src = rng.choice(raws)
            elif deeper and rng.random() < share_prob:
                src = rng.choice(deeper)
            elif lvl > 0 and rng.random() < 0.15:
                src = rng.choice(raws)
            else:
                src = new_item(lvl + 1)
                pending.append(src)
            inputs[src] = inputs.get(src, 0) + rng.choice(AMOUNTS)
        only_raw = all(i in raws for i in inputs)
        cat = "smelting" if only_raw and len(inputs) == 1 else "crafting"
        outputs = {out: float(rng.choice([1, 1, 1, 2]))}
        if rng.random() < byproduct_prob:
            bp = rng.choice([it for it in items if it not in raws and it != out] or [out])
            if bp != out and level.get(bp, 0) > lvl:   # sous-produit d'un niveau plus profond
                outputs[bp] = float(rng.choice([1, 2]))
        r = Recipe(f"r-{out}{suffix}", {i: float(a) for i, a in inputs.items()}, outputs,
                   float(rng.choice(TIMES)), cat)
        return r

    targets = [new_item(0) for _ in range(n_targets)]
    pending: List[str] = list(targets)
    while pending:
        it = pending.pop(0)
        lvl = level[it]
        r = make_recipe(it, lvl)
        recipes[r.name] = r
        if rng.random() < alt_prob:
            alt = make_recipe(it, lvl, suffix="-alt")
            recipes[alt.name] = alt

    used = set()
    for r in recipes.values():
        used |= set(r.inputs) | set(r.outputs)
    items = {k: v for k, v in items.items() if k in used or k in targets}
    supply: Dict[str, Optional[float]] = {r: None for r in raws if r in items}

    p = Problem(name=name or f"gen-s{seed}-d{depth}-b{branching}",
                machines={m.name: Machine(m.name, m.category, m.speed, m.cost) for m in GEN_MACHINES},
                items=items, recipes=recipes, supply=supply, mode=mode,
                targets={t: 1.0 for t in targets},
                belts=[BeltTier("lent", 15, 1), BeltTier("rapide", 30, 2.5), BeltTier("express", 45, 4.5)]
                if belts else None)
    if mode == MIN_MACHINES:
        if demand is None:
            from .solvers import solve_lp
            m1 = solve_lp(p).total_machines()
            raw = 5 * len(recipes) / m1 if m1 > 0 else 1.0
            demand = float(f"{raw:.2g}")   # 2 chiffres significatifs
        p.targets = {t: demand for t in targets}
    if mode == MAX_OUTPUT:
        bf = budget_factor if budget_factor is not None else 2.5
        p.machine_limit_total = max(len(recipes), int(round(bf * len(recipes))))
        p.machines["asm-rapide"].limit = max(1, len(recipes) // 3)
        for r in supply:
            p.supply[r] = float(rng.choice([10, 20, 40, 80]))
    p.validate()
    return p
