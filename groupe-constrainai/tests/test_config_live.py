"""Tests of the T3 measurement script. Every LLM client here is simulated."""

from unittest.mock import Mock

import pytest
import z3

from src import check_config_live as live
from src.contracts import GenerationResult
from src.llm import LLMClient, LLMConfig

GOOD = '{"laptop": "L002", "monitor": "M002", "keyboard": "K001", "mouse": "S001"}'
BAD = '{"laptop": "L004", "monitor": "M002", "keyboard": "K001", "mouse": "S001"}'
REFUSAL = '{"no_solution": true}'


def generation(output, error=None, prompt_tokens=10):
    return GenerationResult(output, 2.0, prompt_tokens, 5, error=error)


def client(*results, always=None):
    fake = Mock(spec=LLMClient)  # simulated, never an experimental result
    if always is not None:
        fake.generate.side_effect = lambda *a, **k: always
    else:
        fake.generate.side_effect = list(results)
    return fake


def case(case_id):
    return next(c for c in live.load_cases("full") if c.case_id == case_id)


def runs(case_id, fake):
    return live.evaluate_runs(live.generate_runs([case(case_id)], fake))


def test_suites():
    assert len(live.load_cases("smoke")) == 6 and len(live.load_cases("full")) == 30


def test_engine_receives_no_reference(monkeypatch):
    seen = []
    original = live.GenerationEngine.run

    def spy(self, generation_case, *args, **kwargs):
        seen.append(generation_case)
        return original(self, generation_case, *args, **kwargs)

    monkeypatch.setattr(live.GenerationEngine, "run", spy)
    runs("CFG-002", client(always=generation(GOOD)))
    assert len(seen) == 4
    assert all(c.expected is None and set(c.context) == {"requirements"} for c in seen)


def test_valid_runs_statistics():
    rows = runs("CFG-002", client(always=generation(GOOD)))
    summary = live.summarize(rows)["evaluable"]
    for method in live.METHODS:
        s = summary[method.value]
        assert s["runs"] == s["valid_configurations"] == s["constraints_satisfied"] == 1
        assert s["syntax_rate"] == s["structure_rate"] == s["constraint_rate"] == 1
        assert s["total_tokens"] == 15 and s["llm_calls"] == s["attempts"] == 1
        assert s["measurement_audit_passed"]


def test_generation_error_is_never_valid():
    rows = runs("CFG-002", client(always=generation(GOOD, "Generation reached the token limit.")))
    for s in live.summarize(rows)["evaluable"].values():
        assert s["generation_errors"] == 1 and s["scored_runs"] == 0
        assert s["syntax_valid"] == s["structure_valid"] == s["constraints_satisfied"] == 0
        assert s["valid_configurations"] == 0 and s["mean_semantic_score"] is None


def test_all_post_validation_attempts_are_counted():
    # Order for the first case: M1, M2, M3, then M4 with three attempts.
    rows = runs("CFG-002", client(*[generation(GOOD)] * 3, generation(BAD),
                                  generation(BAD), generation(GOOD)))
    m4 = live.summarize(rows)["evaluable"]["post_validation"]
    assert m4["attempts"] == m4["llm_calls"] == 3
    assert m4["prompt_tokens"] == 30 and m4["completion_tokens"] == 15
    assert m4["retried_runs"] == m4["recovered_by_retry"] == 1
    assert m4["measurement_audit_passed"]
    record = next(r for r in rows if r["method"] == "post_validation")
    assert record["attempt_statuses"] == ["invalid_configuration"] * 2 + ["valid"]
    assert record["engine_wall_ms"] >= record["generation"]["latency_ms"]


def test_unknown_token_usage_stays_null():
    rows = runs("CFG-002", client(always=generation(GOOD, prompt_tokens=None)))
    s = live.summarize(rows)["evaluable"]["baseline"]
    assert s["prompt_tokens"] is None and s["total_tokens"] is None
    assert s["completion_tokens"] == 5


def test_refusals_and_groups():
    fake = client(always=generation(REFUSAL))
    rows = live.evaluate_runs(live.generate_runs(
        [case("CFG-002"), case("CFG-004"), case("CFG-029")], fake))
    summary = live.summarize(rows)
    s = summary["evaluable"]["baseline"]
    assert s["runs"] == 2 and s["correct_refusals"] == s["wrong_refusals"] == 1
    assert s["constraint_rate"] == 0.5 and s["violations"] == {"WRONG_REFUSAL": 1}
    assert summary["invalid_requirements"]["baseline"]["evaluation_errors"] == 1
    assert summary["feasible"]["baseline"]["wrong_refusals"] == 1
    assert summary["infeasible"]["baseline"]["correct_refusals"] == 1


def test_unknown_is_separate_and_not_valid(monkeypatch):
    monkeypatch.setattr(z3.Solver, "check", lambda self, *a: z3.unknown)  # simulated
    rows = runs("CFG-002", client(always=generation(GOOD)))
    for s in live.summarize(rows)["evaluable"].values():
        assert s["solver_unknown"] == 1 and s["constraints_satisfied"] == 0


def test_violations_are_counted_once_per_run():
    rows = runs("CFG-002", client(always=generation(BAD)))
    assert live.summarize(rows)["evaluable"]["baseline"]["violations"]["C8_CONNECTION"] == 1


def test_smoke_suite_writes_every_file(tmp_path):
    folder = tmp_path / "series"
    live.run_suite("smoke", client(always=generation(GOOD)), LLMConfig(), folder,
                   {"note": "simulated"})
    for name in ("manifest.json", "generations.jsonl", "runs.jsonl", "summary.json",
                 "REPORT.md", "prompt_template.txt", "runner_source.py"):
        assert (folder / name).stat().st_size > 0
    assert len((folder / "runs.jsonl").read_text(encoding="utf-8").splitlines()) == 24
    assert "Refus injustifié" in (folder / "REPORT.md").read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):  # earlier results are never overwritten
        live.run_suite("smoke", client(), LLMConfig(), folder, {})


def test_protocol_parameters_are_enforced():
    live.check_protocol(LLMConfig())
    with pytest.raises(ValueError):
        live.check_protocol(LLMConfig(temperature=0.7))
