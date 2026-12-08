import numpy as np

class BudgetExhausted(Exception):
    pass

BudgetExceeded = BudgetExhausted  # Backwards-compatible spelling.

class Problem:
    """Encapsule une fonction objectif et compte le nombre d'appels."""
    def __init__(self, name, func, mode, dim, bounds=None, optimum=None, max_evals=5000):
        self.name = name
        self.raw_func = func
        self.mode = mode        
        self.dim = dim
        self.bounds = bounds     
        self.optimum = optimum    
        self.max_evals = max_evals
        self.evals = 0
        self.best_val = np.inf
        self.best_solution = None
        self.metadata = {}
        self.history = []        

    def reset(self):
        self.evals = 0
        self.best_val = np.inf
        self.best_solution = None
        self.history = []

    def __call__(self, x):
        if self.evals >= self.max_evals:
            raise BudgetExhausted()
        val = float(self.raw_func(x))
        self.evals += 1
        if val < self.best_val:
            self.best_val = val
            self.best_solution = np.array(x, copy=True)
        if self.evals % 50 == 0 or self.evals == 1:
            self.history.append((self.evals, self.best_val))
        return val


def get_benchmarks(dim_cont=10, max_evals=5000):
    """Crée le banc de test complet : 5 fonctions continues et deux problèmes combinatoires déterministes."""
    problems = []

    # 1 Continue
    # Sphère 
    problems.append(Problem(
        "Sphere", lambda x: np.sum(x**2),
        "continuous", dim_cont, (-5.12, 5.12), np.zeros(dim_cont), max_evals
    ))

    # Rosenbrock
    problems.append(Problem(
        "Rosenbrock", lambda x: np.sum(100.0 * (x[1:] - x[:-1]**2)**2 + (1 - x[:-1])**2),
        "continuous", dim_cont, (-5.0, 10.0), np.ones(dim_cont), max_evals
    ))

    # Rastrigin
    problems.append(Problem(
        "Rastrigin", lambda x: 10 * len(x) + np.sum(x**2 - 10 * np.cos(2 * np.pi * x)),
        "continuous", dim_cont, (-5.12, 5.12), np.zeros(dim_cont), max_evals
    ))

    problems.append(Problem(
        "Ackley", lambda x: -20.0 * np.exp(-0.2 * np.sqrt(np.mean(x**2)))
        - np.exp(np.mean(np.cos(2.0 * np.pi * x))) + 20.0 + np.e,
        "continuous", dim_cont, (-32.768, 32.768), np.zeros(dim_cont), max_evals
    ))

    # Schwefel
    problems.append(Problem(
        "Schwefel", lambda x: 418.9829 * len(x) - np.sum(x * np.sin(np.sqrt(np.abs(x)))),
        "continuous", dim_cont, (-500.0, 500.0), np.full(dim_cont, 420.9687), max_evals
    ))
    # 2 Combinatoire
    rng = np.random.default_rng(42)
    #TSP
    
    n_tsp = 15
    cities = rng.uniform(0, 100, size=(n_tsp, 2))
    dist_tsp = np.linalg.norm(cities[:, None, :] - cities[None, :, :], axis=-1)
    problems.append(Problem(
        "TSP_15", lambda p, d=dist_tsp: np.sum(d[p, np.roll(p, -1)]),
        "permutation", n_tsp, max_evals=max_evals
    ))
    problems[-1].metadata = {"cities": cities.copy()}
    #QAP

    n_qap = 15
    flow = rng.integers(0, 20, size=(n_qap, n_qap))
    dist_qap = rng.integers(1, 50, size=(n_qap, n_qap))
    np.fill_diagonal(flow, 0)
    np.fill_diagonal(dist_qap, 0)
    problems.append(Problem(
        "QAP_15", lambda p, f=flow, d=dist_qap: np.sum(f * d[np.ix_(p, p)]),
        "permutation", n_qap, max_evals=max_evals
    ))

    problems[-1].metadata = {"flow": flow.copy(), "distance": dist_qap.copy()}
    return problems
