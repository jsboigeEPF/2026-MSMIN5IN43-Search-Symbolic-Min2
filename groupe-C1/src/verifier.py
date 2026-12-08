"""Independent feasibility and objective checks for benchmark solutions."""
from __future__ import annotations

import numpy as np


class SolutionVerificationError(ValueError):
    """Raised when a candidate is infeasible or its reported score is incorrect."""


def recompute_fitness(problem, candidate) -> float:
    """Validate a candidate and recompute its objective without calling raw_func."""
    x = np.asarray(candidate)
    if x.ndim != 1 or len(x) != problem.dim:
        raise SolutionVerificationError(
            f"Expected a vector of length {problem.dim}, got shape {x.shape}."
        )
    if not np.all(np.isfinite(x)):
        raise SolutionVerificationError("Candidate contains a non-finite value.")

    if problem.mode == "continuous":
        x = x.astype(float)
        low, high = problem.bounds
        if np.any(x < low) or np.any(x > high):
            raise SolutionVerificationError("Continuous candidate is outside its bounds.")
        if problem.name == "Sphere":
            value = sum(float(v) * float(v) for v in x)
        elif problem.name == "Rosenbrock":
            value = sum(100.0 * (x[i + 1] - x[i] ** 2) ** 2 + (1.0 - x[i]) ** 2
                        for i in range(len(x) - 1))
        elif problem.name == "Rastrigin":
            value = 10.0 * len(x) + sum(float(v) ** 2 - 10.0 * np.cos(2.0 * np.pi * v) for v in x)
        elif problem.name == "Ackley":
            mean_square = sum(float(v) ** 2 for v in x) / len(x)
            mean_cosine = sum(np.cos(2.0 * np.pi * v) for v in x) / len(x)
            value = -20.0 * np.exp(-0.2 * np.sqrt(mean_square)) - np.exp(mean_cosine) + 20.0 + np.e
        elif problem.name == "Schwefel":
            value = 418.9829 * len(x) - sum(float(v) * np.sin(np.sqrt(abs(float(v)))) for v in x)
        else:
            raise SolutionVerificationError(f"No independent verifier for {problem.name}.")
        return float(value)

    if problem.mode != "permutation":
        raise SolutionVerificationError(f"Unknown problem mode: {problem.mode}.")
    if not np.all(x == np.floor(x)):
        raise SolutionVerificationError("Permutation contains non-integer entries.")
    permutation = x.astype(int)
    if not np.array_equal(np.sort(permutation), np.arange(problem.dim)):
        raise SolutionVerificationError("Candidate is not a permutation of 0..n-1.")

    data = problem.metadata
    if problem.name.startswith("TSP"):
        cities = np.asarray(data.get("cities"))
        if cities.shape != (problem.dim, 2):
            raise SolutionVerificationError("TSP verifier is missing the city coordinates.")
        total = 0.0
        for i in range(problem.dim):
            a = cities[permutation[i]]
            b = cities[permutation[(i + 1) % problem.dim]]
            total += float(np.sqrt(np.sum((a - b) ** 2)))
        return total
    if problem.name.startswith("QAP"):
        flow = np.asarray(data.get("flow"))
        distance = np.asarray(data.get("distance"))
        if flow.shape != (problem.dim, problem.dim) or distance.shape != flow.shape:
            raise SolutionVerificationError("QAP verifier is missing the instance matrices.")
        total = 0.0
        for i in range(problem.dim):
            for j in range(problem.dim):
                total += float(flow[i, j]) * float(distance[permutation[i], permutation[j]])
        return total
    raise SolutionVerificationError(f"No independent verifier for {problem.name}.")


def verify_solution(problem, candidate, reported_fitness, *, atol=1e-7, rtol=1e-9) -> float:
    """Return the recomputed fitness or raise if the reported score disagrees."""
    measured = recompute_fitness(problem, candidate)
    if not np.isfinite(reported_fitness) or not np.isclose(
        measured, float(reported_fitness), atol=atol, rtol=rtol
    ):
        raise SolutionVerificationError(
            f"Reported fitness {reported_fitness!r} does not match recomputed value {measured:.12g}."
        )
    return measured
