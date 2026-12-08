import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import pearsonr

def walk_continuous(dim, bounds, n_steps, step_size=0.05, rng=None):
    rng = rng or np.random.default_rng()
    low, high = bounds
    sigma = (high - low) * step_size
    walk = np.zeros((n_steps, dim))
    walk[0] = rng.uniform(low, high, size=dim)
    for t in range(1, n_steps):
        cand = walk[t - 1] + rng.normal(0, sigma, size=dim)
        cand = np.where(cand < low, 2 * low - cand, cand)
        cand = np.where(cand > high, 2 * high - cand, cand)
        walk[t] = np.clip(cand, low, high)
    return walk

def walk_perms(size, n_steps, move="swap", rng=None):
    rng = rng or np.random.default_rng()
    walk = np.zeros((n_steps, size), dtype=int)
    walk[0] = rng.permutation(size)
    for t in range(1, n_steps):
        curr = walk[t - 1].copy()
        i, j = sorted(rng.choice(size, size=2, replace=False))
        if move == "swap":
            curr[i], curr[j] = curr[j], curr[i]
        else:
            curr[i:j+1] = curr[i:j+1][::-1]
        walk[t] = curr
    return walk

def calc_autocorrelation(fit_walk):
    if np.std(fit_walk) < 1e-12:
        return 1.0, 999.0
    r1, _ = pearsonr(fit_walk[:-1], fit_walk[1:])
    r1 = float(np.clip(r1, -0.9999, 0.9999))
    c_len = 0.0 if abs(r1) <= 1e-6 else float(-1.0 / np.log(abs(r1)))
    return r1, c_len

def calc_dispersion(points, fitness, top_pct=0.10, metric="euclidean"):
    n_best = max(2, int(len(points) * top_pct))
    dist_all = np.mean(pdist(points, metric=metric))
    if dist_all < 1e-12:
        return 0.0
    best_idx = np.argsort(fitness)[:n_best]
    dist_best = np.mean(pdist(points[best_idx], metric=metric))
    return float(dist_best / dist_all)

def calc_info_content(fit_walk, eps_ratio=0.01):
    diffs = np.diff(fit_walk)
    eps = eps_ratio * np.std(fit_walk) if np.std(fit_walk) > 1e-12 else 1e-12
    codes = np.zeros_like(diffs, dtype=int)
    codes[diffs < -eps] = -1
    codes[diffs > eps] = 1
    neutrality = float(np.mean(codes == 0))
    changes = [(codes[i], codes[i+1]) for i in range(len(codes)-1) if codes[i] != codes[i+1]]
    if not changes:
        return 0.0, neutrality
    _, counts = np.unique(changes, axis=0, return_counts=True)
    probs = counts / counts.sum()
    entropy = -np.sum(probs * np.log(probs) / np.log(6.0))
    return float(entropy), neutrality

def calc_fdc(points, fitness, optimum, metric="euclidean"):
    if optimum is None:
        return np.nan
    dists = np.linalg.norm(points - optimum, axis=1) if metric == "euclidean" else np.mean(points != optimum, axis=1)
    if np.std(fitness) < 1e-12 or np.std(dists) < 1e-12:
        fdc = 0.0
    else:
        fdc = float(np.corrcoef(fitness, dists)[0, 1])
        if np.isnan(fdc):
            fdc = 0.0
    return fdc

def analyze_problem(prob, n_samples=1500, n_walk=800, seed=42):
    rng = np.random.default_rng(seed)
    if prob.mode == "continuous":
        low, high = prob.bounds
        pts = rng.uniform(low, high, size=(n_samples, prob.dim))
        wlk = walk_continuous(prob.dim, prob.bounds, n_walk, 0.05, rng)
        metric = "euclidean"
    else:
        pts = np.array([rng.permutation(prob.dim) for _ in range(n_samples)])
        move = "2opt" if "TSP" in prob.name else "swap"
        wlk = walk_perms(prob.dim, n_walk, move, rng)
        metric = "hamming"

    fit_pts = np.array([prob.raw_func(x) for x in pts])
    fit_wlk = np.array([prob.raw_func(x) for x in wlk])

    r1, c_len = calc_autocorrelation(fit_wlk)
    disp = calc_dispersion(pts, fit_pts, metric=metric)
    info, neut = calc_info_content(fit_wlk)
    fdc = calc_fdc(pts, fit_pts, prob.optimum, metric=metric)

    return {
        "Problem": prob.name,
        "Mode": prob.mode,
        "r1": round(r1, 4),
        "Dispersion": round(disp, 4),
        "InfoContent": round(info, 4),
        "Neutrality": round(neut, 4),
        "FDC": round(fdc, 4) if not np.isnan(fdc) else np.nan
    }