"""T3 tests. No LLM server is needed; mocked objects are explicitly labelled."""

import json
import re
from dataclasses import replace
from itertools import product
from unittest.mock import Mock

import jsonschema
import pytest
import z3

from src.contracts import GenerationMethod, GenerationResult, TaskType
from src.contracts import TestCase as Case
from src.llm import LLMClient
from src.methods import GenerationEngine
from src.tasks.config_task import (
    CONFIG_SCHEMA, build_prompt, load_catalog, load_grammar,
)
from src.validators import z3_validator
from src.validators.z3_validator import (
    CATEGORIES, ROOT, analyze, check_feasibility, check_requirements, validate,
)

CATALOG = load_catalog()
BY_ID = {p["id"]: p for p in CATALOG}
CASES = [Case(**{**row, "task": TaskType(row["task"])}) for row in
         json.loads((ROOT / "data/config_cases.json").read_text(encoding="utf-8"))]
EVALUABLE = [c for c in CASES if c.expected["feasible"] is not None]


def make_case(**requirements):
    requirements = requirements or {"max_budget": 900, "min_ram_gb": 16,
                                    "min_screen_inches": 24}
    return Case("test", TaskType.CONFIG, "Poste complet.",
                {"feasible": True, "requirements": requirements},
                {"requirements": requirements})


def config(laptop="L002", monitor="M002", keyboard="K001", mouse="S001"):
    return json.dumps({"laptop": laptop, "monitor": monitor,
                       "keyboard": keyboard, "mouse": mouse})


REFUSAL = '{"no_solution": true}'


def brute_force(requirements):
    """Reference oracle written in plain Python, without Z3."""
    groups = [[p for p in CATALOG if p["category"] == c] for c in CATEGORIES]
    solutions = []
    for items in product(*groups):
        laptop, monitor = items[0], items[1]
        if (sum(p["price"] for p in items) <= requirements["max_budget"]
                and all(p["stock"] >= 1 for p in items)
                and laptop["ram_gb"] >= requirements.get("min_ram_gb", 0)
                and laptop["storage_gb"] >= requirements.get("min_storage_gb", 0)
                and monitor["screen_inches"] >= requirements.get("min_screen_inches", 0)
                and all(p["connection"] in laptop["ports"] for p in items[1:])):
            solutions.append(tuple(p["id"] for p in items))
    return solutions


def codes(output, case):
    return analyze(output, case)[1]["violations"]


# ---------------------------------------------------------------- valid outputs

def test_valid_configuration():
    result, details = analyze(config(), make_case())
    assert result.valid and result.constraints_valid and result.semantic_score == 1
    assert result.errors == [] and details["solver_status"] == "sat"
    assert details["total_price"] == 830


def test_exact_budget():
    assert validate(config(), make_case(max_budget=830)).valid


def test_budget_exceeded():
    case = make_case(max_budget=829)
    result = validate(config(), case)
    assert result.syntax_valid and not result.valid
    assert codes(config(), case) == ["C3_BUDGET"]


def test_decimal_budget_is_exact():
    assert validate(config(), make_case(max_budget=830.01)).valid
    assert not validate(config(), make_case(max_budget=829.99)).valid


def test_multiple_valid_configurations():
    case = make_case(max_budget=1500)
    for output in (config(), config(mouse="S003"), config(laptop="L006")):
        result = validate(output, case)
        assert result.valid and result.semantic_score == 1


# ---------------------------------------------------------------- one violation each

@pytest.mark.parametrize("output, requirements, code", [
    (config(laptop="L999"), {"max_budget": 2000}, "C1_UNKNOWN_PRODUCT"),
    (config(laptop="M002"), {"max_budget": 2000}, "C2_CATEGORY"),
    (config(laptop="L005"), {"max_budget": 2000}, "C4_STOCK"),
    (config(laptop="L001"), {"max_budget": 2000, "min_ram_gb": 16}, "C5_RAM"),
    (config(), {"max_budget": 2000, "min_storage_gb": 1024}, "C6_STORAGE"),
    (config(), {"max_budget": 2000, "min_screen_inches": 27}, "C7_SCREEN"),
    (config(laptop="L001", monitor="M003"), {"max_budget": 2000}, "C8_CONNECTION"),
], ids=["unknown", "category", "stock", "ram", "storage", "screen", "connection"])
def test_single_violation(output, requirements, code):
    case = make_case(**requirements)
    result = validate(output, case)
    assert result.syntax_valid and result.constraints_valid is False
    assert codes(output, case) == [code]
    assert result.errors[0].startswith(code)


def test_out_of_stock_monitor():
    assert "C4_STOCK" in codes(config(monitor="M004"), make_case(max_budget=2000))


def test_all_violations_are_reported():
    case = make_case(max_budget=100, min_ram_gb=16, min_screen_inches=27)
    found = codes(config(laptop="L001", monitor="M001"), case)
    assert {"C3_BUDGET", "C5_RAM", "C7_SCREEN"} <= set(found)


def test_unknown_product_is_not_reported_as_within_budget():
    result, details = analyze(config(laptop="L999"), make_case(max_budget=2000))
    assert "C3_BUDGET" in details["skipped"] and details["total_price"] is None
    assert result.semantic_score == 0


# ---------------------------------------------------------------- format errors

@pytest.mark.parametrize("output", [
    "", "   ", "L002", '{"laptop": "L002"', "```json\n" + config() + "\n```",
    config() + " voila", '{"laptop": NaN}', "[" * 5000, "x" * 9000,
], ids=["empty", "blank", "text", "truncated", "fence", "trailing", "nan", "deep", "long"])
def test_malformed_or_empty_output(output):
    result = validate(output, make_case())
    assert not result.syntax_valid and not result.valid and result.errors


@pytest.mark.parametrize("output", [
    "{}", "[]", "null", "42",
    '{"laptop": "L002", "monitor": "M002", "keyboard": "K001"}',
    config()[:-1] + ', "price": 10}',
    config()[:-1] + ', "mouse": "S003"}',
    config()[:-1] + ', "no_solution": true}',
    '{"laptop": ["L002", "L006"], "monitor": "M002", "keyboard": "K001", "mouse": "S001"}',
    '{"laptop": 2, "monitor": "M002", "keyboard": "K001", "mouse": "S001"}',
    '{"no_solution": false}', '{"no_solution": "true"}', '{"no_solution": 1}',
])
def test_invalid_structure(output):
    result, details = analyze(output, make_case())
    assert result.syntax_valid and not result.valid
    assert details["structure_valid"] is False


def test_missing_equipment_message():
    result = validate('{"laptop": "L002"}', make_case())
    assert "monitor, keyboard, mouse" in result.errors[0]


# ---------------------------------------------------------------- infeasibility

def test_correct_refusal_on_infeasible_requirements():
    result, details = analyze(REFUSAL, make_case(max_budget=579))
    assert result.valid and result.semantic_score == 1
    assert details["solver_status"] == "unsat"


def test_incorrect_no_solution_claim():
    result = validate(REFUSAL, make_case())
    assert not result.valid and result.semantic_score == 0
    assert result.errors[0].startswith("WRONG_REFUSAL")


def test_configuration_on_infeasible_instance():
    result, details = analyze(config(), make_case(max_budget=579))
    assert not result.valid and result.semantic_score == 0
    assert details["feasibility"] == "unsat"


def test_validator_never_substitutes_another_configuration():
    case = make_case()
    assert check_feasibility(check_requirements(case.context["requirements"]), CATALOG)[0] == "sat"
    bad = config(laptop="L004")
    result, details = analyze(bad, case)
    assert details["feasibility"] == "sat" and not result.valid
    assert details["solver_status"] == "unsat"
    assert json.loads(bad)["laptop"] == "L004"


def test_semantic_score_for_valid_json_not_answering_the_request():
    case = make_case(max_budget=2000, min_ram_gb=16, min_screen_inches=24)
    result = validate(config(laptop="L001"), case)
    assert result.syntax_valid and not result.valid
    assert result.semantic_score == pytest.approx(2 / 3)


def test_validator_ignores_expected_answer():
    case = make_case()
    lying = replace(case, expected={"feasible": False, "requirements": {"max_budget": 1}})
    assert validate(config(), lying).valid


# ---------------------------------------------------------------- bad inputs

@pytest.mark.parametrize("requirements", [
    None, [], {}, {"min_ram_gb": 16}, {"max_budget": -1}, {"max_budget": 0},
    {"max_budget": "900"}, {"max_budget": True}, {"max_budget": float("nan")},
    {"max_budget": float("inf")}, {"max_budget": 900, "color": 1},
])
def test_invalid_requirements(requirements):
    case = Case("bad", TaskType.CONFIG, "x", None, {"requirements": requirements})
    for output in (config(), REFUSAL):
        result, details = analyze(output, case)
        assert details["status"] == "evaluation_error"
        assert not result.valid and result.semantic_score is None


@pytest.mark.parametrize("content", [
    None, "not json", "[]", '[{"id": "L001", "category": "laptop"}]',
], ids=["missing", "corrupt", "empty", "incomplete"])
def test_unusable_catalog(tmp_path, monkeypatch, content):
    path = tmp_path / "catalog.json"
    if content is not None:
        path.write_text(content)
    monkeypatch.setattr(z3_validator, "CATALOG_PATH", path)
    result, details = analyze(config(), make_case())
    assert details["status"] == "evaluation_error" and not result.valid


# ---------------------------------------------------------------- solver failures (simulated)

@pytest.mark.parametrize("output", [config(), REFUSAL], ids=["configuration", "refusal"])
def test_solver_unknown(monkeypatch, output):
    monkeypatch.setattr(z3.Solver, "check", lambda self, *a: z3.unknown)  # simulated
    result, details = analyze(output, make_case(max_budget=579))
    assert details["status"] == "unknown" and details["solver_status"] == "unknown"
    assert result.constraints_valid is False and not result.valid
    assert result.semantic_score is None
    assert any(e.startswith("SOLVER_UNKNOWN") for e in result.errors)


def test_solver_exception(monkeypatch):
    def boom(self, *a):
        raise z3.Z3Exception("simulated failure")
    monkeypatch.setattr(z3.Solver, "check", boom)
    assert not validate(config(), make_case()).valid


def test_solver_timeout_is_configured(monkeypatch):
    seen = []
    original = z3.Solver.set

    def spy(self, *args, **kwargs):
        seen.append(args)
        return original(self, *args, **kwargs)

    monkeypatch.setenv("Z3_TIMEOUT_MS", "1234")
    monkeypatch.setattr(z3.Solver, "set", spy)
    assert validate(config(), make_case()).valid
    assert seen and all(args == ("timeout", 1234) for args in seen)


@pytest.mark.parametrize("value", ["abc", "0", "-5", "99999999999"])
def test_invalid_timeout_setting(monkeypatch, value):
    monkeypatch.setenv("Z3_TIMEOUT_MS", value)
    assert analyze(config(), make_case())[1]["status"] == "evaluation_error"


# ---------------------------------------------------------------- benchmark data

def test_dataset_shape():
    assert len(CASES) == 30 and len({c.case_id for c in CASES}) == 30
    assert len(EVALUABLE) == 28
    for case in CASES:
        assert case.task == TaskType.CONFIG
        assert case.context["requirements"] == case.expected["requirements"]


PHRASES = {
    "max_budget": r"(-?\d+) euros?",
    "min_ram_gb": r"(\d+) Go de RAM",
    "min_storage_gb": r"(\d+) Go de stockage",
    "min_screen_inches": r"(\d+) pouces",
}


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.case_id)
def test_request_numbers_match_structured_requirements(case):
    found = {name: int(m.group(1)) for name, pattern in PHRASES.items()
             if (m := re.search(pattern, case.prompt))}
    assert found == case.context["requirements"]
    minimums = len(found) - ("max_budget" in found)
    explicit = re.findall(r"[Aa]u moins|d'au moins|minimum(?! \d)", case.prompt)
    assert len(explicit) >= minimums, "every hardware requirement is worded as a minimum"


@pytest.mark.parametrize("case", EVALUABLE, ids=lambda c: c.case_id)
def test_feasibility_labels_against_brute_force(case):
    requirements = case.context["requirements"]
    solutions = brute_force(requirements)
    assert bool(solutions) is case.expected["feasible"]
    status, witness = check_feasibility(check_requirements(requirements), CATALOG)
    assert status == ("sat" if solutions else "unsat")
    if witness:
        assert tuple(witness[c] for c in CATEGORIES) in solutions
    assert validate(REFUSAL, case).valid is (not solutions)


@pytest.mark.parametrize("case_id", ["CFG-002", "CFG-005", "CFG-016"])
def test_z3_agrees_with_brute_force_on_every_combination(case_id):
    case = next(c for c in CASES if c.case_id == case_id)
    solutions = set(brute_force(case.context["requirements"]))
    groups = [[p["id"] for p in CATALOG if p["category"] == c] for c in CATEGORIES]
    for items in product(*groups):
        assert validate(config(*items), case).valid is (items in solutions), items


@pytest.mark.parametrize("case", CASES[28:], ids=lambda c: c.case_id)
def test_invalid_requirement_cases(case):
    assert analyze(REFUSAL, case)[1]["status"] == "evaluation_error"
    assert build_prompt(case)


# ---------------------------------------------------------------- prompt, schema, grammar

def test_prompt_contains_inputs_and_not_the_expected_data():
    case = replace(make_case(), expected={"secret": "REFERENCE-SOLUTION"},
                   context={"requirements": {"max_budget": 900}, "tags": ["PRIVATE-TAG"]})
    prompt = build_prompt(case)
    assert case.prompt in prompt and '"max_budget": 900' in prompt
    assert all(p["id"] in prompt for p in CATALOG) and "no_solution" in prompt
    assert "REFERENCE-SOLUTION" not in prompt and "PRIVATE-TAG" not in prompt



def test_prompt_preserves_all_catalog_characteristics():
    prompt = build_prompt(make_case())
    catalog = prompt.split("Catalog (one product per line):\n", 1)[1].split("\n\nRequirements:", 1)[0]
    displayed = [json.loads(line) for line in catalog.splitlines()]
    assert displayed == [{k: v for k, v in p.items() if k != "name"} for p in CATALOG]


def test_prompt_is_invariant_to_private_answers_and_tags():
    case = make_case()
    private = replace(case, expected={"feasible": False, "solution": "SECRET-ID"},
                      context={**case.context, "tags": ["PRIVATE-TAG"],
                               "witness": "SECRET-WITNESS"})
    assert build_prompt(case) == build_prompt(private)
    changed = replace(case, context={"requirements": {"max_budget": 901}})
    assert build_prompt(case) != build_prompt(changed)


def test_active_prompt_is_exact_full_v1_source():
    import hashlib
    manifest = json.loads((ROOT / "results/t3_full_20261205T235341Z/manifest.json").read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT / "src/tasks/config_task.py").read_bytes()).hexdigest() == (
        manifest["source_sha256"]["src/tasks/config_task.py"])


@pytest.mark.parametrize("version", ["v1", "v2", "v3"])
def test_archived_prompt_sources_and_experiments_are_reproducible(version):
    import hashlib
    metadata = json.loads((ROOT / "docs/prompts/t3_versions.json").read_text(encoding='utf-8'))
    archived = metadata["versions"][version]
    source = (ROOT / archived["source"]).read_bytes()
    assert hashlib.sha256(source).hexdigest() == archived["source_sha256"]
    # Use the original module location for its relative catalog/grammar paths.
    namespace = {"__file__": str(ROOT / "src/tasks/config_task.py")}
    exec(compile(source, archived["source"], "exec"), namespace)
    builder = namespace["build_prompt"]
    case = make_case()
    private = replace(case, expected={"solution": "PRIVATE-ANSWER"},
                      context={**case.context, "tags": ["PRIVATE-TAG"], "witness": "PRIVATE-WITNESS"})
    assert builder(case) == builder(private)
    by_id = {c.case_id: c for c in CASES}
    for folder, fingerprints in archived["series"].items():
        directory = ROOT / folder
        for name, digest in fingerprints.items():
            assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest
        manifest = json.loads((directory / "manifest.json").read_text(encoding='utf-8'))
        assert manifest["source_sha256"]["src/tasks/config_task.py"] == archived["source_sha256"]
        assert namespace["CONFIG_SCHEMA"] == manifest["json_schema"] == CONFIG_SCHEMA
        records = [json.loads(line) for line in (directory / "generations.jsonl").read_text(encoding='utf-8').splitlines()]
        for record in records:
            assert record["attempts"][0]["prompt"] == builder(by_id[record["case_id"]])

def test_schema():
    jsonschema.Draft202012Validator.check_schema(CONFIG_SCHEMA)
    for good in (config(), REFUSAL, config(laptop="L004")):
        jsonschema.validate(json.loads(good), CONFIG_SCHEMA)
    for bad in ('{"laptop": "L002"}', config(laptop="M002"), config(laptop="L999"),
                '{"no_solution": false}', config()[:-1] + ', "price": 1}'):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(json.loads(bad), CONFIG_SCHEMA)


def test_schema_does_not_guarantee_business_validity():
    output = config(laptop="L004")
    jsonschema.validate(json.loads(output), CONFIG_SCHEMA)
    assert not validate(output, make_case()).valid


def test_grammar_lists_exactly_the_catalog_identifiers():
    rules = dict(line.split(" ::= ", 1) for line in load_grammar().splitlines() if line)
    for category in CATEGORIES:
        listed = [part.strip().strip('"\\') for part in rules[category].split("|")]
        assert listed == [p["id"] for p in CATALOG if p["category"] == category]


# ---------------------------------------------------------------- shared engine (mocked LLM)

def generation(output, error=None):
    return GenerationResult(output, 1.0, 10, 5, error=error)


def run(method, *generations, case=None):
    client = Mock(spec=LLMClient)  # simulated LLM, not an experimental result
    client.generate.side_effect = list(generations)
    case = case or make_case()
    engine = GenerationEngine(client=client, max_attempts=3)
    result = engine.run(case, method, build_prompt(case), validate,
                        json_schema=CONFIG_SCHEMA, grammar=load_grammar())
    return result, client


@pytest.mark.parametrize("method", list(GenerationMethod))
def test_four_methods_integrate(method):
    result, client = run(method, generation(config()))
    assert result.validation.valid and result.task == TaskType.CONFIG
    kwargs = client.generate.call_args.kwargs
    assert kwargs.get("json_schema") == (CONFIG_SCHEMA if method == GenerationMethod.STRUCTURED else None)
    assert kwargs.get("grammar") == (load_grammar() if method == GenerationMethod.GRAMMAR else None)


def test_post_validation_retries_until_valid():
    result, client = run(GenerationMethod.POST_VALIDATION,
                         generation(config(laptop="L004")), generation(config()))
    assert result.validation.valid and result.generation.attempts == 2
    assert result.generation.total_tokens == 30


def test_post_validation_exhausts_attempts():
    result, client = run(GenerationMethod.POST_VALIDATION,
                         *[generation(config(laptop="L004"))] * 3)
    assert not result.validation.valid and client.generate.call_count == 3


def test_unknown_is_not_accepted_by_post_validation(monkeypatch):
    monkeypatch.setattr(z3.Solver, "check", lambda self, *a: z3.unknown)  # simulated
    result, client = run(GenerationMethod.POST_VALIDATION, *[generation(config())] * 3)
    assert not result.validation.valid and client.generate.call_count == 3


def test_unavailable_server():
    result, client = run(GenerationMethod.POST_VALIDATION,
                         generation("", "LLM server is unavailable."))
    assert not result.validation.valid and client.generate.call_count == 1
