from z3 import String, StringVal, Solver, And, Not, Length, sat

CHIFFRES_ARABES = '٠١٢٣٤٥٦٧٨٩'


def enumerer(s, formule, n, timeout_ms=5000, solveur=None):
    """Jusqu'à n modèles distincts de la formule."""
    solveur = solveur or Solver()
    solveur.set('timeout', timeout_ms)
    solveur.add(formule)
    resultats = []
    while len(resultats) < n and solveur.check() == sat:
        valeur = solveur.model().eval(s, model_completion=True).as_string()
        resultats.append(valeur)
        solveur.add(s != StringVal(valeur))  # clause de blocage
    return resultats


def borne(module, s):
    """Limite de longueur facultative pendant la génération (BORNE_GENERATION)."""
    b = getattr(module, 'BORNE_GENERATION', None)
    return [Length(s) <= b] if b else []


def delai(module, timeout_ms):
    """Délai propre au module s'il en définit un (TIMEOUT_GENERATION)."""
    return getattr(module, 'TIMEOUT_GENERATION', timeout_ms)


def generer_valides(module, n=30, timeout_ms=5000):
    s = String('s')
    formule = And(module.spec(s), *borne(module, s))
    return enumerer(s, formule, n, delai(module, timeout_ms))


def generer_quasi_valides(module, n_par_regle=10, timeout_ms=5000):
    s = String('s')
    regles = module.contraintes(s)
    resultats = []
    for nom, regle in regles.items():
        if nom == 'format':
            continue
        autres = [c for k, c in regles.items() if k != nom]
        # Pas de borne quand on viole une règle de longueur
        bornes = [] if nom.startswith('longueur') else borne(module, s)
        formule = And(*autres, Not(regle), *bornes)
        resultats += enumerer(s, formule, n_par_regle, delai(module, timeout_ms))
    return resultats


def muter(chaine):
    mutants = [chaine + '\n', ' ' + chaine, chaine + ' ', chaine.lower(),
               chaine[:-1], chaine[1:], chaine + chaine[-1:],
               chaine.translate(str.maketrans('0123456789', CHIFFRES_ARABES))]
    if '.' in chaine:
        mutants.append(chaine.replace('.', '..', 1))
    if '@' in chaine:
        mutants += [chaine.replace('@', '@@', 1), '.' + chaine]
    return [m for m in mutants if m and m != chaine]


def generer_entrees(module, n_valides=30, n_par_regle=10, n_a_muter=10):
    valides = generer_valides(module, n_valides)
    quasi = generer_quasi_valides(module, n_par_regle)
    mutants = [m for v in valides[:n_a_muter] for m in muter(v)]
    return list(dict.fromkeys(valides + quasi + mutants))  # sans doublons