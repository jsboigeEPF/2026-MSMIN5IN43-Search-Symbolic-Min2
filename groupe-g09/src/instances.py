"""Génération d'émetteurs et graphe d'interférence par distance."""

from itertools import combinations
from math import dist, isfinite
from random import Random
from typing import Mapping

import networkx as nx

Position = tuple[float, float]


def _distance_valide(valeur: float) -> bool:
    return type(valeur) in (int, float) and isfinite(valeur) and valeur >= 0


def graphe_interference(
    positions: Mapping[int, Position], seuil: float
) -> nx.Graph:
    """Relie les émetteurs distincts à distance euclidienne au plus seuil."""
    if not _distance_valide(seuil):
        raise ValueError("Le seuil doit être fini et positif ou nul.")
    for position in positions.values():
        if not isinstance(position, (tuple, list)) or len(position) != 2 or not all(
            type(coordonnee) in (int, float) and isfinite(coordonnee)
            for coordonnee in position
        ):
            raise ValueError("Chaque position doit contenir deux coordonnées finies.")
    graphe = nx.Graph()
    graphe.add_nodes_from(
        (sommet, {"position": tuple(position)}) for sommet, position in positions.items()
    )
    graphe.add_edges_from(
        (u, v) for u, v in combinations(positions, 2)
        if dist(positions[u], positions[v]) <= seuil
    )
    return graphe


def generer_instance(
    nombre: int, seuil: float, graine: int, cote: float = 100.0
) -> nx.Graph:
    """Tire des positions uniformes dans un carré, avec une graine locale."""
    if type(nombre) is not int or nombre < 0:
        raise ValueError("Le nombre d'émetteurs doit être un entier positif ou nul.")
    if type(graine) is not int:
        raise ValueError("La graine doit être entière.")
    if not _distance_valide(cote) or cote == 0:
        raise ValueError("Le côté doit être fini et strictement positif.")
    alea = Random(graine)
    positions = {i: (alea.random() * cote, alea.random() * cote) for i in range(nombre)}
    return graphe_interference(positions, seuil)
