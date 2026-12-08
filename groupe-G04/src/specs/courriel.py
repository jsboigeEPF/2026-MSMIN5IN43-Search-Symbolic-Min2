"""Adresse email, RFC 5321 simplifiée."""
from z3 import (String, StringVal, Re, Range, Union, Concat, Plus, Star, InRe,
                Length, IndexOf, PrefixOf, Contains, Not, And, Solver, sat)

NOM = 'email'
BORNE_GENERATION = 30
TIMEOUT_GENERATION = 30000   # Z3 ralentit si d'autres specs ont été résolues avant

def contraintes(s):
    lettre = Union(Range('a', 'z'), Range('A', 'Z'))
    alnum = Union(lettre, Range('0', '9'))
    car_local = Union(alnum, Re('.'), Re('_'), Re('%'), Re('+'), Re('-'))
 #   label = Union(alnum, Concat(alnum, Star(Union(alnum, Re('-'))), alnum))
    label = Concat(alnum, Star(Concat(Star(Re('-')), alnum)))
    extension = Concat(lettre, Plus(lettre))
    fmt = Concat(Plus(car_local), Re('@'),
                 Plus(Concat(label, Re('.'))), extension)
    return {
        'format': InRe(s, fmt),
        'longueur_totale': Length(s) <= 254,
        'longueur_locale': IndexOf(s, StringVal('@'), 0) <= 64,
        'pas_point_debut': Not(PrefixOf(StringVal('.'), s)),
        'pas_point_avant_arobase': Not(Contains(s, StringVal('.@'))),
        'pas_double_point': Not(Contains(s, StringVal('..'))),
    }


def spec(s):
    return And(list(contraintes(s).values()))


def est_valide(chaine):
    s = String('s')
    solveur = Solver()
    solveur.add(s == StringVal(chaine), spec(s))
    return solveur.check() == sat