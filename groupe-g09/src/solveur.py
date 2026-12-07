"""Décision CP-SAT à palette fixée et recherche dichotomique du minimum."""

from dataclasses import dataclass
from math import isfinite
from time import perf_counter
from typing import Hashable, Literal

import networkx as nx
from ortools.sat.python import cp_model

from .heuristiques import dsatur, valider_graphe
from .verification import verifier

StatutDecision = Literal["FAISABLE", "INFAISABLE", "INDETERMINE"]


@dataclass(frozen=True)
class Decision:
    """Résultat d'une tentative à palette fixée."""

    k: int
    statut: StatutDecision
    origine: str
    couleurs: dict[Hashable, int] | None = None


@dataclass(frozen=True)
class Optimum:
    """Coloration vérifiée, bornes et trace des décisions."""

    couleurs: dict[Hashable, int]
    borne_inferieure: int
    borne_superieure: int
    statut: Literal["OPTIMAL", "NON_PROUVE"]
    decisions: tuple[Decision, ...]
    secondes: float
    symetrie: bool


def _valider_budget(secondes: float) -> None:
    if type(secondes) not in (int, float) or not isfinite(secondes) or secondes < 0:
        raise ValueError("Le budget doit être fini et positif ou nul.")


def _decider(graphe: nx.Graph, k: int, echeance: float, symetrie: bool) -> Decision:
    # Une palette négative est impossible, même pour le graphe vide.
    if k < 0 or (k == 0 and len(graphe) > 0):
        return Decision(k, "INFAISABLE", "palette impossible")
    if len(graphe) == 0:
        return Decision(k, "FAISABLE", "graphe vide", {})
    if perf_counter() >= echeance:
        return Decision(k, "INDETERMINE", "budget épuisé")

    modele = cp_model.CpModel()
    maximum_palette = min(k, len(graphe)) - 1
    couleurs = {
        v: modele.new_int_var(0, maximum_palette, f"c_{i}")
        for i, v in enumerate(graphe)
    }
    for u, v in graphe.edges:
        modele.add(couleurs[u] != couleurs[v])

    if symetrie:
        precedent = None
        for i, couleur in enumerate(couleurs.values()):
            if precedent is None:
                modele.add(couleur == 0)
                precedent = couleur
            else:
                modele.add(couleur <= precedent + 1)
                maximum = modele.new_int_var(0, min(i, maximum_palette), f"max_{i}")
                modele.add_max_equality(maximum, [precedent, couleur])
                precedent = maximum

    restant = echeance - perf_counter()
    if restant <= 0:
        return Decision(k, "INDETERMINE", "budget épuisé")
    solveur = cp_model.CpSolver()
    solveur.parameters.max_time_in_seconds = restant
    solveur.parameters.num_search_workers = 1
    statut = solveur.solve(modele)
    if statut in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        affectation = {v: solveur.value(c) for v, c in couleurs.items()}
        if not verifier(graphe, affectation, k).valide:
            raise RuntimeError("Coloration CP-SAT rejetée par le vérificateur.")
        return Decision(k, "FAISABLE", solveur.status_name(statut), affectation)
    if statut == cp_model.INFEASIBLE:
        return Decision(k, "INFAISABLE", "INFEASIBLE")
    if statut == cp_model.UNKNOWN:
        return Decision(k, "INDETERMINE", "UNKNOWN")
    raise RuntimeError(f"Échec du modèle CP-SAT ({solveur.status_name(statut)}).")


def decider(
    graphe: nx.Graph, k: int, secondes: float = 10.0, symetrie: bool = True
) -> Decision:
    """Teste la faisabilité à k couleurs sous le budget indiqué."""
    debut = perf_counter()
    valider_graphe(graphe)
    _valider_budget(secondes)
    if type(k) is not int or k < 0:
        raise ValueError("La taille de palette doit être un entier positif ou nul.")
    return _decider(graphe, k, debut + secondes, symetrie)


def minimiser(
    graphe: nx.Graph, secondes: float = 10.0, symetrie: bool = True
) -> Optimum:
    """Cherche un témoin valide et la preuve d'infaisabilité à k moins un."""
    debut = perf_counter()
    _valider_budget(secondes)
    heuristique = dsatur(graphe)
    meilleure = heuristique.couleurs
    if not verifier(graphe, meilleure).valide:
        raise RuntimeError("Coloration DSATUR rejetée par le vérificateur.")

    bas = 2 if graphe.number_of_edges() else int(len(graphe) > 0)
    haut = heuristique.frequences
    trace: list[Decision] = []
    while bas < haut:
        k = (bas + haut) // 2
        decision = _decider(graphe, k, debut + secondes, symetrie)
        trace.append(decision)
        if decision.statut == "INFAISABLE":
            bas = k + 1
        elif decision.couleurs is not None:
            meilleure = decision.couleurs
            haut = len(set(meilleure.values()))
        else:
            break

    prouve = any(d.k == haut - 1 and d.statut == "INFAISABLE" for d in trace)
    if bas == haut and not prouve:
        preuve = _decider(graphe, haut - 1, debut + secondes, symetrie)
        trace.append(preuve)
        if preuve.statut == "FAISABLE":
            raise RuntimeError("La décision contredit la borne inférieure.")
        prouve = preuve.statut == "INFAISABLE"
    return Optimum(
        meilleure, bas, haut, "OPTIMAL" if prouve else "NON_PROUVE",
        tuple(trace), perf_counter() - debut, symetrie,
    )
