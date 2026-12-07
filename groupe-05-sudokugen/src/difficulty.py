from .sat_solver import UNITS, DIGITS, validate

PEERS = [set().union(*(set(u) for u in UNITS if i in u)) - {i} for i in range(81)]


def candidates(p, i): return DIGITS - {p[j] for j in PEERS[i]}


def search(p, limit=2):
    validate(p)
    p = list(p)
    found = []
    nodes = 0
    if any(p[i] and p[i] in {p[j] for j in PEERS[i]} for i in range(81)): return found, nodes

    def visit():
        nonlocal nodes
        nodes += 1
        if len(found) >= limit: return
        empty = [i for i, d in enumerate(p) if not d]
        if not empty: found.append(p.copy()); return
        opts = [(candidates(p, i), i) for i in empty]
        c, i = min(opts, key=lambda x: len(x[0]))

        for d in sorted(c):
            p[i] = d
            visit()
            p[i] = 0
            if len(found) >= limit: break

    visit()
    return found, nodes


def rate(p):
    p = list(p)
    naked = hidden = 0
    while 0 in p:
        opts = {i: candidates(p, i) for i, d in enumerate(p) if not d}
        if any(not c for c in opts.values()): break
        single = next(((i, next(iter(c))) for i, c in opts.items() if len(c) == 1), None)
        if single:
            i, d = single
            p[i] = d
            naked += 1
            continue
        hit = None

        for u in UNITS:
            for d in sorted(DIGITS - {p[i] for i in u}):
                cells = [i for i in u if d in opts.get(i, ())]
                if len(cells) == 1: hit = (cells[0], d); break
            if hit: break
        if not hit: break
        i, d = hit
        p[i] = d
        hidden += 1
    nodes = 0

    if 0 in p:
        solutions, nodes = search(p, 1)
        level = 'hard' if solutions else 'invalid'
    else:
        level = 'medium' if hidden else 'easy'

    return {'level': level, 'naked': naked, 'hidden': hidden, 'nodes': nodes}
