"""T1 protocol/measurement regression tests: all LLM clients are simulated."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

from src import run_json_live as live
from src.contracts import GenerationMethod, GenerationResult
from src.llm import LLMConfig
from src.validators.json_validator import validate, evaluate

ALL_NULL = json.dumps({field: None for field in live.get_schema()["required"]})


@pytest.fixture(autouse=True)
def historical_attempt_limit(monkeypatch):
    monkeypatch.setenv("MAX_RETRIES", "3")


def generation(output=ALL_NULL, error=None, prompt_tokens=10):
    return GenerationResult(output, 0, prompt_tokens, 5, error=error)


class SimulatedClient:
    def __init__(self, outputs=(), default=None, interrupt_at=None):
        self.outputs = list(outputs)
        self.default = default or generation()
        self.calls = []
        self.interrupt_at = interrupt_at

    def generate(self, prompt, **kwargs):
        self.calls.append((prompt, kwargs))
        if len(self.calls) == self.interrupt_at:
            raise KeyboardInterrupt()
        return self.outputs.pop(0) if self.outputs else self.default


def suite(tmp_path, fake=None, kind="smoke"):
    folder = tmp_path / kind
    live.run_suite(kind, fake or SimulatedClient(), LLMConfig(), folder,
                   {"kind": "simulated_no_real_generation"})
    report = json.loads((folder / "evaluations.json").read_text(encoding='utf-8'))
    return folder, report


def test_diverse_smoke_and_all_cases_are_fixed():
    cases = live.load_cases()
    smoke = live.select_cases(cases, "smoke")
    assert tuple(c.case_id for c in smoke) == live.SMOKE_CASE_IDS
    assert {c.expected["category"] for c in smoke} == {"laptop", "monitor", "keyboard", "mouse", None}
    assert "1 TB" in smoke[0].prompt
    assert any(c.expected["price"] == 0 for c in smoke)
    assert len(live.select_cases(cases, "full")) == 30


@pytest.mark.parametrize(("field", "value"), [
    ("temperature", .1), ("seed", 7), ("max_tokens", 256), ("timeout", 60), ("model", "other"),
])
def test_nonhistorical_parameters_rejected_before_backend(monkeypatch, field, value):
    config = replace(LLMConfig(), **{field: value})
    server = Mock()
    monkeypatch.setattr(live, "shared_preflight", server)
    with pytest.raises(ValueError):
        live.preflight(config)
    server.assert_not_called()


@pytest.mark.parametrize("limit", ["1", "2", "4", "invalid"])
def test_other_attempt_limits_rejected(monkeypatch, limit):
    monkeypatch.setenv("MAX_RETRIES", limit)
    with pytest.raises(ValueError):
        live.check_protocol(LLMConfig())


def test_shared_read_only_preflight_and_quantization(monkeypatch):
    fake = Mock(return_value={"model_filename": "qwen2.5-1.5b-instruct-q4_k_m.gguf"})
    monkeypatch.setattr(live, "shared_preflight", fake)
    assert live.preflight(LLMConfig())["model_filename"].endswith("q4_k_m.gguf")
    fake.return_value = {"model_filename": "other.gguf"}
    with pytest.raises(RuntimeError):
        live.preflight(LLMConfig())
    fake.side_effect = requests.ConnectionError()
    with pytest.raises(RuntimeError):
        live.preflight(LLMConfig())


def test_run_does_not_create_results_when_preflight_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(live, "RESULTS_DIR", tmp_path / "not_created")
    monkeypatch.setattr(live.LLMConfig, "from_env", lambda: LLMConfig())
    monkeypatch.setattr(live, "preflight", Mock(side_effect=RuntimeError("blocked")))
    client = Mock()
    monkeypatch.setattr(live, "LLMClient", client)
    with pytest.raises(RuntimeError):
        live.run("smoke")
    assert not (tmp_path / "not_created").exists()
    client.assert_not_called()


def test_invalid_outputs_are_zero_in_summary(tmp_path):
    _, report = suite(tmp_path, SimulatedClient(default=generation("{}")))
    for s in report["summary"].values():
        assert s["semantic_score_mean"] == 0 and s["scored_runs"] == 6
        assert s["fully_correct"] == s["operational_valid"] == 0
        assert s["explicit_field_score_mean"] == 0 and s["explicit_scored_runs"] == 5


def test_error_generation_cannot_be_fully_correct(tmp_path):
    # ALL_NULL exactly matches json-26, but the backend marked the call failed.
    _, report = suite(tmp_path, SimulatedClient(default=generation(error="Generation reached the token limit.")))
    for s in report["summary"].values():
        assert s["fully_correct"] == s["syntax_valid"] == s["operational_valid"] == 0
        assert s["scored_runs"] == 0 and s["semantic_score_mean"] is None
        assert s["generation_failures"] == 6
    assert all(not r["exact_match"] and r["evaluation"]["status"] == "generation_error" for r in report["runs"])


def test_summary_defensively_ignores_erroneous_success_flags(tmp_path):
    _, report = suite(tmp_path)
    rows = deepcopy(report["runs"])
    for r in rows:
        r["generation"]["error"] = "failure"
        r["exact_match"] = True
    for r in rows:
        r["attempt_count"] = 2
    for s in live.summarize(rows).values():
        assert s["fully_correct"] == s["recovered_by_retry"] == 0
        assert s["failed_after_retry"] == 6


def test_shared_recording_audits_rotation_and_exact_requests(tmp_path):
    fake = SimulatedClient()
    folder, report = suite(tmp_path, fake)
    assert report["completed_runs"] == report["total_client_calls"] == 24
    assert live.RecordingClient.__module__ == "src.check_dsl_live"
    assert live.audit_run.__module__ == "src.check_dsl_live"
    for index in range(6):
        expected = live.METHODS[index % 4:] + live.METHODS[:index % 4]
        assert [r["method"] for r in report["runs"][index*4:index*4+4]] == [m.value for m in expected]
    for r in report["runs"]:
        assert r["measurement_audit"]["all_passed"]
        assert r["engine_wall_ms"] >= r["generation"]["latency_ms"]
        assert r["attempt_count"] == r["generation"]["attempts"] == 1
    attempts = [json.loads(line) for line in (folder / "generations.jsonl").read_text(encoding='utf-8').splitlines()]
    for a, (prompt, kwargs) in zip(attempts, fake.calls):
        assert a["prompt"] == prompt
        assert a["prompt_sha256"] == hashlib.sha256(prompt.encode()).hexdigest()
        assert a["json_schema"] == kwargs.get("json_schema")
    assert report["summary"]["baseline"]["fully_correct"] == 1


def test_m4_recovery_means_operational_not_semantic(tmp_path):
    # First case M1/M2/M3 then M4: invalid -> schema-valid but semantically wrong.
    fake = SimulatedClient([generation()] * 3 + [generation("{}"), generation()])
    _, report = suite(tmp_path, fake)
    s = report["summary"]["post_validation"]
    assert s["retried_runs"] == s["recovered_by_retry"] == 1
    assert s["failed_after_retry"] == 0 and s["llm_calls"] == s["attempts"] == 7
    assert s["prompt_tokens"] == 70 and s["completion_tokens"] == 35
    first = next(r for r in report["runs"] if r["method"] == "post_validation")
    assert first["operational_valid"] and not first["exact_match"]


def test_m4_exhaustion_and_unknown_tokens(tmp_path):
    _, report = suite(tmp_path, SimulatedClient(default=generation("{}", prompt_tokens=None)))
    s = report["summary"]["post_validation"]
    assert s["retried_runs"] == s["failed_after_retry"] == 6
    assert s["recovered_by_retry"] == 0 and s["llm_calls"] == 18
    assert s["prompt_tokens"] is s["total_tokens"] is None
    assert s["measurement_audit_passed"]


def test_reference_evaluation_is_after_full_generation(monkeypatch, tmp_path):
    cases = live.load_cases()
    for c in cases:
        c.context = {"private": "PRIVATE-CONTEXT"}
    original = deepcopy(cases)
    fake = SimulatedClient()

    def safe_validate(output, case):
        assert case.expected is None and case.context == {}
        return validate(output, case)

    def after_all(output, case):
        assert len(fake.calls) == 120
        assert case.expected is not None
        return evaluate(output, case)

    monkeypatch.setattr(live, "validate", safe_validate)
    monkeypatch.setattr(live, "evaluate", after_all)
    live.run_suite("full", fake, LLMConfig(), tmp_path / "full", {"kind": "simulated"}, cases)
    assert cases == original
    assert all("PRIVATE-CONTEXT" not in prompt for prompt, _ in fake.calls)


def test_snapshots_and_no_overwrite(tmp_path):
    folder, _ = suite(tmp_path)
    manifest_bytes = (folder / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    assert manifest["status"] == "completed" and manifest["max_attempts"] == 3
    assert manifest["case_ids"] == list(live.SMOKE_CASE_IDS)
    assert manifest["configuration"] == {"model": live.EXPECTED_MODEL, **live.PROTOCOL}
    assert manifest["python"] and manifest["package_versions"]["jsonschema"]
    for name, digest in manifest["hashes"].items():
        assert hashlib.sha256((folder / "sources" / name).read_bytes()).hexdigest() == digest
    with pytest.raises(FileExistsError):
        live.run_suite("smoke", SimulatedClient(), LLMConfig(), folder, {})
    assert (folder / "manifest.json").read_bytes() == manifest_bytes


def test_interruption_preserves_completed_retry_attempts(tmp_path):
    # Three completed methods, then first M4 attempt, interruption on its retry.
    fake = SimulatedClient([generation()] * 3 + [generation("{}")], interrupt_at=5)
    folder = tmp_path / "interrupted"
    with pytest.raises(KeyboardInterrupt):
        live.run_suite("smoke", fake, LLMConfig(), folder, {"kind": "simulated"})
    manifest = json.loads((folder / "manifest.json").read_text(encoding='utf-8'))
    assert manifest["status"] == "interrupted" and manifest["completed_runs"] == 3
    attempts = (folder / "generations.jsonl").read_text(encoding='utf-8').splitlines()
    assert len(attempts) == 4
    assert json.loads(attempts[-1])["generation"]["output"] == "{}"
    assert not (folder / "evaluations.json").exists()


def test_failed_audit_stops_and_keeps_raw_record(monkeypatch, tmp_path):
    monkeypatch.setattr(live, "audit_run", lambda *a: {"all_passed": False})
    folder = tmp_path / "bad_audit"
    with pytest.raises(RuntimeError, match="audit"):
        live.run_suite("smoke", SimulatedClient(), LLMConfig(), folder, {})
    assert json.loads((folder / "manifest.json").read_text(encoding='utf-8'))["status"] == "interrupted"
    assert len((folder / "operational_runs.jsonl").read_text(encoding='utf-8').splitlines()) == 1


@pytest.mark.parametrize("problem", ["duplicate_id", "missing_case", "invalid_reference"])
def test_bad_dataset_rejected_before_generation(monkeypatch, tmp_path, problem):
    rows = json.loads(live.CASES_PATH.read_text(encoding='utf-8'))
    if problem == "duplicate_id":
        rows[1]["case_id"] = rows[0]["case_id"]
    elif problem == "missing_case":
        rows.pop()
    else:
        rows[0]["expected"]["price"] = -1
    path = tmp_path / "cases.json"
    path.write_text(json.dumps(rows))
    monkeypatch.setattr(live, "CASES_PATH", path)
    import jsonschema
    with pytest.raises((ValueError, jsonschema.ValidationError)):
        live.load_cases()


def test_evaluation_error_excluded_from_scores(tmp_path):
    cases = live.load_cases()
    next(c for c in cases if c.case_id == live.SMOKE_CASE_IDS[0]).expected = {}
    folder = tmp_path / "bad_reference"
    live.run_suite("smoke", SimulatedClient(), LLMConfig(), folder, {"kind": "simulated"}, cases)
    summary = json.loads((folder / "summary.json").read_text(encoding='utf-8'))
    for s in summary.values():
        assert s["evaluation_failures"] == 1 and s["scored_runs"] == 5
        assert s["fully_correct"] == 1


def test_backend_error_during_retry_is_not_recovered(tmp_path):
    fake = SimulatedClient([generation()] * 3 + [generation("{}"), generation(error="limit")])
    _, report = suite(tmp_path, fake)
    m4 = report["summary"]["post_validation"]
    assert m4["retried_runs"] == m4["failed_after_retry"] == m4["generation_failures"] == 1
    assert m4["recovered_by_retry"] == 0 and m4["scored_runs"] == 5
    assert m4["llm_calls"] == 7
