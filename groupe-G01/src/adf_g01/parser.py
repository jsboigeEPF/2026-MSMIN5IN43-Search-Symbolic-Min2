"""Lecture et écriture du format ADF textuel (k++ADF / DIAMOND / Tweety).

Exemple ::

    % commentaire
    s(a). s(b). s(c).
    ac(a, c(v)).
    ac(b, neg(a)).
    ac(c, and(a, neg(b))).

Connecteurs : ``c(v)``, ``c(f)``, ``neg/1``, ``and/2+``, ``or/2+``,
``imp/2``, ``iff/2``, ``xor/2``. Les identifiants sont des suites de
caractères alphanumériques, ``_`` ou ``-``.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple, Union

from .adf import ADF
from .formula import BOTTOM, TOP, And, Formula, Iff, Imp, Not, Or, Var, Xor


class ADFParseError(ValueError):
    """Erreur de syntaxe ou de cohérence dans un fichier ADF."""


_TOKEN = re.compile(r"\s*(?:(?P<id>[A-Za-z0-9_\-]+)|(?P<sym>[(),.]))")


def _tokenize(text: str) -> List[Tuple[str, str, int]]:
    # Les commentaires commencent par % (style Prolog/ASP) ou # .
    lines = [re.split(r"[%#]", line, maxsplit=1)[0] for line in text.splitlines()]
    clean = "\n".join(lines)
    tokens, pos = [], 0
    while pos < len(clean):
        if clean[pos:].strip() == "":
            break
        m = _TOKEN.match(clean, pos)
        if not m:
            line = clean.count("\n", 0, pos) + 1
            raise ADFParseError(f"caractère inattendu {clean[pos:].strip()[:1]!r} ligne {line}")
        kind = "id" if m.group("id") else "sym"
        tokens.append((kind, m.group(kind), clean.count("\n", 0, m.start(kind)) + 1))
        pos = m.end()
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self, expected=None):
        tok = self.peek()
        if tok is None:
            raise ADFParseError(f"fin de fichier inattendue (attendu {expected!r})")
        if expected is not None and tok[1] != expected:
            raise ADFParseError(f"attendu {expected!r}, trouvé {tok[1]!r} ligne {tok[2]}")
        self.i += 1
        return tok

    def identifier(self) -> str:
        tok = self.take()
        if tok[0] != "id":
            raise ADFParseError(f"identifiant attendu, trouvé {tok[1]!r} ligne {tok[2]}")
        return tok[1]

    def formula(self) -> Formula:
        name = self.identifier()
        nxt = self.peek()
        if nxt is None or nxt[1] != "(":
            return Var(name)
        self.take("(")
        if name == "c":
            v = self.identifier()
            self.take(")")
            if v == "v":
                return TOP
            if v == "f":
                return BOTTOM
            raise ADFParseError(f"constante inconnue c({v})")
        args = [self.formula()]
        while self.peek() and self.peek()[1] == ",":
            self.take(",")
            args.append(self.formula())
        self.take(")")
        arity = {"neg": (1, 1), "and": (2, None), "or": (2, None),
                 "imp": (2, 2), "iff": (2, 2), "xor": (2, 2)}
        if name not in arity:
            raise ADFParseError(f"connecteur inconnu {name!r}")
        lo, hi = arity[name]
        if len(args) < lo or (hi is not None and len(args) > hi):
            raise ADFParseError(f"{name} attend {lo}{'' if hi == lo else '+'} opérande(s), reçu {len(args)}")
        if name == "neg":
            return Not(args[0])
        if name == "and":
            return And(tuple(args))
        if name == "or":
            return Or(tuple(args))
        if name == "imp":
            return Imp(*args)
        if name == "iff":
            return Iff(*args)
        return Xor(*args)


def parse_adf(text: str) -> ADF:
    """Construit un :class:`ADF` depuis le texte au format k++ADF."""
    p = _Parser(_tokenize(text))
    statements: List[str] = []
    conditions = {}
    while p.peek() is not None:
        kind = p.identifier()
        p.take("(")
        if kind == "s":
            name = p.identifier()
            if name in statements:
                raise ADFParseError(f"argument {name!r} déclaré deux fois")
            statements.append(name)
        elif kind == "ac":
            name = p.identifier()
            p.take(",")
            if name in conditions:
                raise ADFParseError(f"condition d'acceptation de {name!r} donnée deux fois")
            conditions[name] = p.formula()
        else:
            raise ADFParseError(f"instruction inconnue {kind!r} (attendu s ou ac)")
        p.take(")")
        p.take(".")
    missing = [s for s in statements if s not in conditions]
    if missing:
        raise ADFParseError(f"arguments sans condition d'acceptation : {missing}")
    extra = [s for s in conditions if s not in statements]
    if extra:
        raise ADFParseError(f"conditions pour des arguments non déclarés : {extra}")
    for s, ac in conditions.items():
        unknown = ac.variables() - set(statements)
        if unknown:
            raise ADFParseError(f"ac({s}) mentionne des arguments inconnus : {sorted(unknown)}")
    return ADF(statements, conditions)


def read_adf(path: Union[str, Path]) -> ADF:
    return parse_adf(Path(path).read_text(encoding="utf-8"))


def write_adf(adf: ADF) -> str:
    """Sérialise un ADF au format k++ADF (relisible par Tweety)."""
    lines = [f"s({a})." for a in adf.arguments]
    lines += [f"ac({a},{adf.condition(a).to_kpp()})." for a in adf.arguments]
    return "\n".join(lines) + "\n"
