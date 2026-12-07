"""Contrôle d'une coloration sans dépendance au solveur exact."""

from dataclasses import dataclass
from typing import Hashable, Mapping

import networkx as nx


@dataclass(frozen=True)
class Verification:
    """Détail des erreurs et du nombre de fréquences affectées aux sommets."""

    manquants: tuple[Hashable, ...]
    inconnus: tuple[Hashable, ...]
    invalides: tuple[Hashable, ...]
    conflits: tuple[tuple[Hashable, Hashable], ...]
    frequences: int
    respecte_limite: bool

    @property
    def nombre_conflits(self) -> int:
        return len(self.conflits)

    @property
    def valide(self) -> bool:
        erreurs = (self.manquants, self.inconnus, self.invalides, self.conflits)
        return not any(erreurs) and self.respecte_limite


def verifier(
    graphe: nx.Graph, couleurs: Mapping[Hashable, object], k: int | None = None
) -> Verification:
    """Vérifie les couleurs entières non négatives et une limite de cardinalité."""
    if k is not None and (type(k) is not int or k < 0):
        raise ValueError("La limite doit être un entier positif ou nul.")
    affectees = {v: couleurs[v] for v in graphe if v in couleurs}
    valides = {v: c for v, c in affectees.items() if type(c) is int and c >= 0}
    frequences = len(set(valides.values()))
    return Verification(
        manquants=tuple(v for v in graphe if v not in couleurs),
        inconnus=tuple(v for v in couleurs if v not in graphe),
        invalides=tuple(v for v in affectees if v not in valides),
        conflits=tuple(
            (u, v) for u, v in graphe.edges
            if u in valides and v in valides and valides[u] == valides[v]
        ),
        frequences=frequences,
        respecte_limite=k is None or frequences <= k,
    )
