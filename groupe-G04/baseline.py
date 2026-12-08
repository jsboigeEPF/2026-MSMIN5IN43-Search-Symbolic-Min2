"""Comparaison avec une approche simple : la génération aléatoire.

Deux générateurs naïfs, sans solveur, produisent le même nombre d'entrées
par format :
- « aléatoire pur » : caractères tirés au hasard dans l'alphabet du format ;
- « aléatoire structuré » : on respecte la forme générale (AA-123-AA,
  a.b.c.d, 15 chiffres, x@y.z), mais chaque morceau est tiré au hasard.

Les entrées sont jugées exactement comme celles de Z3 (même oracle, mêmes
cibles), puis on compare avec les résultats de main.py (resultats/).
Usage : python baseline.py   (quelques secondes)
"""
import csv
import random
import string
import time
from pathlib import Path

from src.specs import plaque, ipv4, nir, courriel
from src.cibles import CIBLES
from src.harness import confronter

N = 150          # entrées par format et par générateur (comparable à Z3)
GRAINE = 42      # graine fixe : résultats reproductibles
MAJ, CHIF = string.ascii_uppercase, string.digits
ALNUM = string.ascii_letters + string.digits


def hasard(alphabet, lmin, lmax):
    return ''.join(random.choice(alphabet) for _ in range(random.randint(lmin, lmax)))


ALEATOIRE_PUR = {
    'plaque': lambda: hasard(MAJ + CHIF + '-', 7, 11),
    'ipv4': lambda: hasard(CHIF + '.', 7, 15),
    'nir': lambda: hasard(CHIF, 13, 16),
    'email': lambda: hasard(ALNUM + '.@_%+-', 5, 25),
}


def octet():
    n = str(random.randint(0, 999))
    return n.zfill(random.randint(1, 3))          # parfois un zéro en tête


ALEATOIRE_STRUCTURE = {
    'plaque': lambda: f'{hasard(MAJ, 2, 2)}-{hasard(CHIF, 3, 3)}-{hasard(MAJ, 2, 2)}',
    'ipv4': lambda: '.'.join(octet() for _ in range(4)),
    'nir': lambda: random.choice('123') + hasard(CHIF, 14, 14),
    'email': lambda: (hasard(ALNUM + '._%+-', 1, 10) + '@' + hasard(ALNUM + '-', 1, 8)
                      + '.' + hasard(string.ascii_letters, 1, 4)),
}

SPECS = [plaque, ipv4, nir, courriel]


def resultats_z3():
    """Lit les résultats de main.py : entrées et divergences par format."""
    entrees, divergences, cibles = {}, {}, {}
    resume = Path('resultats/resume.md')
    if resume.exists():
        for ligne in resume.read_text(encoding='utf-8').splitlines():
            cases = [c.strip() for c in ligne.strip('|').split('|')]
            if len(cases) == 3 and cases[1].isdigit():
                entrees[cases[0]] = int(cases[1])
    csv_z3 = Path('resultats/divergences.csv')
    if csv_z3.exists():
        with open(csv_z3, encoding='utf-8') as f:
            for d in csv.DictReader(f):
                divergences[d['format']] = divergences.get(d['format'], 0) + 1
                cibles.setdefault(d['format'], set()).add(d['cible'])
    return entrees, divergences, cibles


def evaluer(module, generateur):
    entrees = list(dict.fromkeys(generateur() for _ in range(N)))   # sans doublons
    t0 = time.perf_counter()
    valides = sum(module.est_valide(e) for e in entrees)
    divergences = confronter(module, entrees, CIBLES[module.NOM])
    duree = time.perf_counter() - t0
    return len(entrees), valides, len(divergences), len({d['cible'] for d in divergences}), duree


def main():
    random.seed(GRAINE)
    z3_entrees, z3_div, z3_cibles = resultats_z3()
    lignes = ['| Format | Méthode | Entrées | Valides | Divergences | Cibles prises en défaut |',
              '|---|---|---|---|---|---|']
    for module in SPECS:
        nom, total = module.NOM, len(CIBLES[module.NOM])
        for methode, gens in [('aléatoire pur', ALEATOIRE_PUR), ('aléatoire structuré', ALEATOIRE_STRUCTURE)]:
            n, v, d, c, t = evaluer(module, gens[nom])
            lignes.append(f'| {nom} | {methode} | {n} | {v} | {d} | {c}/{total} |')
            print(f'{nom:7} {methode:20} {n:4} entrées  {v:3} valides  {d:4} divergences  '
                  f'{c}/{total} cibles  ({t:.1f} s)')
        if nom in z3_entrees:
            lignes.append(f'| {nom} | **Z3 (main.py)** | {z3_entrees[nom]} | – | '
                          f'{z3_div.get(nom, 0)} | {len(z3_cibles.get(nom, ()))}/{total} |')
    Path('resultats').mkdir(exist_ok=True)
    Path('resultats/baseline.md').write_text(
        '# Comparaison avec une approche aléatoire\n\n' + '\n'.join(lignes) + '\n', encoding='utf-8')
    print('\nTableau écrit dans resultats/baseline.md')


if __name__ == '__main__':
    main()