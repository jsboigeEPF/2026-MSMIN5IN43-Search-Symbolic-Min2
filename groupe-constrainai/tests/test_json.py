"""Deterministic JSON task tests; no live LLM is required."""

import json
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import jsonschema
import pytest

from src.contracts import GenerationMethod, GenerationResult, TaskType, TestCase as CaseContract
from src.methods import GenerationEngine
from src.run_json_live import generation_view
from src.tasks.json_task import build_prompt, get_schema, load_grammar
from src.validators import json_validator


FIELDS = ["id", "name", "category", "price", "ram_gb", "storage_gb", "ports", "screen_inches", "connection", "stock"]


@pytest.fixture
def case():
    expected = {
        "id": None, "name": None, "category": "laptop", "price": 799,
        "ram_gb": 16, "storage_gb": 512, "ports": None,
        "screen_inches": None, "connection": None, "stock": None,
    }
    return CaseContract("unit-1", TaskType.JSON, "A laptop with 16 GB RAM, 512 GB storage and price 799 euros.", expected)


@pytest.fixture
def valid_product():
    return {
        "id": None, "name": None, "category": "laptop", "price": 799.0,
        "ram_gb": 16, "storage_gb": 512, "ports": None,
        "screen_inches": None, "connection": None, "stock": None,
    }


def encoded(instance):
    return json.dumps(instance)


def test_operational_validity_and_post_generation_evaluation(case, valid_product):
    operational = json_validator.validate(encoded(valid_product), case)
    assert operational.syntax_valid and operational.constraints_valid
    assert operational.semantic_score is None
    evaluated, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert evaluated.valid and evaluated.semantic_score == 1.0
    assert metrics["exact_match"] is True
    assert metrics["mismatched_fields"] == []


@pytest.mark.parametrize("output", ["{bad json}", '{"name":', '{"name": "x",}'])
def test_malformed_or_truncated_json(case, output):
    result = json_validator.validate(output, case)
    assert result.syntax_valid is False and result.constraints_valid is False
    assert result.semantic_score is None and result.errors


@pytest.mark.parametrize("output", ['{"price": NaN}', '{"price": Infinity}', '{"x": 1, "x": 2}'])
def test_nonstandard_or_ambiguous_json_rejected(case, output):
    result = json_validator.validate(output, case)
    assert result.syntax_valid is False and result.constraints_valid is False
    assert result.errors


def test_overflowing_number_is_rejected(case, valid_product):
    raw = encoded(valid_product).replace("799.0", "1e999")
    result = json_validator.validate(raw, case)
    assert result.syntax_valid is True and result.constraints_valid is False
    assert "Non-finite" in result.errors[0]


def test_missing_required_property(case, valid_product):
    del valid_product["category"]
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid is True and result.constraints_valid is False
    assert any("required" in error for error in result.errors)


def test_incorrect_type(case, valid_product):
    valid_product["ram_gb"] = "sixteen"
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


@pytest.mark.parametrize("value", ["desktop", "", 42])
def test_invalid_category(case, valid_product, value):
    valid_product["category"] = value
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


@pytest.mark.parametrize("price", [-0.01, 100000.01])
def test_price_outside_bounds(case, valid_product, price):
    valid_product["price"] = price
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


@pytest.mark.parametrize(("field", "value"), [
    ("ram_gb", 0), ("ram_gb", 1025),
    ("storage_gb", 0), ("storage_gb", 100001),
    ("screen_inches", 0), ("screen_inches", 100.1),
    ("stock", -1),
])
def test_other_numeric_fields_enforce_bounds(case, valid_product, field, value):
    valid_product[field] = value
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


def test_additional_property_rejected(case, valid_product):
    valid_product["brand"] = "Unlisted"
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is False
    assert any("Additional properties" in error for error in result.errors)


@pytest.mark.parametrize("output", ["", "  \n"])
def test_empty_output(case, output):
    result = json_validator.validate(output, case)
    assert not result.syntax_valid and not result.constraints_valid
    assert "empty" in result.errors[0].lower()


def test_semantically_wrong_but_schema_valid(case, valid_product):
    valid_product["ram_gb"] = 8
    valid_product["price"] = 1200
    result, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert result.syntax_valid and result.constraints_valid
    assert result.semantic_score == pytest.approx(0.8)
    assert metrics["mismatched_fields"] == ["price", "ram_gb"]


def test_numbers_compare_by_value_without_boolean_coercion(case, valid_product):
    valid_product["price"] = 799
    case.expected["price"] = 799.0
    _, same_numbers = json_validator.evaluate(encoded(valid_product), case)
    assert same_numbers["exact_match"] is True
    valid_product["price"] = True
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


def test_ports_compare_independently_of_order(case, valid_product):
    valid_product.update(category="keyboard", price=45, connection="USB-C", ports=["USB-A", "HDMI"])
    case.expected.update(category="keyboard", price=45, connection="USB-C", ports=["HDMI", "USB-A"])
    _, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert metrics["mismatched_fields"] == []


def test_invented_value_is_penalized_when_reference_is_null(case, valid_product):
    valid_product["stock"] = 5
    result, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert result.semantic_score == pytest.approx(0.9)
    assert metrics["mismatched_fields"] == ["stock"]


def test_inclusive_numeric_boundaries(case, valid_product):
    valid_product.update(price=0, ram_gb=1, storage_gb=1, screen_inches=1, stock=0)
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is True


def test_numeric_upper_boundaries_are_inclusive(case, valid_product):
    valid_product.update(price=100000, ram_gb=1024, storage_gb=100000, screen_inches=100)
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is True


def test_validator_does_not_read_reference(case, valid_product):
    case.expected = {"private_reference_marker": "SHOULD_NOT_APPEAR"}
    result = json_validator.validate("{}", case)
    assert result.semantic_score is None
    assert "SHOULD_NOT_APPEAR" not in " ".join(result.errors)


def test_m4_retry_prompt_does_not_leak_reference(case, valid_product):
    case.expected["private_reference_marker"] = "SHOULD_NOT_APPEAR"
    expected = deepcopy(case.expected)
    generation_case = generation_view(case)
    assert generation_case.expected is None and generation_case.context == {}
    client = Mock()
    client.generate.side_effect = [
        GenerationResult('{"unexpected": "invalid"}', 1, 2, 2),
        GenerationResult(encoded(valid_product), 1, 2, 2),
    ]
    engine = GenerationEngine(client=client, max_attempts=3)
    result = engine.run(generation_case, GenerationMethod.POST_VALIDATION, build_prompt(generation_case), json_validator.validate)
    assert result.validation.valid and result.generation.attempts == 2
    assert case.expected == expected
    retry_prompt = client.generate.call_args_list[1].args[0]
    assert "SHOULD_NOT_APPEAR" not in retry_prompt


def test_json_methods_use_shared_engine(case, valid_product):
    output = encoded(valid_product)
    for method in (GenerationMethod.BASELINE, GenerationMethod.STRUCTURED, GenerationMethod.GRAMMAR):
        client = Mock()
        client.generate.return_value = GenerationResult(output, 1, 2, 2)
        result = GenerationEngine(client=client).run(
            case, method, build_prompt(case), json_validator.validate,
            json_schema=get_schema(), grammar=load_grammar(),
        )
        assert result.validation.valid
        assert result.validation.semantic_score is None
        kwargs = client.generate.call_args.kwargs
        if method == GenerationMethod.STRUCTURED:
            assert kwargs["json_schema"] == get_schema()
        if method == GenerationMethod.GRAMMAR:
            assert kwargs["grammar"] == load_grammar()


def test_prompt_and_grammar_helpers(case):
    case.expected = {"secret": "NO_REFERENCE_IN_PROMPT"}
    prompt = build_prompt(case)
    assert case.prompt in prompt
    assert "NO_REFERENCE_IN_PROMPT" not in prompt
    assert "1 TB = 1024 GB" in prompt
    grammar = load_grammar()
    assert '"\\\"ram_gb\\\""' in grammar
    assert "ports ::= " in grammar


def test_schema_and_all_30_complete_references():
    schema = get_schema()
    cases = json.loads((Path("data") / "json_cases.json").read_text(encoding="utf-8"))
    assert len(cases) == 30
    assert len({item["case_id"] for item in cases}) == 30
    for item in cases:
        assert item["task"] == "json"
        assert set(item["expected"]) == set(FIELDS)
        jsonschema.validate(item["expected"], schema)


def test_exact_value_cases_and_tb_conversion_policy():
    cases = {item["case_id"]: item for item in json.loads(Path("data/json_cases.json").read_text(encoding='utf-8'))}
    assert "exactly 64 GB RAM" in cases["json-05"]["prompt"]
    assert "exactly 900 euros" in cases["json-27"]["prompt"]
    assert "exactly 500 euros" in cases["json-28"]["prompt"]
    assert cases["json-05"]["expected"]["storage_gb"] == 2048


def test_invalid_validator_schema_is_reported(monkeypatch, tmp_path, case, valid_product):
    bad_schema = tmp_path / "schema.json"
    bad_schema.write_text('{"type":"unknown-type"}', encoding="utf-8")
    monkeypatch.setattr(json_validator, "SCHEMA_PATH", bad_schema)
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid and result.constraints_valid is False
    assert result.errors[0].startswith("Validator configuration error:")


@pytest.mark.parametrize("output", ["{}", "{bad", "```json\n{}\n```", "[1,2]"])
def test_invalid_output_scores_zero_only_after_generation(case, output):
    before = json_validator.validate(output, case)
    after, metrics = json_validator.evaluate(output, case)
    assert before.semantic_score is None
    assert after.semantic_score == metrics["semantic_score"] == 0
    assert metrics["explicit_field_score"] == 0
    assert metrics["exact_match"] is False


def test_explicit_field_metric_excludes_reference_nulls(case, valid_product):
    valid_product["ram_gb"] = 8
    after, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert after.semantic_score == .9
    assert metrics["explicit_field_count"] == 4
    assert metrics["explicit_matched_fields"] == 3
    assert metrics["explicit_field_score"] == .75


def test_all_null_reference_has_no_explicit_field_score(case):
    case.expected = {field: None for field in FIELDS}
    after, metrics = json_validator.evaluate(encoded(case.expected), case)
    assert after.semantic_score == 1 and metrics["exact_match"]
    assert metrics["explicit_field_count"] == 0
    assert metrics["explicit_field_score"] is None


@pytest.mark.parametrize("reference", [{}, None, {field: True for field in FIELDS}])
def test_bad_references_are_evaluation_errors(case, valid_product, reference):
    case.expected = reference
    after, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert after.semantic_score is None
    assert metrics["status"] == "evaluation_error"
    assert metrics["evaluation_errors"] and not metrics["exact_match"]


@pytest.mark.parametrize("ports", [["USB-A", "USB-A"], ["VGA"], [1]])
def test_ports_invalid_or_duplicated(case, valid_product, ports):
    valid_product["ports"] = ports
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


def test_deep_json_is_reported_without_crashing(case):
    result = json_validator.validate("[" * 2000 + "]" * 2000, case)
    assert not result.valid and result.errors


def test_long_valid_json_preserves_original_schema_policy(case, valid_product):
    valid_product["name"] = "x" * 9000
    assert json_validator.validate(encoded(valid_product), case).valid


def test_validator_configuration_error_is_not_a_model_score(monkeypatch, tmp_path, case, valid_product):
    path = tmp_path / "broken-schema.json"
    path.write_text('{"type":"unknown-type"}')
    monkeypatch.setattr(json_validator, "SCHEMA_PATH", path)
    result, metrics = json_validator.evaluate(encoded(valid_product), case)
    assert result.semantic_score is None
    assert metrics["status"] == "evaluation_error" and metrics["evaluation_errors"]


@pytest.mark.parametrize("version", ["V1", "V2", "V3"])
def test_archived_json_prompts_and_experiments(version):
    import hashlib
    from src.run_json_live import ROOT, load_cases
    metadata = json.loads((ROOT / "docs/prompts/json_versions.json").read_text(encoding='utf-8'))
    entry = metadata["versions"][version]
    source = (ROOT / entry["source"]).read_bytes()
    assert hashlib.sha256(source).hexdigest() == entry["source_sha256"]
    template = (ROOT / entry["template"]).read_bytes()
    assert hashlib.sha256(template).hexdigest() == entry["template_sha256"]
    namespace = {"__file__": str(ROOT / "src/tasks/json_task.py")}
    exec(compile(source, entry["source"], "exec"), namespace)
    builder = namespace["build_prompt"]
    assert namespace["PROMPT_VERSION"] == entry["technical_name"]
    assert builder(CaseContract("template", TaskType.JSON, "", None)) == template.decode()
    assert namespace["get_schema"]() == get_schema()
    cases = {c.case_id: c for c in load_cases()}
    for folder, hashes in entry["series"].items():
        directory = ROOT / folder
        for name, digest in hashes.items():
            assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest
        rows = [json.loads(line) for line in (directory / "runs.jsonl").read_text(encoding='utf-8').splitlines()]
        for row in rows:
            assert row["attempts"][0]["prompt"] == builder(cases[row["case_id"]])


def test_extraction_prompt_uses_only_public_request_and_schema(case):
    from dataclasses import replace
    from src.run_json_live import ROOT
    public = build_prompt(case)
    private = replace(case, case_id="PRIVATE-ID", expected={"secret": "PRIVATE-ANSWER"},
                      context={"reference": "PRIVATE-CONTEXT"})
    assert build_prompt(private) == public
    assert build_prompt(replace(case, prompt="Different public request.")) != public
    template = build_prompt(replace(case, prompt="", expected=None, context={}))
    for row in json.loads((ROOT / "data/json_cases.json").read_text(encoding='utf-8')):
        assert row["case_id"] not in template and row["prompt"] not in template
    assert "PRIVATE-ANSWER" not in public and "PRIVATE-CONTEXT" not in public


def test_compact_schema_preserves_canonical_content(case):
    prompt = build_prompt(case)
    rendered = prompt.split("JSON Schema:\n", 1)[1].split("\n\nUser request:", 1)[0]
    assert json.loads(rendered) == get_schema()
