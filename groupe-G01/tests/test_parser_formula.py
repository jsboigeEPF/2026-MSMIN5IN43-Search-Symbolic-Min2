import pytest

from adf_g01 import ADF, And, Not, Or, Var, parse_adf, write_adf
from adf_g01.formula import BOTTOM, TOP, Iff, Imp, Xor, simplify
from adf_g01.generators import EXAMPLES, random_adf
from adf_g01.parser import ADFParseError


def test_parse_simple():
    adf = parse_adf("s(a). s(b).\n% commentaire\nac(a, c(v)).\nac(b, neg(a)).")
    assert adf.arguments == ["a", "b"]
    assert adf.condition("a") == TOP
    assert adf.condition("b") == Not(Var("a"))
    assert adf.parents["b"] == ("a",)
    assert adf.links == [("a", "b")]


def test_parse_all_connectives():
    adf = parse_adf("s(a). s(b). s(c).\nac(a,c(f)).\nac(b,imp(a,iff(a,c))).\n"
                    "ac(c,xor(or(a,b,c),and(a,neg(b)))).")
    assert adf.condition("a") == BOTTOM
    assert isinstance(adf.condition("b"), Imp)
    assert isinstance(adf.condition("c"), Xor)
    assert set(adf.parents["c"]) == {"a", "b", "c"}


@pytest.mark.parametrize("text, msg", [
    ("s(a).", "sans condition"),
    ("s(a). ac(a,b).", "inconnus"),
    ("s(a). s(a). ac(a,c(v)).", "deux fois"),
    ("s(a). ac(a,foo(a)).", "connecteur inconnu"),
    ("s(a). ac(a,neg(a,a)).", "neg attend"),
    ("s(a). ac(a,c(v))", "fin de fichier"),
    ("s(a). ac(a,c(x)).", "constante inconnue"),
    ("s(a); ac(a,c(v)).", "caractère inattendu"),
    ("t(a).", "instruction inconnue"),
])
def test_parse_errors(text, msg):
    with pytest.raises(ADFParseError, match=msg):
        parse_adf(text)


@pytest.mark.parametrize("seed", range(20))
def test_roundtrip_random(seed):
    adf = random_adf(6, 3, seed=seed)
    again = parse_adf(write_adf(adf))
    assert again.arguments == adf.arguments
    # même table de vérité pour chaque condition (l'écriture binarise and/or)
    import itertools
    for a in adf.arguments:
        vs = sorted(adf.condition(a).variables())
        for bits in itertools.product([False, True], repeat=len(vs)):
            w = dict(zip(vs, bits))
            assert adf.condition(a).evaluate(w) == again.condition(a).evaluate(w)


@pytest.mark.parametrize("name", sorted(EXAMPLES))
def test_examples_parse(name):
    assert len(parse_adf(EXAMPLES[name])) >= 2


def test_simplify_constants():
    a, b = Var("a"), Var("b")
    assert simplify(And((a, b)), {"a": False}) == BOTTOM
    assert simplify(Or((a, b)), {"a": True}) == TOP
    assert simplify(And((a, b)), {"a": True}) == b
    assert simplify(Imp(a, b), {"a": False}) == TOP
    assert simplify(Iff(a, b), {"a": True}) == b
    assert simplify(Xor(a, b), {"a": True}) == Not(b)
    assert simplify(Not(Not(a)), {}) == a


def test_from_af():
    adf = ADF.from_af(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "c")])
    assert adf.condition("a") == TOP
    assert adf.condition("b") == Not(Var("a"))
    assert set(adf.parents["c"]) == {"b", "c"}
    with pytest.raises(ValueError):
        ADF.from_af(["a"], [("a", "z")])


def test_link_types():
    from adf_g01.adf import link_types
    lt = link_types(parse_adf(EXAMPLES["xor"]))
    assert lt[("a", "c")] == "dépendant" and lt[("a", "b")] == "attaque"
    assert link_types(parse_adf(EXAMPLES["support"]))[("a", "b")] == "support"
    assert link_types(parse_adf("s(a). s(b). ac(a,c(v)). ac(b,or(a,neg(a)))."))[("a", "b")] == "redondant"
