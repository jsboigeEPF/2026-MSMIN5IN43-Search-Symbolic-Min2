"""Colorations gloutonne et DSATUR pour graphes simples non orientés."""

from dataclasses import dataclass
from time import perf_counter
from typing import Hashable

import networkx as nx


@dataclass(frozen=True)
class Coloration:
    couleurs: dict[Hashable, int]
    frequences: int
    secondes: float


def valider_graphe(graphe: nx.Graph) -> None:
    """Rejette orientations, arêtes multiples et boucles."""
    if graphe.is_directed() or graphe.is_multigraph() or nx.number_of_selfloops(graphe):
        raise ValueError("Un graphe simple non orienté est requis.")


def _premiere_couleur(interdites: set[int]) -> int:
    return next(c for c in range(len(interdites) + 1) if c not in interdites)


def glouton(graphe: nx.Graph) -> Coloration:
    """Traite les sommets dans l'ordre d'insertion."""
    debut = perf_counter()
    valider_graphe(graphe)
    couleurs: dict[Hashable, int] = {}
    for sommet in graphe:
        interdites = {couleurs[v] for v in graphe[sommet] if v in couleurs}
        couleurs[sommet] = _premiere_couleur(interdites)
    return Coloration(couleurs, len(set(couleurs.values())), perf_counter() - debut)


def dsatur(graphe: nx.Graph) -> Coloration:
    """Maximise saturation, puis degré total, puis priorité d'insertion."""
    debut = perf_counter()
    valider_graphe(graphe)
    couleurs: dict[Hashable, int] = {}
    ordre = {v: i for i, v in enumerate(graphe)}
    degres = dict(graphe.degree())
    voisines: dict[Hashable, set[int]] = {v: set() for v in graphe}
    while voisines:
        sommet = max(voisines, key=lambda v: (len(voisines[v]), degres[v], -ordre[v]))
        couleur = _premiere_couleur(voisines.pop(sommet))
        couleurs[sommet] = couleur
        for voisin in graphe[sommet]:
            if voisin in voisines:
                voisines[voisin].add(couleur)
    return Coloration(couleurs, len(set(couleurs.values())), perf_counter() - debut)
