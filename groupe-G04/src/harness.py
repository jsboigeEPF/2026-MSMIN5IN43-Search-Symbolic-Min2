

from functools import lru_cache

def confronter(module, entrees, cibles):
    oracle = lru_cache(maxsize = None)(module.est_valide)
    divergences = []
    for entree in entrees:
        attendu = oracle(entree)
        for nom, cible in cibles.items():
            obtenu = cible(entree)
            if obtenu != attendu:
                divergences.append({
                    'format': module.NOM, 'cible': nom, 'entree': entree,
                    'attendu': attendu, 'obtenu': obtenu,
                    'type': 'faux positif' if obtenu else 'faux negatif',
                })

    return divergences