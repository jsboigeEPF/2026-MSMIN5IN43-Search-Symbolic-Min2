"""Run the smoke (6 cases) or full (30 cases) T2 check through GenerationEngine.

No warm-up generations, parameter tuning or semantic retries. References are
removed from generation inputs and evaluated only after all runs finish.
"""
import argparse
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import statistics
import time
from urllib.parse import urlsplit

import requests

from src.contracts import GenerationMethod, TaskType, TestCase
from src.llm import LLMClient, LLMConfig
from src.methods import GenerationEngine
from src.tasks.dsl_task import QUERY_SCHEMA, build_prompt, load_grammar
from src.validators.dsl_validator import ROOT, evaluate, validate as validate_operational

CASE_IDS = ('DSL-002', 'DSL-005', 'DSL-006', 'DSL-015', 'DSL-016', 'DSL-022')
METHODS = tuple(GenerationMethod)


def total_if_known(values):
    """Unknown usage on any attempt makes that cumulative count unknown."""
    return None if any(v is None for v in values) else sum(values)


class RecordingClient:
    """Observe calls to the existing client without changing requests."""
    def __init__(self, client):
        self.client = client
        self.attempts = []

    def generate(self, prompt, **kwargs):
        result = self.client.generate(prompt, **kwargs)
        self.attempts.append({
            'prompt': prompt,
            'json_schema': kwargs.get('json_schema'),
            'grammar_sha256': (hashlib.sha256(kwargs['grammar'].encode()).hexdigest()
                               if kwargs.get('grammar') else None),
            'generation': asdict(result),
        })
        return result


def audit_run(generation, attempts, method, wall_ms):
    """Compare engine aggregates with the unmodified client's actual calls."""
    records = [a['generation'] for a in attempts]
    prompt_tokens = total_if_known([a['prompt_tokens'] for a in records])
    completion_tokens = total_if_known([a['completion_tokens'] for a in records])
    client_ms = sum(a['latency_ms'] for a in records)
    checks = {
        'attempts_match': generation.attempts == len(records),
        'prompt_tokens_match': generation.prompt_tokens == prompt_tokens,
        'completion_tokens_match': generation.completion_tokens == completion_tokens,
        'total_tokens_match': generation.total_tokens == total_if_known([prompt_tokens, completion_tokens]),
        'latency_scope_consistent': (generation.latency_ms >= client_ms
                                     if method == GenerationMethod.POST_VALIDATION
                                     else generation.latency_ms == client_ms),
        'wall_encloses_engine_latency': wall_ms >= generation.latency_ms,
    }
    return {'checks': checks, 'all_passed': all(checks.values()),
            'client_latency_sum_ms': client_ms,
            'engine_minus_client_ms': generation.latency_ms - client_ms}


def preflight(config):
    address = urlsplit(config.base_url)
    if (address.scheme != 'http' or address.hostname not in ('127.0.0.1', 'localhost')
            or address.port != 8080 or address.username or address.password
            or address.path.rstrip('/') != '/v1' or address.query or address.fragment):
        raise ValueError('This check is restricted to the requested local server on port 8080.')
    origin = f'{address.scheme}://{address.netloc}'
    headers = {'Authorization': 'Bearer ' + config.api_key} if config.api_key else {}
    responses = {}
    for name in ('health', 'v1/models', 'props'):
        response = requests.get(origin + '/' + name, headers=headers, timeout=10)
        response.raise_for_status()
        responses[name] = response.json()
    model_ids = [item['id'] for item in responses['v1/models'].get('data', [])]
    if config.model != 'qwen2.5-1.5b-instruct' or config.model not in model_ids:
        raise ValueError('Requested Qwen model is not the model advertised by the server.')
    props = responses['props']
    return {
        'health': responses['health'], 'models': responses['v1/models'].get('data', []),
        'model_filename': Path(props.get('model_path', '')).name,
        'model_alias': props.get('model_alias'), 'build_info': props.get('build_info'),
        'total_slots': props.get('total_slots'),
        'server_defaults': props.get('default_generation_settings'),
    }


def mean_available(rows, metric):
    values = [r['evaluation'][metric] for r in rows if r['evaluation'][metric] is not None]
    return statistics.mean(values) if values else None


def select_cases(rows, suite):
    by_id = {row['case_id']: row for row in rows}
    ids = CASE_IDS if suite == 'smoke' else tuple(f'DSL-{i:03}' for i in range(1, 31))
    return [TestCase(**{**by_id[i], 'task': TaskType.DSL}) for i in ids]


def summarize(rows):
    summary = {}
    for method in METHODS:
        subset = [r for r in rows if r['method'] == method.value]
        scores = [r['semantic_score'] for r in subset if r['semantic_score'] is not None]
        f1s = [r['evaluation']['f1'] for r in subset if r['evaluation']['f1'] is not None]
        summary[method.value] = {
            'runs': len(subset),
            'syntax_valid': sum(r['operational']['syntax_valid'] for r in subset),
            'operational_valid': sum(r['operational_valid'] for r in subset),
            'semantic_valid': sum(r['generation']['error'] is None
                                  and r['evaluation']['semantic_valid'] is True for r in subset),
            'exact_match': sum(r['evaluation']['exact_match'] is True for r in subset),
            'mean_semantic_score': statistics.mean(scores) if scores else None,
            'scored_runs': len(scores),
            'mean_f1': statistics.mean(f1s) if f1s else None,
            'f1_available_runs': len(f1s),
            'mean_precision': mean_available(subset, 'precision'),
            'precision_available_runs': sum(r['evaluation']['precision'] is not None for r in subset),
            'mean_recall': mean_available(subset, 'recall'),
            'recall_available_runs': sum(r['evaluation']['recall'] is not None for r in subset),
            'conditions_equivalent': sum(r['evaluation']['conditions_equivalent'] is True for r in subset),
            'mean_engine_latency_ms': statistics.mean(r['generation']['latency_ms'] for r in subset),
            'mean_wall_ms': statistics.mean(r['engine_wall_ms'] for r in subset),
            'prompt_tokens': total_if_known([r['generation']['prompt_tokens'] for r in subset]),
            'completion_tokens': total_if_known([r['generation']['completion_tokens'] for r in subset]),
            'total_tokens': total_if_known([r['total_tokens'] for r in subset]),
            'attempts': sum(r['generation']['attempts'] for r in subset),
            'generation_errors': sum(r['generation']['error'] is not None for r in subset),
            'evaluation_errors': sum(r['evaluation']['status'] == 'evaluation_error' for r in subset),
            'measurement_audit_passed': all(r['measurement_audit']['all_passed'] for r in subset),
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', choices=('smoke', 'full'), default='smoke')
    parser.add_argument('--output-dir', type=Path, help='New directory inside results/; never overwritten')
    args = parser.parse_args()
    rows = json.loads((ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8'))
    cases = select_cases(rows, args.suite)
    planned = len(cases) * len(METHODS)
    config = LLMConfig.from_env()
    server = preflight(config)
    grammar = load_grammar()
    started = datetime.now(timezone.utc)
    folder = args.output_dir or ROOT / 'results' / ('t2_' + args.suite + '_' + started.strftime('%Y%m%dT%H%M%SZ'))
    folder = folder.resolve()
    if not folder.is_relative_to((ROOT / 'results').resolve()):
        raise ValueError('Results must stay inside the project results/ directory.')
    folder.mkdir(parents=True, exist_ok=False)
    source_paths = ['src/contracts.py', 'src/llm.py', 'src/methods.py',
                    'src/tasks/dsl_task.py', 'src/validators/dsl_validator.py',
                    'src/grammars/products.lark', 'src/grammars/products.gbnf',
                    'data/dsl_cases.json', 'data/catalog.json', 'src/check_dsl_live.py']
    manifest = {
        'started_utc': started.isoformat(), 'kind': 'real_local_T2_check',
        'case_ids': [c.case_id for c in cases], 'suite': args.suite, 'planned_runs': planned, 'warmup_generations': 0,
        'order': 'case-major; method order rotated left by case_index modulo four',
        'configuration': {k: getattr(config, k) for k in
                          ('model', 'timeout', 'max_tokens', 'temperature', 'seed')},
        'server': server, 'python': platform.python_version(),
        'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                          for name in source_paths},
        'latency': {
            'engine_latency_ms': 'M1-M3: client HTTP call; M4: generation loop including all validations',
            'engine_wall_ms': 'Uniform GenerationEngine.run wall time; includes operational validation and M2 unwrapping; excludes reference evaluation and file writes',
            'client_latency_sum_ms': 'Sum of per-attempt LLMClient.generate latency, including HTTP and response processing',
        },
    }
    (folder / 'prompt_template.txt').write_text(build_prompt(replace(cases[0], prompt='', expected=None, context={})), encoding='utf-8')
    (folder / 'runner_source.py').write_text(Path(__file__).read_text(encoding='utf-8'), encoding='utf-8')
    (folder / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    client = RecordingClient(LLMClient(config))
    engine = GenerationEngine(client=client, max_attempts=3)
    pending = []
    with (folder / 'generations.jsonl').open('x', encoding='utf-8') as stream:
        for index, case in enumerate(cases):
            # Neither the engine nor its validator receives the reference data.
            generation_case = replace(case, expected=None, context={})
            prompt = build_prompt(generation_case)
            offset = index % len(METHODS)
            order = METHODS[offset:] + METHODS[:offset]
            for method in order:
                client.attempts = []
                start = time.perf_counter()
                result = engine.run(generation_case, method, prompt, validate_operational,
                                    json_schema=QUERY_SCHEMA, grammar=grammar)
                wall_ms = (time.perf_counter() - start) * 1000
                record = {
                    'sequence': len(pending) + 1, 'case_id': case.case_id,
                    'request': case.prompt, 'method': method.value,
                    'generation': asdict(result.generation), 'total_tokens': result.generation.total_tokens,
                    'operational': asdict(result.validation), 'operational_valid': result.validation.valid,
                    'engine_wall_ms': wall_ms, 'attempts': client.attempts,
                    'measurement_audit': audit_run(result.generation, client.attempts, method, wall_ms),
                }
                stream.write(json.dumps(record, ensure_ascii=False) + '\n')
                stream.flush()
                pending.append((case, record))
                print(f"{len(pending):03}/{planned} {case.case_id} {method.value}: "
                      f"attempts={result.generation.attempts}, error={result.generation.error!r}", flush=True)
    evaluated = []
    # No experimental annotation is read until all generation calls have ended.
    for case, record in pending:
        evaluation, metrics = evaluate(record['generation']['output'], case)
        record['evaluation'] = metrics
        record['semantic_score'] = (evaluation.semantic_score
                                    if record['generation']['error'] is None else None)
        evaluated.append(record)
    supported = [r for r in evaluated if r['evaluation']['include_in_supported_metrics'] is True]
    clarification = [r for r in evaluated if r['evaluation']['status'] == 'unsupported']
    groups = {'supported': supported,
              'development_6': [r for r in supported if r['case_id'] in CASE_IDS],
              'complementary_22': [r for r in supported if r['case_id'] not in CASE_IDS],
              'clarification': clarification}
    report = {
        'completed_utc': datetime.now(timezone.utc).isoformat(),
        'planned_runs': planned, 'completed_runs': len(evaluated),
        'total_client_calls': sum(len(r['attempts']) for r in evaluated),
        'summary': summarize(supported),
        'group_summaries': {name: summarize(group) for name, group in groups.items() if group},
        'runs': evaluated,
    }
    (folder / 'evaluations.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('RESULTS:', folder, flush=True)
    print(json.dumps(report['summary'], ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
