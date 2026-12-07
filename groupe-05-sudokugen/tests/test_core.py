from src.generator import generate, full_grid
from src.sat_solver import SAT, valid_solution, clauses
from src.difficulty import search, rate
from verify import verify
import random


def test_cnf(): assert len(clauses()) == 11988


def test_full_and_empty():
    s = full_grid(random.Random(2))
    assert valid_solution(s)
    with SAT(s) as sat:
        assert sat.unique(s)
        assert not sat.unique([0] * 81)


def test_generated():
    x = generate(2, 'easy', True)
    assert x['unique'] and verify(x)


def test_search():
    s = full_grid(random.Random(4))
    p = s.copy()
    p[0] = 0
    assert search(p)[0] == [s]
    assert rate(p)['level'] == 'easy'
    p = s.copy()
    p[0] = p[1]
    assert search(p)[0] == []
