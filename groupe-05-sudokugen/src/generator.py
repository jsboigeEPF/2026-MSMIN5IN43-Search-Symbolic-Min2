import random, time
from .sat_solver import SAT
from .difficulty import rate

LEVELS = {'easy': 40, 'medium': 32, 'hard': 25}

def full_grid(rng):
    def order():
        bands = rng.sample(range(3), 3)
        return [3 * b + i for b in bands for i in rng.sample(range(3), 3)]

    rows, cols = order(), order();
    digits = rng.sample(range(1, 10), 9)
    return [digits[(3 * r + r // 3 + c) % 9] for r in rows for c in cols]


def groups(rng, symmetry):
    g = [[i, 80 - i] if i != 40 else [i] for i in range(41)] if symmetry else [[i] for i in range(81)]
    rng.shuffle(g)
    return g


def generate(seed=0, level='medium', symmetry=False, baseline=False, attempts=8):
    rng = random.Random(seed)
    start = time.perf_counter()
    best = None
    target = LEVELS[level]
    rank = {'easy': 0, 'medium': 1, 'hard': 2, 'invalid': 3}

    for _ in range(1 if baseline else attempts):
        s = full_grid(rng)
        p = s.copy()
        checks = 0
        accepted = 0

        with SAT(s) as sat:
            backend = sat.backend
            for g in groups(rng, symmetry):
                if sum(bool(d) for d in p) - len(g) < target: continue
                for i in g: p[i] = 0
                if baseline or sat.unique(p):
                    accepted += 1
                else:
                    for i in g: p[i] = s[i]
                if not baseline: checks += 1
                if sum(bool(d) for d in p) == target: break
            unique = sat.unique(p)
        rating = rate(p)
        item = dict(puzzle=p, solution=s, unique=unique, backend=backend, seed=seed, requested=level, symmetry=symmetry,
                    method='random' if baseline else 'sat', checks=checks, accepted=accepted,
                    clues=sum(bool(d) for d in p), **rating)
        score = (abs(rank[rating['level']] - rank[level]), abs(item['clues'] - target))

        if best is None or score < best[0]: best = (score, item)
        if score[0] == 0 or baseline: break

    result = best[1]
    result['seconds'] = time.perf_counter() - start

    return result
