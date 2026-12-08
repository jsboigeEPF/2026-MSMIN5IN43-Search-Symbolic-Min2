"""Structures de données du problème d'équilibrage de ligne de production.

Un *problème* décrit :
  - des items (solides ou fluides), chacun avec un taux de perte de manutention ;
  - des recettes (entrées -> sorties, durée, catégorie de machine, bonus de productivité) ;
  - des types de machines (vitesse, coût, nombre maximal disponible) ;
  - des ressources brutes (débit maximal d'approvisionnement) ;
  - des objectifs : soit des demandes à satisfaire au moindre coût (mode ``min_machines``),
    soit des ratios de sortie dont on maximise le débit (mode ``max_output``) ;
  - éventuellement des paliers de convoyeurs (capacité / coût) pour les items solides.

Toutes les quantités de débit sont exprimées en unités par seconde (items/s ou crafts/s).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

MIN_MACHINES = "min_machines"
MAX_OUTPUT = "max_output"


@dataclass
class Machine:
    name: str
    category: str          # catégorie de recettes acceptée (crafting, smelting, ...)
    speed: float           # vitesse de fabrication (crafting speed)
    cost: float = 1.0      # coût de construction (unités arbitraires)
    limit: Optional[int] = None  # nombre maximal disponible (None = illimité)


@dataclass
class Item:
    name: str
    fluid: bool = False
    loss: float = 0.0      # fraction perdue entre producteur et consommateur (0 <= loss < 1)


@dataclass
class Recipe:
    name: str
    inputs: Dict[str, float]
    outputs: Dict[str, float]
    time: float            # durée d'un craft (s) pour une machine de vitesse 1
    category: str
    productivity: float = 0.0  # bonus multiplicatif sur les sorties (modules de productivité)
    machines: Optional[List[str]] = None  # restriction explicite des machines autorisées


@dataclass
class BeltTier:
    name: str
    capacity: float        # items/s transportés par un convoyeur de ce palier
    cost: float


@dataclass
class Problem:
    name: str
    machines: Dict[str, Machine]
    items: Dict[str, Item]
    recipes: Dict[str, Recipe]
    supply: Dict[str, Optional[float]]   # ressource brute -> débit max (None = illimité)
    mode: str
    targets: Dict[str, float]            # demande (min_machines) ou ratio (max_output)
    machine_limit_total: Optional[int] = None
    belts: Optional[List[BeltTier]] = None
    max_per_group: int = 500             # borne sup. de machines d'un type pour une recette

    # ------------------------------------------------------------------ helpers
    def allowed_machines(self, recipe: Recipe) -> List[Machine]:
        if recipe.machines:
            return [self.machines[m] for m in recipe.machines]
        return [m for m in self.machines.values() if m.category == recipe.category]

    def producers(self, item: str) -> List[Recipe]:
        return [r for r in self.recipes.values() if item in r.outputs]

    def consumers(self, item: str) -> List[Recipe]:
        return [r for r in self.recipes.values() if item in r.inputs]

    def gain(self, recipe: Recipe, item: str) -> float:
        """Quantité d'``item`` effectivement livrée par craft (productivité et perte incluses)."""
        return recipe.outputs[item] * (1.0 + recipe.productivity) * (1.0 - self.items[item].loss)

    def validate(self) -> None:
        if self.mode not in (MIN_MACHINES, MAX_OUTPUT):
            raise ValueError(f"mode inconnu : {self.mode}")
        for r in self.recipes.values():
            for it in list(r.inputs) + list(r.outputs):
                if it not in self.items:
                    raise ValueError(f"recette {r.name} : item inconnu {it}")
            if r.time <= 0:
                raise ValueError(f"recette {r.name} : durée non positive")
            if not self.allowed_machines(r):
                raise ValueError(f"recette {r.name} : aucune machine de catégorie {r.category}")
        for it in self.supply:
            if it not in self.items:
                raise ValueError(f"ressource inconnue {it}")
        for it in self.targets:
            if it not in self.items:
                raise ValueError(f"cible inconnue {it}")
            if not self.producers(it) and it not in self.supply:
                raise ValueError(f"cible {it} : ni produite ni fournie")
        for it in self.items.values():
            if not 0.0 <= it.loss < 1.0:
                raise ValueError(f"item {it.name} : perte hors de [0,1)")

    # ------------------------------------------------------------------ JSON
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "mode": self.mode,
            "targets": self.targets,
            "machine_limit_total": self.machine_limit_total,
            "max_per_group": self.max_per_group,
            "supply": self.supply,
            "machines": {k: asdict(v) for k, v in self.machines.items()},
            "items": {k: asdict(v) for k, v in self.items.items()},
            "recipes": [asdict(r) for r in self.recipes.values()],
            "belts": [asdict(b) for b in self.belts] if self.belts else None,
        }

    @staticmethod
    def from_dict(d: dict) -> "Problem":
        p = Problem(
            name=d["name"],
            machines={k: Machine(**v) for k, v in d["machines"].items()},
            items={k: Item(**v) for k, v in d["items"].items()},
            recipes={r["name"]: Recipe(**r) for r in d["recipes"]},
            supply=dict(d.get("supply", {})),
            mode=d["mode"],
            targets=dict(d["targets"]),
            machine_limit_total=d.get("machine_limit_total"),
            belts=[BeltTier(**b) for b in d["belts"]] if d.get("belts") else None,
            max_per_group=d.get("max_per_group", 500),
        )
        p.validate()
        return p

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def load(path: str | Path) -> "Problem":
        return Problem.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


@dataclass
class Solution:
    """Plan de production : débits, machines, approvisionnements et sorties."""
    method: str
    status: str
    rates: Dict[str, float] = field(default_factory=dict)                # recette -> crafts/s
    machines: Dict[str, Dict[str, float]] = field(default_factory=dict)  # recette -> {machine: n}
    supply: Dict[str, float] = field(default_factory=dict)               # brut -> items/s
    outputs: Dict[str, float] = field(default_factory=dict)              # cible -> items/s
    belts: Dict[str, Dict[str, float]] = field(default_factory=dict)     # item -> {palier: n}
    objectives: Dict[str, float] = field(default_factory=dict)
    solve_time: float = 0.0
    integral: bool = True   # True si le nombre de machines est entier

    @property
    def feasible(self) -> bool:
        return self.status in ("OPTIMAL", "FEASIBLE")

    def total_machines(self) -> float:
        return sum(sum(d.values()) for d in self.machines.values())

    def machine_cost(self, problem: Problem) -> float:
        c = sum(problem.machines[m].cost * n for d in self.machines.values() for m, n in d.items())
        if problem.belts:
            tiers = {b.name: b for b in problem.belts}
            c += sum(tiers[t].cost * n for d in self.belts.values() for t, n in d.items())
        return c

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Solution":
        return Solution(**d)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def load(path: str | Path) -> "Solution":
        return Solution.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def item_balance(problem: Problem, sol: Solution) -> Dict[str, Dict[str, float]]:
    """Bilan par item : production livrée, consommation, sortie, approvisionnement, surplus."""
    out: Dict[str, Dict[str, float]] = {}
    for it in problem.items:
        prod = sum(problem.gain(r, it) * sol.rates.get(r.name, 0.0) for r in problem.producers(it))
        cons = sum(r.inputs[it] * sol.rates.get(r.name, 0.0) for r in problem.consumers(it))
        sup = sol.supply.get(it, 0.0)
        o = sol.outputs.get(it, 0.0)
        out[it] = {"production": prod, "consumption": cons, "supply": sup, "output": o,
                   "surplus": prod + sup - cons - o}
    return out


def utilization(problem: Problem, sol: Solution) -> Dict[str, float]:
    """Taux d'utilisation planifié de chaque groupe de machines (0..1)."""
    u = {}
    for r in problem.recipes.values():
        cap = sum(problem.machines[m].speed * n for m, n in sol.machines.get(r.name, {}).items())
        need = sol.rates.get(r.name, 0.0) * r.time
        u[r.name] = (need / cap) if cap > 1e-12 else (0.0 if need < 1e-12 else float("inf"))
    return u
