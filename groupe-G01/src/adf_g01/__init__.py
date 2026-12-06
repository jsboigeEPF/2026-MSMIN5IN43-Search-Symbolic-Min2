"""adf_g01 — Abstract Dialectical Frameworks : sémantiques, vérification, comparaison à Dung.

Projet F1 du cours MSMIN5IN43 (EPF, Min2), groupe G01.
"""
from .adf import ADF, Interpretation
from .formula import BOTTOM, TOP, And, Iff, Imp, Not, Or, Var, Xor, conj, disj
from .parser import ADFParseError, parse_adf, read_adf, write_adf
from .semantics import SEMANTICS, Stats, compute, gamma, grounded

__all__ = [
    "ADF", "Interpretation", "TOP", "BOTTOM", "Var", "Not", "And", "Or", "Imp", "Iff",
    "Xor", "conj", "disj", "parse_adf", "read_adf", "write_adf", "ADFParseError",
    "compute", "gamma", "grounded", "SEMANTICS", "Stats",
]
__version__ = "1.0.0"
