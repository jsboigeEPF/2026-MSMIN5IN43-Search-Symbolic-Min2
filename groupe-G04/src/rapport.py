

import csv

from collections import Counter
from pathlib import Path

def ecrire_csv(divergences, chemin = 'resultats/divergences.csv'):
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    champs = ['format', 'cible', 'type', 'entree', 'attendu', 'obtenu']
    with open(chemin, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        for d in divergences:
            w.writerow({**d, 'entree': repr(d['entree'])})


def ecrire_resume(divergences, stats, chemin='resultats/resume.md'):
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    compte = Counter((d['format'], d['cible'], d['type']) for d in divergences)
    lignes = ['# Résumé des divergences', '',
              '| Format | Entrées | Génération (s) |', '|---|---|---|']
    lignes += [f'| {f} | {n} | {t:.2f} |' for f, (n, t) in stats.items()]
    lignes += ['', '| Format | Cible | Type | Nombre |', '|---|---|---|---|']
    lignes += [f'| {f} | {c} | {t} | {n} |' for (f, c, t), n in sorted(compte.items())]
    Path(chemin).write_text('\n'.join(lignes), encoding='utf-8')

