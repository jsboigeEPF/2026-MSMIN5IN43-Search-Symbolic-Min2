

import  time
from src.specs import plaque, ipv4, courriel, nir
from src.generateur import generer_entrees
from src.cibles import CIBLES
from src.harness import confronter
from src.rapport import ecrire_csv, ecrire_resume
from src.mesures import comparer_solveurs



SPECS = [plaque, ipv4, courriel, nir]


def main():
    toutes, stats = [], {}
    for module in SPECS:
        t0 = time.perf_counter()
        entrees = generer_entrees(module)
        duree = time.perf_counter() - t0
        divergences = confronter(module, entrees, CIBLES[module.NOM])
        stats[module.NOM] = (len(entrees), duree)
        toutes += divergences
        print(f'{module.NOM:8} {len(entrees):4} entrées '
              f'{len(divergences):4} divergences {duree:6.2f} s')

    ecrire_csv(toutes)
    ecrire_resume(toutes, stats)

    print('\nComparaison des solveurs :')
    for module in SPECS:
        for nom, (n, t) in comparer_solveurs(module).items():
            print(f'  {module.NOM:8} {nom:22} {n:3} modèles en {t:6.2f} s')


if __name__ == '__main__':
    main()