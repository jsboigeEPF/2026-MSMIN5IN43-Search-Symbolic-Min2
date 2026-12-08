"""T1 real-local runner. References are evaluated only after all generations.

Use --suite smoke (six fixed cases) or full (30). No warm-up or output repair.
Tests call run_suite with a simulated client and a temporary directory.
"""

import argparse
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
import statistics
import time

import jsonschema
import requests

from src.check_dsl_live import RecordingClient, audit_run, preflight as shared_preflight, total_if_known
from src.contracts import GenerationMethod, TaskType, TestCase
from src.llm import LLMClient, LLMConfig
from src.methods import GenerationEngine
from src.tasks.json_task import PROMPT_VERSION, build_prompt, get_schema, load_grammar
from src.validators.json_validator import evaluate, validate

ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "data/json_cases.json"
RESULTS_DIR = ROOT / "results"
# Fixed before any real T1 experiment: categories, unknowns, TB and numeric bound.
SMOKE_CASE_IDS = ("json-04", "json-07", "json-11", "json-18", "json-26", "json-29")
METHODS = tuple(GenerationMethod)
EXPECTED_MODEL = "qwen2.5-1.5b-instruct"
MAX_ATTEMPTS = 3
PROTOCOL = {"temperature": 0.0, "seed": 42, "max_tokens": 512, "timeout": 120.0}
SOURCES = (
    "src/contracts.py", "src/llm.py", "src/methods.py", "src/check_dsl_live.py",
    "src/tasks/json_task.py", "src/validators/json_validator.py", "src/run_json_live.py",
    "src/grammars/json_product.gbnf", "data/json_cases.json", "data/product_schema.json",
    "requirements.txt",
)


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_protocol(config):
    wrong = [key for key, value in PROTOCOL.items() if getattr(config, key) != value]
    if config.model != EXPECTED_MODEL:
        wrong.append("model")
    if (os.getenv("MAX_RETRIES") or "3") != "3":
        wrong.append("MAX_RETRIES")
    if wrong:
        raise ValueError("Parameters differ from historical T2/T3 protocol: " + ", ".join(wrong))


def load_cases():
    rows = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    schema = get_schema()
    ids = [row["case_id"] for row in rows]
    if len(ids) != 30 or set(ids) != {f"json-{i:02d}" for i in range(1, 31)}:
        raise ValueError("Expected exactly 30 unique JSON cases, json-01 through json-30.")
    for row in rows:
        if row["task"] != "json" or not isinstance(row["prompt"], str):
            raise ValueError("Invalid JSON case input.")
        jsonschema.validate(row["expected"], schema)
    return [TestCase(row["case_id"], TaskType.JSON, row["prompt"], row["expected"],
                     row.get("context", {})) for row in rows]


def select_cases(cases, suite):
    if suite not in {"smoke", "full"}:
        raise ValueError("Unknown JSON suite.")
    by_id = {case.case_id: case for case in cases}
    ids = SMOKE_CASE_IDS if suite == "smoke" else tuple(f"json-{i:02d}" for i in range(1, 31))
    return [by_id[case_id] for case_id in ids]


def generation_view(case):
    return replace(case, expected=None, context={})


def preflight(config):
    """Read-only health/model checks, reusing the historical shared helper."""
    check_protocol(config)
    try:
        server = shared_preflight(config)
    except (OSError, ValueError, requests.RequestException) as exc:
        raise RuntimeError("Local llama.cpp preflight failed; no experiment was started.") from exc
    if "q4_k_m" not in server.get("model_filename", "").lower():
        raise RuntimeError("The local server does not confirm Q4_K_M quantization.")
    return server


def _mean(values):
    known = [value for value in values if value is not None]
    return statistics.mean(known) if known else None


def _success(row):
    return (row["generation"]["error"] is None and row["operational_valid"]
            and row["exact_match"] is True)


def summarize(rows):
    result = {}
    for method in METHODS:
        subset = [row for row in rows if row["method"] == method.value]
        count = len(subset)
        ok = [r for r in subset if r["generation"]["error"] is None]
        retried = [r for r in subset if r["attempt_count"] > 1]
        syntax = sum(r["operational"]["syntax_valid"] for r in ok)
        schema = sum(r["operational"]["constraints_valid"] is True for r in ok)
        valid = sum(r["operational_valid"] and r["generation"]["error"] is None for r in subset)
        fully = sum(_success(r) for r in subset)
        scores = [r["semantic_score"] for r in ok]
        explicit_scores = [r["evaluation"]["explicit_field_score"] for r in ok]
        s = {
            "runs": count, "syntax_valid": syntax, "schema_valid": schema,
            "operational_valid": valid, "fully_correct": fully,
            "semantic_score_mean": _mean(scores), "scored_runs": sum(x is not None for x in scores),
            "explicit_field_score_mean": _mean(explicit_scores),
            "explicit_scored_runs": sum(x is not None for x in explicit_scores),
            "mean_latency_ms": _mean([r["engine_wall_ms"] for r in subset]),
            "mean_wall_ms": _mean([r["engine_wall_ms"] for r in subset]),
            "mean_engine_latency_ms": _mean([r["generation"]["latency_ms"] for r in subset]),
            "attempts": sum(r["generation"]["attempts"] for r in subset),
            "llm_calls": sum(r["attempt_count"] for r in subset),
            "retried_runs": len(retried),
            # Operational recovery, as in T3; references never trigger a retry.
            "recovered_by_retry": sum(r["operational_valid"] and r["generation"]["error"] is None for r in retried),
            "failed_after_retry": sum(not r["operational_valid"] or r["generation"]["error"] is not None for r in retried),
            "generation_failures": sum(r["generation"]["error"] is not None for r in subset),
            "evaluation_failures": sum(r["evaluation"]["status"] == "evaluation_error" for r in subset),
            "failures": count - valid,
            "measurement_audit_passed": all(r["measurement_audit"]["all_passed"] for r in subset),
        }
        for key in ("prompt_tokens", "completion_tokens"):
            s[key] = total_if_known([r["generation"][key] for r in subset])
        s["total_tokens"] = total_if_known([r["total_tokens"] for r in subset])
        for key in ("syntax_valid", "schema_valid", "operational_valid", "fully_correct"):
            s[key + "_rate"] = s[key] / count if count else None
        s["failure_rate"] = s["failures"] / count if count else None
        result[method.value] = s
    return result


def evaluate_runs(pending):
    rows = []
    for reference_case, raw in pending:
        row = dict(raw)
        if row["generation"]["error"] is not None:
            metrics = {"status": "generation_error", "semantic_score": None,
                       "exact_match": False, "explicit_field_score": None,
                       "explicit_field_count": None, "evaluation_errors": []}
            score = None
        else:
            scored, metrics = evaluate(row["generation"]["output"], reference_case)
            score = scored.semantic_score
        row.update(evaluation=metrics, semantic_score=score, exact_match=metrics["exact_match"])
        rows.append(row)
    return rows


def _versions():
    versions = {}
    for name in ("requests", "jsonschema", "python-dotenv", "pytest"):
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return versions


def run_suite(suite, client, config, folder, server, cases=None):
    """Inject a fake client only in tests; archive every request and audit."""
    check_protocol(config)
    selected = select_cases(load_cases() if cases is None else cases, suite)
    schema, grammar = get_schema(), load_grammar()
    recorder = RecordingClient(client)
    engine = GenerationEngine(client=recorder, max_attempts=MAX_ATTEMPTS)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)

    def write(name, value):
        (folder / name).write_text(value, encoding="utf-8")

    hashes = {name: sha256_file(ROOT / name) for name in SOURCES}
    for name in SOURCES:
        target = folder / "sources" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    manifest = {
        "run_id": folder.name, "suite": suite, "task": "json", "status": "running",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "planned_runs": len(selected) * len(METHODS), "completed_runs": 0,
        "case_ids": [c.case_id for c in selected], "prompt_version": PROMPT_VERSION,
        "warmup_generations": 0,
        "order": "case-major; method order rotated left by case_index modulo four",
        "configuration": {k: getattr(config, k) for k in ("model", *PROTOCOL)},
        "max_attempts": MAX_ATTEMPTS, "server": server,
        "python": platform.python_version(), "platform": platform.platform(),
        "package_versions": _versions(), "hashes": hashes, "json_schema": schema,
        "latency_protocol": "engine_wall_ms surrounds GenerationEngine.run; semantic evaluation and file writes excluded; M4 includes operational validations and retries",
        "reference_policy": "expected and context stripped; reference evaluation after all calls",
        "score_policy": "ten-field accuracy; invalid outputs zero, generation/evaluation errors null; fully_correct always requires successful operational generation",
        "explicit_field_policy": "macro mean of accuracy on non-null reference fields; null if no such fields; invalid outputs zero when defined",
    }

    def save_manifest():
        write("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    save_manifest()
    write("prompt_template.txt", build_prompt(TestCase("template", TaskType.JSON, "", None)))
    pending = []
    try:
        with (folder / "prompts.jsonl").open("x", encoding="utf-8") as prompts, \
             (folder / "generations.jsonl").open("x", encoding="utf-8") as generations, \
             (folder / "operational_runs.jsonl").open("x", encoding="utf-8") as operational:
            for index, reference_case in enumerate(selected):
                case = generation_view(reference_case)
                prompt = build_prompt(case)
                prompts.write(json.dumps({"case_id": case.case_id, "prompt_version": PROMPT_VERSION,
                                          "prompt": prompt}, ensure_ascii=False) + "\n")
                prompts.flush()
                offset = index % len(METHODS)
                for method in METHODS[offset:] + METHODS[:offset]:
                    recorder.attempts = []
                    def save_attempt(attempt, number):
                        generations.write(json.dumps({
                            "case_id": case.case_id, "method": method.value, "attempt": number,
                            "prompt_sha256": hashlib.sha256(attempt["prompt"].encode()).hexdigest(),
                            **attempt,
                        }, ensure_ascii=False) + "\n")
                        generations.flush()

                    start = time.perf_counter()
                    try:
                        result = engine.run(case, method, prompt, validate,
                                            json_schema=schema, grammar=grammar)
                    except BaseException:
                        # Preserve completed attempts of an interrupted M4 loop.
                        for number, attempt in enumerate(recorder.attempts, 1):
                            save_attempt(attempt, number)
                        raise
                    wall_ms = (time.perf_counter() - start) * 1000
                    # File writes never enter the common engine timing scope.
                    for number, attempt in enumerate(recorder.attempts, 1):
                        save_attempt(attempt, number)
                    record = {
                        "sequence": len(pending) + 1, "case_id": case.case_id, "method": method.value,
                        "generation": asdict(result.generation), "total_tokens": result.generation.total_tokens,
                        "operational": asdict(result.validation),
                        "operational_valid": result.generation.error is None and result.validation.valid,
                        "engine_wall_ms": wall_ms, "attempt_count": len(recorder.attempts),
                        "attempts": recorder.attempts,
                        "measurement_audit": audit_run(result.generation, recorder.attempts, method, wall_ms),
                    }
                    operational.write(json.dumps(record, ensure_ascii=False) + "\n")
                    operational.flush()
                    pending.append((reference_case, record))
                    if not record["measurement_audit"]["all_passed"]:
                        raise RuntimeError("Measurement audit failed; raw records preserved.")
                    print(f"{len(pending):03}/{manifest['planned_runs']} {case.case_id} "
                          f"{method.value}: attempts={result.generation.attempts}, "
                          f"error={result.generation.error!r}", flush=True)
        rows = evaluate_runs(pending)
        summary = summarize(rows)
        write("runs.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        write("summary.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        write("evaluations.json", json.dumps({
            "run_id": folder.name, "task": "json", "suite": suite,
            "planned_runs": manifest["planned_runs"], "completed_runs": len(rows),
            "total_client_calls": sum(r["attempt_count"] for r in rows),
            "summary": summary, "runs": rows,
        }, ensure_ascii=False, indent=2) + "\n")
        manifest.update(status="completed", completed_runs=len(rows),
                        measurement_audit_passed=all(r["measurement_audit"]["all_passed"] for r in rows))
    except BaseException as exc:
        manifest.update(status="interrupted", completed_runs=len(pending), failure_type=type(exc).__name__)
        raise
    finally:
        manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
        save_manifest()
    return folder


def run(suite):
    config = LLMConfig.from_env()
    check_protocol(config)
    server = preflight(config)
    started = datetime.now(timezone.utc)
    folder = RESULTS_DIR / f"json_{suite}_{started:%Y%m%dT%H%M%SZ}"
    return run_suite(suite, LLMClient(config), config, folder, server)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("smoke", "full"), default="smoke")
    args = parser.parse_args()
    try:
        print("RESULTS:", run(args.suite))
    except (RuntimeError, ValueError) as exc:
        parser.exit(2, f"Blocked: {exc}\n")


if __name__ == "__main__":
    main()
