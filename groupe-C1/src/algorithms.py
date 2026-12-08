import numpy as np
from benchmarks import BudgetExceeded

def _random_sol(prob, rng):
    if prob.mode == "continuous":
        return rng.uniform(prob.bounds[0], prob.bounds[1], size=prob.dim)
    return rng.permutation(prob.dim)

def _mutate(x, prob, rng, scale=0.1):
    y = x.copy()
    if prob.mode == "continuous":
        low, high = prob.bounds
        sigma = (high - low) * scale
        idx = rng.random(prob.dim) < 0.3
        if not np.any(idx):
            idx[rng.integers(prob.dim)] = True
        y[idx] += rng.normal(0, sigma, size=np.sum(idx))
        return np.clip(y, low, high)
    else:
        i, j = sorted(rng.choice(prob.dim, size=2, replace=False))
        if "TSP" in prob.name:
            y[i:j+1] = y[i:j+1][::-1]  
        else:
            y[i], y[j] = y[j], y[i]   
        return y

def _crossover(p1, p2, prob, rng):
    if prob.mode == "continuous":
        alpha = rng.uniform(-0.2, 1.2, size=prob.dim)
        child = p1 + alpha * (p2 - p1)
        return np.clip(child, prob.bounds[0], prob.bounds[1])
    else:
        n = prob.dim
        i, j = sorted(rng.choice(n, size=2, replace=False))
        child = np.full(n, -1, dtype=int)
        child[i:j+1] = p1[i:j+1]
        rem = [item for item in p2 if item not in child]
        idx = 0
        for k in range(n):
            if child[k] == -1:
                child[k] = rem[idx]
                idx += 1
        return child


def run_random_search(prob, seed):
    rng = np.random.default_rng(seed)
    try:
        while True:
            prob(_random_sol(prob, rng))
    except BudgetExceeded:
        return prob.best_val


def run_hill_climbing(prob, seed):
    rng = np.random.default_rng(seed)
    try:
        curr = _random_sol(prob, rng)
        curr_fit = prob(curr)
        stagnation = 0
        while True:
            cand = _mutate(curr, prob, rng, scale=0.05)
            cand_fit = prob(cand)
            if cand_fit <= curr_fit:
                curr, curr_fit = cand, cand_fit
                stagnation = 0
            else:
                stagnation += 1
        
            if stagnation > 200:
                curr = _random_sol(prob, rng)
                curr_fit = prob(curr)
                stagnation = 0
    except BudgetExceeded:
        return prob.best_val



def run_simulated_annealing(prob, seed):
    rng = np.random.default_rng(seed)
    try:
        curr = _random_sol(prob, rng)
        curr_fit = prob(curr)
        
        sample_fits = [prob(_random_sol(prob, rng)) for _ in range(20)]
        T0 = max(np.std(sample_fits), 1.0)
        while True:
            progress = prob.evals / prob.max_evals
            T = T0 * ((0.001) ** progress) 
            cand = _mutate(curr, prob, rng, scale=0.08)
            cand_fit = prob(cand)
            delta = cand_fit - curr_fit
            if delta < 0 or rng.random() < np.exp(-delta / max(T, 1e-12)):
                curr, curr_fit = cand, cand_fit
    except BudgetExceeded:
        return prob.best_val



def run_genetic_algorithm(prob, seed, pop_size=40):
    rng = np.random.default_rng(seed)
    try:
        pop = [_random_sol(prob, rng) for _ in range(pop_size)]
        fits = np.array([prob(ind) for ind in pop])
        while True:
            new_pop = []
           
            elite_idx = np.argsort(fits)[:2]
            for idx in elite_idx:
                new_pop.append(pop[idx].copy())
            while len(new_pop) < pop_size:
                
                p1 = pop[min(rng.choice(pop_size, 3, replace=False), key=lambda i: fits[i])]
                p2 = pop[min(rng.choice(pop_size, 3, replace=False), key=lambda i: fits[i])]
                child = _crossover(p1, p2, prob, rng) if rng.random() < 0.8 else p1.copy()
                if rng.random() < 0.3:
                    child = _mutate(child, prob, rng, scale=0.08)
                new_pop.append(child)
            pop = new_pop
            fits = np.array([prob(ind) for ind in pop])
    except BudgetExceeded:
        return prob.best_val


def run_adaptive_specialist(prob, seed):
    rng = np.random.default_rng(seed)
    try:
        if prob.mode == "continuous":
            pop_size = 30
            F, CR = 0.7, 0.9
            pop = np.array([_random_sol(prob, rng) for _ in range(pop_size)])
            fits = np.array([prob(ind) for ind in pop])
            while True:
                for i in range(pop_size):
                    idxs = [idx for idx in range(pop_size) if idx != i]
                    a, b, c = pop[rng.choice(idxs, 3, replace=False)]
                    mutant = np.clip(a + F * (b - c), prob.bounds[0], prob.bounds[1])
                    cross_points = rng.random(prob.dim) < CR
                    if not np.any(cross_points):
                        cross_points[rng.integers(prob.dim)] = True
                    trial = np.where(cross_points, mutant, pop[i])
                    f_trial = prob(trial)
                    if f_trial <= fits[i]:
                        pop[i], fits[i] = trial, f_trial
        else:
            curr = _random_sol(prob, rng)
            curr_fit = prob(curr)
            tabu_list = []
            tabu_tenure = 15
            while True:
                best_cand, best_cand_fit, best_move = None, np.inf, None
                for _ in range(20):
                    i, j = sorted(rng.choice(prob.dim, size=2, replace=False))
                    cand = curr.copy()
                    if "TSP" in prob.name:
                        cand[i:j+1] = cand[i:j+1][::-1]
                    else:
                        cand[i], cand[j] = cand[j], cand[i]
                    f = prob(cand)
                    is_tabu = (i, j) in tabu_list
                    if (not is_tabu or f < prob.best_val) and f < best_cand_fit:
                        best_cand, best_cand_fit, best_move = cand, f, (i, j)
                if best_cand is not None:
                    curr, curr_fit = best_cand, best_cand_fit
                    tabu_list.append(best_move)
                    if len(tabu_list) > tabu_tenure:
                        tabu_list.pop(0)
    except BudgetExceeded:
        return prob.best_val


ALGO_REGISTRY = {
    "RandomSearch": run_random_search,
    "HillClimbing": run_hill_climbing,
    "SimulatedAnnealing": run_simulated_annealing,
    "GeneticAlgorithm": run_genetic_algorithm,
    "DE_or_Tabu": run_adaptive_specialist
}