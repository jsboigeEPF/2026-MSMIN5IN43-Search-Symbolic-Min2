"""Run the smoke (6 cases) or full (30 cases) T3 check through GenerationEngine.

    python -m src.check_config_live --suite smoke   (24 runs)
    python -m src.check_config_live --suite full    (120 runs)

Same protocol as the T2 check (src/check_dsl_live.py): same local server,
model and parameters, no warm-up, rotated method order, references removed
from generation inputs. Detailed analysis happens after all generations.
"""

import argparse
import hashlib
import json
import platform
import statistics
import time
from collections import Counter
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path

from src.check_dsl_live import RecordingClient, audit_run, preflight, total_if_known
from src.contracts import GenerationMethod, TaskType, TestCase
from src.llm import LLMClient, LLMConfig
from src.methods import GenerationEngine
from src.tasks.config_task import CONFIG_SCHEMA, build_prompt, load_grammar
from src.validators.z3_validator import ROOT, analyze, solver_timeout_ms, validate


METHODS = tuple(GenerationMethod)
MAX_ATTEMPTS = 3
# Generation parameters used for T2 (docs/T2_RESULTS.md).
PROTOCOL = {"temperature": 0.0, "seed": 42, "max_tokens": 512, "timeout": 120.0}
SOURCES = (
    "src/contracts.py", "src/llm.py", "src/methods.py", "src/check_dsl_live.py",
    "src/tasks/config_task.py", "src/validators/z3_validator.py",
    "src/grammars/config.gbnf", "data/config_cases.json", "data/catalog.json",
    "src/check_config_live.py",
)


def check_protocol(config):
    """Refuse to run with parameters that differ from the shared protocol."""
    wrong = {k: getattr(config, k) for k, v in PROTOCOL.items() if getattr(config, k) != v}
    if wrong:
        raise ValueError(f"Parameters differ from the T2 protocol {PROTOCOL}: {wrong}. "
                         "Check your .env file.")


def load_cases(suite):
    rows = json.loads((ROOT / "data/config_cases.json").read_text(encoding="utf-8"))
    cases = [TestCase(**{**row, "task": TaskType(row["task"])}) for row in rows]
    return cases[:6] if suite == "smoke" else cases


def public_case(case):
    """The case given to the engine: no expected answer, no private tags."""
    return replace(case, expected=None,
                   context={"requirements": case.context.get("requirements")})


def generate_runs(cases, client, stream=None):
    """Run the four methods on every case. Only engine.run is timed."""
    recorder = RecordingClient(client)
    engine = GenerationEngine(client=recorder, max_attempts=MAX_ATTEMPTS)
    grammar = load_grammar()
    pending = []
    for index, case in enumerate(cases):
        generation_case = public_case(case)
        prompt = build_prompt(generation_case)
        offset = index % len(METHODS)
        for method in METHODS[offset:] + METHODS[:offset]:
            recorder.attempts = []
            start = time.perf_counter()
            result = engine.run(generation_case, method, prompt, validate,
                                json_schema=CONFIG_SCHEMA, grammar=grammar)
            wall_ms = (time.perf_counter() - start) * 1000
            record = {
                "sequence": len(pending) + 1, "case_id": case.case_id,
                "request": case.prompt, "method": method.value,
                "generation": asdict(result.generation),
                "total_tokens": result.generation.total_tokens,
                "validation": asdict(result.validation),
                "operational_valid": (result.generation.error is None
                                      and result.validation.valid),
                "engine_wall_ms": wall_ms, "attempts": recorder.attempts,
                "measurement_audit": audit_run(result.generation, recorder.attempts,
                                               method, wall_ms),
            }
            if stream is not None:  # raw record kept even if the run is interrupted
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                stream.flush()
            pending.append((case, record))
            print(f"{len(pending):03}/{len(cases) * len(METHODS)} {case.case_id} "
                  f"{method.value}: attempts={result.generation.attempts}, "
                  f"error={result.generation.error!r}", flush=True)
    return pending


def classify(generation, case):
    """Details of one generation; a generation error is never a valid answer."""
    if generation["error"] is not None:
        return {"status": "generation_error", "structure_valid": None, "refusal": None,
                "solver_status": None, "feasibility": None, "violations": [],
                "skipped": [], "total_price": None, "validation_ms": None}
    return analyze(generation["output"], public_case(case))[1]


def evaluate_runs(pending):
    """Add the analysis and the reference labels after all generations."""
    evaluated = []
    for case, record in pending:
        record = dict(record)
        details = classify(record["generation"], case)
        record["details"] = details
        record["expected_feasible"] = case.expected["feasible"]
        record["evaluable"] = case.expected["feasible"] is not None
        if details["status"] == "unknown":
            record["operational_valid"] = False
        record["attempt_statuses"] = [classify(a["generation"], case)["status"]
                                      for a in record["attempts"]]
        evaluated.append(record)
    return evaluated


def _mean(values):
    known = [v for v in values if v is not None]
    return statistics.mean(known) if known else None


def _rate(count, total):
    return count / total if total else None


def method_summary(rows):
    """Statistics of one group of runs of a single method."""
    n = len(rows)
    status = Counter(r["details"]["status"] for r in rows)
    ok = [r for r in rows if r["generation"]["error"] is None]
    syntax = sum(r["validation"]["syntax_valid"] for r in ok)
    structure = sum(r["details"]["structure_valid"] is True for r in ok)
    constraints = sum(r["operational_valid"] for r in rows)
    scores = [r["validation"]["semantic_score"] if r["generation"]["error"] is None else None
              for r in rows]
    # A run counts once per violated constraint code.
    violations = Counter(code for r in rows for code in set(r["details"]["violations"]))
    generations = [r["generation"] for r in rows]
    retried = [r for r in rows if len(r["attempts"]) > 1]
    return {
        "runs": n,
        "syntax_valid": syntax, "syntax_rate": _rate(syntax, n),
        "structure_valid": structure, "structure_rate": _rate(structure, n),
        "constraints_satisfied": constraints, "constraint_rate": _rate(constraints, n),
        "valid_configurations": status["valid"],
        "invalid_configurations": status["invalid_configuration"],
        "correct_refusals": status["correct_refusal"],
        "wrong_refusals": status["wrong_refusal"],
        "solver_unknown": status["unknown"],
        "evaluation_errors": status["evaluation_error"],
        "generation_errors": status["generation_error"],
        "mean_semantic_score": _mean(scores),
        "scored_runs": sum(s is not None for s in scores),
        "mean_engine_latency_ms": _mean([g["latency_ms"] for g in generations]),
        "mean_wall_ms": _mean([r["engine_wall_ms"] for r in rows]),
        "prompt_tokens": total_if_known([g["prompt_tokens"] for g in generations]),
        "completion_tokens": total_if_known([g["completion_tokens"] for g in generations]),
        "total_tokens": total_if_known([r["total_tokens"] for r in rows]),
        "attempts": sum(g["attempts"] for g in generations),
        "llm_calls": sum(len(r["attempts"]) for r in rows),
        "retried_runs": len(retried),
        "recovered_by_retry": sum(r["operational_valid"] for r in retried),
        "failed_after_retry": sum(not r["operational_valid"] for r in retried),
        "violations": dict(violations.most_common()),
        "measurement_audit_passed": all(r["measurement_audit"]["all_passed"] for r in rows),
    }


def summarize(rows):
    """Main rates use evaluable cases; invalid requirements are kept apart."""
    groups = {
        "evaluable": [r for r in rows if r["evaluable"]],
        "feasible": [r for r in rows if r["expected_feasible"] is True],
        "infeasible": [r for r in rows if r["expected_feasible"] is False],
        "invalid_requirements": [r for r in rows if not r["evaluable"]],
    }
    return {
        name: {m.value: method_summary([r for r in group if r["method"] == m.value])
               for m in METHODS}
        for name, group in groups.items() if group
    }


def _show(value, digits=3):
    if value is None:
        return "n/d"
    return f"{value:.{digits}f}" if isinstance(value, float) else str(value)


def _example(title, rows, status):
    found = next((r for r in rows if r["details"]["status"] == status), None)
    if found is None:
        return [f"### {title}", "", "Aucun exemple observé dans cette série.", ""]
    return [
        f"### {title}", "",
        f"{found['case_id']}, méthode `{found['method']}` : {found['request']}", "",
        "```json", found["generation"]["output"], "```", "",
        "Erreurs : " + ("; ".join(found["validation"]["errors"]) or "aucune"), "",
    ]


def render_report(rows, summary, manifest):
    """Markdown synthesis built only from the measured records."""
    main = summary["evaluable"]
    lines = [
        f"# T3 — Rapport de la série `{manifest['suite']}`", "",
        f"Début (UTC) : {manifest['started_utc']}. Modèle annoncé : "
        f"`{manifest['configuration']['model']}`. Détails : `manifest.json`.", "",
        f"## Cas évaluables ({next(iter(main.values()))['runs']} par méthode)", "",
        "| Métrique | " + " | ".join(m.value for m in METHODS) + " |",
        "|---|" + "---:|" * len(METHODS),
    ]
    keys = [k for k in next(iter(main.values())) if k not in ("violations",)]
    for key in keys:
        lines.append(f"| {key} | " + " | ".join(_show(main[m.value][key]) for m in METHODS) + " |")
    lines += ["", "## Contraintes violées (nombre d'exécutions)", ""]
    for method in METHODS:
        counts = main[method.value]["violations"]
        text = ", ".join(f"{code} : {count}" for code, count in counts.items()) or "aucune"
        lines.append(f"- `{method.value}` : {text}")
    for name in ("feasible", "infeasible", "invalid_requirements"):
        if name in summary:
            lines += ["", f"## Groupe `{name}`", "",
                      "| Méthode | exécutions | satisfaites | refus justifiés | refus injustifiés "
                      "| erreurs d'évaluation | appels LLM |", "|---|" + "---:|" * 6]
            for method in METHODS:
                s = summary[name][method.value]
                lines.append(f"| {method.value} | {s['runs']} | {s['constraints_satisfied']} | "
                             f"{s['correct_refusals']} | {s['wrong_refusals']} | "
                             f"{s['evaluation_errors']} | {s['llm_calls']} |")
    evaluable = [r for r in rows if r["evaluable"]]
    lines += ["", "## Exemples réels", ""]
    lines += _example("Configuration correcte", evaluable, "valid")
    lines += _example("JSON correct mais configuration invalide", evaluable, "invalid_configuration")
    lines += _example("Refus justifié", evaluable, "correct_refusal")
    lines += _example("Refus injustifié", evaluable, "wrong_refusal")
    lines += ["## Tentatives de M4", ""]
    for r in evaluable:
        if r["method"] == "post_validation" and len(r["attempts"]) > 1:
            lines.append(f"- {r['case_id']} : " + " → ".join(r["attempt_statuses"]))
    if lines[-1] == "":
        lines.append("Aucune nouvelle tentative sur les cas évaluables.")
    lines += ["", "Ce rapport est généré automatiquement ; l'interprétation est rédigée "
              "dans `docs/T3_RESULTS.md`.", ""]
    return "\n".join(lines)


def run_suite(suite, client, config, folder, server):
    """Generate, evaluate and save one series into a new directory."""
    cases = load_cases(suite)
    folder.mkdir(parents=True, exist_ok=False)

    def write(name, text):
        (folder / name).write_text(text, encoding="utf-8")

    manifest = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "kind": "real_local_T3_check", "suite": suite,
        "case_ids": [c.case_id for c in cases], "planned_runs": len(cases) * len(METHODS),
        "warmup_generations": 0, "max_attempts": MAX_ATTEMPTS,
        "order": "case-major; method order rotated left by case_index modulo four",
        "configuration": {k: getattr(config, k) for k in ("model", *PROTOCOL)},
        "z3_timeout_ms": solver_timeout_ms(), "server": server,
        "python": platform.python_version(), "platform": platform.platform(),
        "json_schema": CONFIG_SCHEMA,
        "source_sha256": {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
                          for n in SOURCES},
        "latency": {
            "engine_latency_ms": "M1-M3: client HTTP call; M4: generation loop with validations",
            "engine_wall_ms": "GenerationEngine.run wall time for all methods; excludes the "
                              "later analysis and file writes",
        },
    }
    write("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    write("prompt_template.txt", build_prompt(
        TestCase("template", TaskType.CONFIG, "", None, {"requirements": {}})))
    write("runner_source.py", Path(__file__).read_text(encoding="utf-8"))
    with (folder / "generations.jsonl").open("x", encoding="utf-8") as stream:
        pending = generate_runs(cases, client, stream)
    rows = evaluate_runs(pending)
    summary = summarize(rows)
    write("runs.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    write("summary.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    write("REPORT.md", render_report(rows, summary, manifest))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("smoke", "full"), default="smoke")
    args = parser.parse_args()
    config = LLMConfig.from_env()
    try:
        check_protocol(config)
        server = preflight(config)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Run refused, no result written: {exc}")
    started = datetime.now(timezone.utc)
    folder = ROOT / "results" / f"t3_{args.suite}_{started:%Y%m%dT%H%M%SZ}"
    summary = run_suite(args.suite, LLMClient(config), config, folder, server)
    print(json.dumps(summary["evaluable"], ensure_ascii=False, indent=2))
    print("RESULTS:", folder)


if __name__ == "__main__":
    main()
