"""Tests du projet D4 : verificateurs, generateurs, coherence ASP / CP-SAT."""
import pytest

import d4_asp_vs_cpsat as d4

PROJECTS = [(1, 10, 20), (2, 10, 30), (3, 10, 40)]  # (id, cout, valeur)
COURSES = [1, 2, 3]
CONFLITS_EXAMENS = [(1, 2), (2, 3)]


# ---------- Verificateurs : cas construits a la main ----------
def test_verify_projects_solution_valide():
    assert d4.verify_projects([1, 2], PROJECTS, 20, []) == (0, 50)


def test_verify_projects_depassement_budget():
    violations, _ = d4.verify_projects([1, 2, 3], PROJECTS, 20, [])
    assert violations == 1


def test_verify_projects_conflit():
    violations, valeur = d4.verify_projects([1, 2], PROJECTS, 100, [(1, 2)])
    assert violations == 1 and valeur == 50


def test_verify_projects_cumul_des_violations():
    violations, _ = d4.verify_projects([1, 2, 3], PROJECTS, 20, [(1, 2), (2, 3)])
    assert violations == 3  # budget + 2 conflits


def test_verify_exams_solution_valide():
    assert d4.verify_exams({1: 1, 2: 2, 3: 1}, COURSES, CONFLITS_EXAMENS) == (0, 2)


def test_verify_exams_conflit_de_creneau():
    violations, nb = d4.verify_exams({1: 1, 2: 1, 3: 2}, COURSES, CONFLITS_EXAMENS)
    assert violations == 1 and nb == 2


def test_verify_exams_cours_non_place():
    violations, _ = d4.verify_exams({1: 1, 2: 2}, COURSES, CONFLITS_EXAMENS)
    assert violations == 1


# ---------- Generateurs : reproductibilite ----------
def test_generateurs_reproductibles():
    assert d4.gen_projects(15, seed=1) == d4.gen_projects(15, seed=1)
    assert d4.gen_exams(15, seed=1) == d4.gen_exams(15, seed=1)


def test_generateurs_graines_differentes():
    assert d4.gen_projects(15, seed=1) != d4.gen_projects(15, seed=2)


# ---------- Solveurs : coherence sur de petites instances ----------
@pytest.mark.parametrize("n", [15, 30])
def test_projets_glouton_asp_cpsat(n):
    projects, budget, conflicts = d4.gen_projects(n)
    g = d4.greedy_projects(projects, budget, conflicts)
    a, opt_a = d4.asp_projects(projects, budget, conflicts)
    c, opt_c = d4.cpsat_projects(projects, budget, conflicts)
    vg, sg = d4.verify_projects(g, projects, budget, conflicts)
    va, sa = d4.verify_projects(a, projects, budget, conflicts)
    vc, sc = d4.verify_projects(c, projects, budget, conflicts)
    assert vg == va == vc == 0
    assert opt_a and opt_c
    assert sa == sc          # meme optimum
    assert sg <= sc          # le glouton ne bat jamais l'optimum


@pytest.mark.parametrize("n", [15, 25, 40])
def test_examens_glouton_asp_cpsat(n):
    courses, conflicts = d4.gen_exams(n)
    g = d4.greedy_exams(courses, conflicts)
    vg, sg = d4.verify_exams(g, courses, conflicts)
    a, opt_a = d4.asp_exams(courses, conflicts, sg)
    c, opt_c = d4.cpsat_exams(courses, conflicts, sg)
    va, sa = d4.verify_exams(a, courses, conflicts)
    vc, sc = d4.verify_exams(c, courses, conflicts)
    assert vg == va == vc == 0
    assert opt_a and opt_c
    assert sa == sc          # meme nombre minimal de creneaux
    assert sc <= sg          # jamais pire que le glouton