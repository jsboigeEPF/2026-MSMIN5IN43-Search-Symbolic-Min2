import argparse, json
from src.difficulty import search
from src.sat_solver import valid_solution

def verify(item):
    p, s = item['puzzle'], item['solution']
    found, _ = search(p, 2)

    return valid_solution(s) and all(not d or d == s[i] for i, d in enumerate(p)) and len(found) == 1 and found[
        0] == s and (not item.get('symmetry') or all(bool(p[i]) == bool(p[80 - i]) for i in range(81)))


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('file')
    args = a.parse_args()
    obj = json.load(open(args.file))
    items = obj if isinstance(obj, list) else [obj]
    bad = [i for i, x in enumerate(items) if not verify(x)]
    print(f'{len(items) - len(bad)}/{len(items)} valides et uniques; échecs: {bad}')

    raise SystemExit(bool(bad))
