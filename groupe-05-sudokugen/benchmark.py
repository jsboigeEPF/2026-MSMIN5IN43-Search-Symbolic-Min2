import argparse, csv, json
from pathlib import Path
from src.generator import generate
from verify import verify

def main():
    a = argparse.ArgumentParser()
    a.add_argument('--n', type=int, default=100)
    a.add_argument('--output', default='results')
    args = a.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    items = []

    for i in range(args.n):
        for baseline in (False, True):
            x = generate(i, ('easy', 'medium', 'hard')[i % 3], i % 2 == 0, baseline)
            x['independent_unique'] = verify(x)
            items.append(x)
            rows.append({k: v for k, v in x.items() if k not in ('puzzle', 'solution')})
        if (i + 1) % 10 == 0: print(f'{i + 1}/{args.n}', flush=True)

    with (out / 'benchmark.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    (out / 'grids.json').write_text(json.dumps(items))

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    levels = ['easy', 'medium', 'hard']
    fig, ax = plt.subplots()

    for j, m in enumerate(('sat', 'random')):
        ax.bar([i + (j - .5) * .35 for i in range(3)],
               [sum(r['level'] == l and r['method'] == m for r in rows) for l in levels], .35, label=m)

    ax.set_xticks(range(3), levels)
    ax.set_ylabel('Nombre de grilles')
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / 'difficulty.png', dpi=150)
    plt.close(fig)

    for m in ('sat', 'random'):
        r = [x for x in rows if x['method'] == m]
        print(m, 'uniques', sum(x['independent_unique'] for x in r), '/', len(r), 'niveau atteint',
              sum(x['level'] == x['requested'] for x in r), 'temps moyen', sum(x['seconds'] for x in r) / len(r))


if __name__ == '__main__': main()
