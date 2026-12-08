"""Strict adapters for immutable real archives. No LLM client is imported."""
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path

from .metrics import METHODS, historical_summary, total

ROOT = Path(__file__).resolve().parents[2]
# Explicit scientific decisions, never inferred from folder modification times.
FINAL_RUNS = {
    'json': 'json_full_20261206T133044Z',
    'dsl': 't2_full_20261204T171906Z',
    'config': 't3_full_20261205T235341Z',
}
EXPERIMENTS = {
    'json_smoke_20261206T124436Z': ('json', 'V1', 'smoke'),
    'json_full_20261206T125308Z': ('json', 'V1', 'full'),
    'json_smoke_20261206T130755Z': ('json', 'V2', 'smoke'),
    'json_smoke_20261206T132000Z': ('json', 'V3', 'smoke'),
    'json_full_20261206T133044Z': ('json', 'V3', 'full'),
    't2_local_20261204T155540Z': ('dsl', 'V1', 'smoke'),
    't2_smoke_20261204T164615Z': ('dsl', 'V2', 'smoke'),
    't2_full_20261204T164643Z': ('dsl', 'V2', 'full'),
    't2_smoke_20261204T171843Z': ('dsl', 'V3', 'smoke'),
    't2_full_20261204T171906Z': ('dsl', 'V3', 'full'),
    't3_smoke_20261205T235155Z': ('config', 'V1', 'smoke'),
    't3_full_20261205T235341Z': ('config', 'V1', 'full'),
    't3_smoke_20261206T001757Z': ('config', 'V2', 'smoke'),
    't3_smoke_20261206T002346Z': ('config', 'V3', 'smoke'),
    't3_full_20261206T002841Z': ('config', 'V3', 'full'),
}


class ArchiveError(ValueError):
    """An archive cannot safely be used as experimental evidence."""


def _require(condition, message):
    if not condition:
        raise ArchiveError(message)


def _object(pairs):
    obj = {}
    for key, value in pairs:
        _require(key not in obj, 'Duplicate JSON key: '+key)
        obj[key] = value
    return obj


def _read(path, jsonl=False):
    try:
        def parse(s):
            return json.loads(s, object_pairs_hook=_object,
                              parse_constant=lambda value: (_ for _ in ()).throw(ArchiveError('Non-finite JSON: '+value)))
        text = path.read_text(encoding='utf-8')
        return [parse(line) for line in text.splitlines()] if jsonl else parse(text)
    except (OSError, ValueError, TypeError) as exc:
        raise ArchiveError(f'{path.name}: {exc}') from exc


def _equal(actual, expected, context):
    if isinstance(expected, dict):
        _require(isinstance(actual, dict) and actual.keys() == expected.keys(), context+': inconsistent keys')
        for k, v in expected.items():
            _equal(actual[k], v, context+'.'+k)
    elif isinstance(expected, list):
        _require(isinstance(actual, list) and len(actual) == len(expected), context+': inconsistent list')
        for i, (a, b) in enumerate(zip(actual, expected)):
            _equal(a, b, context+f'[{i}]')
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        _require(isinstance(actual, (int, float)) and not isinstance(actual, bool) and math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-8), context+': numeric mismatch')
    else:
        _require(type(actual) is type(expected) and actual == expected, context+': mismatch')


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass
class Experiment:
    run_id: str
    task: str
    version: str
    suite: str
    manifest: dict
    records: list
    report: dict
    verification: dict

    @property
    def provenance(self):
        return {'run_id': self.run_id, 'task': self.task, 'version': self.version,
                'suite': self.suite, 'manifest': self.manifest, 'verification': self.verification}


def _audit(row):
    g = row['generation']; attempts = row['attempts']
    _require(isinstance(attempts, list) and 1 <= len(attempts) <= 3, 'Invalid attempt list')
    _require(row['method'] == 'post_validation' or len(attempts) == 1, 'Retries outside M4')
    for a in attempts:
        _require(isinstance(a['prompt'], str) and isinstance(a['generation']['output'], str), 'Missing exact prompt/output')
    _require(g['attempts'] == len(attempts), 'Attempt aggregate mismatch')
    for key in ('prompt_tokens', 'completion_tokens'):
        for a in attempts:
            v = a['generation'][key]
            _require(v is None or (type(v) is int and v >= 0), 'Invalid token count')
        _equal(g[key], total(a['generation'][key] for a in attempts), key)
    _equal(row['total_tokens'], total([g['prompt_tokens'], g['completion_tokens']]), 'total_tokens')
    client_ms = sum(a['generation']['latency_ms'] for a in attempts)
    _require(all(a['generation']['latency_ms'] >= 0 for a in attempts) and row['engine_wall_ms'] >= g['latency_ms'] >= client_ms, 'Invalid latency scopes')
    _require(row['method'] == 'post_validation' or g['latency_ms'] == client_ms, 'Client latency mismatch')
    checks = {'attempts_match': True, 'prompt_tokens_match': True, 'completion_tokens_match': True,
              'total_tokens_match': True, 'latency_scope_consistent': True, 'wall_encloses_engine_latency': True}
    _equal(row['measurement_audit'], {'checks': checks, 'all_passed': True,
           'client_latency_sum_ms': client_ms, 'engine_minus_client_ms': g['latency_ms']-client_ms}, 'measurement_audit')
    # T2 M2 returns an unwrapped DSL query; raw JSON is preserved in attempts.
    if row['method'] != 'structured' or 'evaluation' not in row or 'include_in_supported_metrics' not in row['evaluation']:
        _equal(g['output'], attempts[-1]['generation']['output'], 'final raw output')
    if g['error'] is not None:
        _require(not row['operational_valid'], 'Generation error counted valid')


def _json_adapter(row, reference):
    from src.validators.json_validator import _same_value
    e = row['evaluation']; g = row['generation']
    d = dict(primary=True, group='standard', status=e['status'],
             semantic_score=row['semantic_score'], explicit_field_score=e['explicit_field_score'],
             strict_success=g['error'] is None and row['operational_valid'] and row['exact_match'] is True,
             exact_match=e['exact_match'], structure_valid=row['operational']['constraints_valid'])
    d.update(null_total=sum(v is None for v in reference.values()),
             provided_total=sum(v is not None for v in reference.values()),
             null_analyzed=0, provided_analyzed=0, hallucinations=0, provided_correct=0, provided_erased=0)
    d['field_errors'] = []; d['hallucinated_fields'] = []; d['lost_fields'] = []
    if row['operational_valid'] and g['error'] is None:
        obj = json.loads(g['output'])
        for field, value in reference.items():
            if not _same_value(field, obj[field], value):
                d['field_errors'].append(field)
            if value is None:
                d['null_analyzed'] += 1
                if obj[field] is not None:
                    d['hallucinations'] += 1; d['hallucinated_fields'].append(field)
            else:
                d['provided_analyzed'] += 1
                d['provided_correct'] += int(_same_value(field, obj[field], value))
                if obj[field] is None:
                    d['provided_erased'] += 1; d['lost_fields'].append(field)
        d['all_null_output'] = all(v is None for v in obj.values())
    else:
        d['all_null_output'] = None
    if len(row['attempts']) > 1:
        from src.contracts import TestCase, TaskType
        from src.validators.json_validator import evaluate
        first = row['attempts'][0]['generation']
        _, metrics = evaluate(first['output'], TestCase(row['case_id'], TaskType.JSON, '', reference))
        d['first_strict_success'] = first['error'] is None and metrics['exact_match'] is True
    return d


def _dsl_adapter(row, case):
    e = row['evaluation']; primary = e['include_in_supported_metrics'] is True
    d = dict(primary=primary, group='search' if primary else 'clarification', status=e['status'],
             semantic_score=row['semantic_score'], strict_success=(row['generation']['error'] is None and row['operational_valid'] and e['semantic_valid'] is True) if primary else None,
             f1=e['f1'], precision=e['precision'], recall=e['recall'], conditions_equivalent=e['conditions_equivalent'],
             exact_match=e['exact_match'], structure_valid=row['operational']['constraints_valid'])
    if len(row['attempts']) > 1:
        from src.contracts import TestCase, TaskType
        from src.validators.dsl_validator import evaluate
        first = row['attempts'][0]['generation']
        _, metrics = evaluate(first['output'], TestCase(**{**case, 'task': TaskType.DSL}))
        d['first_strict_success'] = first['error'] is None and metrics['semantic_valid'] is True
    return d


def _config_adapter(row):
    e = row['details']; primary = row['evaluable']
    return dict(primary=primary, group=('feasible' if row['expected_feasible'] is True else 'infeasible') if primary else 'invalid_requirements',
                status=e['status'], semantic_score=row['validation']['semantic_score'],
                structure_valid=e['structure_valid'], violations=e['violations'],
                expected_feasible=row['expected_feasible'],
                strict_success=(row['generation']['error'] is None and row['operational_valid'] and e['status'] in ('valid', 'correct_refusal')) if primary else None,
                first_strict_success=row['attempt_statuses'][0] in ('valid', 'correct_refusal'))


def _normalize(row, task, run_id, version, suite, cases):
    d = {k: None for k in ('explicit_field_score', 'f1', 'precision', 'recall', 'conditions_equivalent',
                          'exact_match', 'null_total', 'provided_total', 'null_analyzed', 'provided_analyzed',
                          'hallucinations', 'provided_correct', 'provided_erased', 'first_strict_success')}
    d.update({'json': lambda: _json_adapter(row, cases[row['case_id']]['expected']),
              'dsl': lambda: _dsl_adapter(row, cases[row['case_id']]),
              'config': lambda: _config_adapter(row)}[task]())
    g = row['generation']; operational = row['validation' if task == 'config' else 'operational']
    retried = len(row['attempts']) > 1
    first_operational = None
    if retried:
        if task == 'config':
            first_operational = row['attempt_statuses'][0] in ('valid', 'correct_refusal')
        else:
            from src.contracts import TestCase, TaskType
            if task == 'json':
                from src.validators.json_validator import validate
            else:
                from src.validators.dsl_validator import validate
            first = row['attempts'][0]['generation']
            first_operational = first['error'] is None and validate(first['output'], TestCase('public', TaskType(task), '', None)).valid
    d.update(request=cases[row['case_id']]['prompt'],
             public_requirements=cases[row['case_id']].get('context', {}).get('requirements') if task == 'config' else None,
             run_id=run_id, task=task, version=version, suite=suite, case_id=row['case_id'], method=row['method'],
             syntax_valid=operational['syntax_valid'] if g['error'] is None else False,
             operational_valid=row['operational_valid'] and g['error'] is None,
             prompt_tokens=g['prompt_tokens'], completion_tokens=g['completion_tokens'], total_tokens=row['total_tokens'],
             wall_ms=row['engine_wall_ms'], engine_ms=g['latency_ms'], llm_calls=len(row['attempts']),
             retried=retried, operational_recovery=retried and not first_operational and row['operational_valid'],
             semantic_recovery=retried and d['primary'] and d['first_strict_success'] is False and d['strict_success'] is True,
             retry_failed=retried and not row['operational_valid'], generation_error=g['error'],
             evaluation_error=d['status'] == 'evaluation_error', archive_record=row)
    if g['error'] is not None:
        _require(d['strict_success'] is not True, 'Generation error counted semantically correct')
    return d


def load_experiment(run_id, root=ROOT):
    """Load exactly the requested registered run, or fail; never choose a fallback."""
    _require(run_id in EXPERIMENTS, 'Unregistered experiment: '+run_id)
    root = Path(root); task, version, suite = EXPERIMENTS[run_id]; folder = root/'results'/run_id
    try:
        manifest = _read(folder/'manifest.json')
        _require(manifest.get('run_id', run_id) == run_id and manifest.get('task', task) == task, 'Manifest identity mismatch')
        _require(manifest.get('suite', suite) == suite, 'Manifest suite mismatch')
        _require(manifest.get('status', 'completed') == 'completed', 'Archive is not completed')
        cases_list = _read(root/'data'/({'json': 'json_cases.json', 'dsl': 'dsl_cases.json', 'config': 'config_cases.json'}[task]))
        cases = {c['case_id']: c for c in cases_list}
        hashes = manifest.get('hashes', manifest.get('source_sha256', {}))
        data_name = 'data/'+{'json': 'json_cases.json', 'dsl': 'dsl_cases.json', 'config': 'config_cases.json'}[task]
        _require(data_name in hashes and _sha(root/data_name) == hashes[data_name], 'Reference dataset hash mismatch')
        for name, digest in hashes.items():
            if name.startswith('data/'):
                _require(_sha(root/name) == digest, 'Public data/schema hash mismatch: '+name)
        if task in ('json', 'dsl'):
            validator = 'src/validators/'+('json_validator.py' if task == 'json' else 'dsl_validator.py')
            _require(_sha(root/validator) == hashes[validator], 'Post-hoc validator source hash mismatch')
        if task == 'config':
            rows = _read(folder/'runs.jsonl', True); report = _read(folder/'summary.json')
        else:
            exported = _read(folder/'evaluations.json'); rows = exported['runs']; report = exported['summary']
            _require(exported['completed_runs'] == exported['planned_runs'] == len(rows), 'Incomplete evaluations export')
        _require(type(manifest['planned_runs']) is int and len(rows) == manifest['planned_runs'], 'Incomplete archive')
        _require(manifest.get('completed_runs', len(rows)) == len(rows), 'Manifest completion mismatch')
        ids = manifest['case_ids']
        _require(len(ids) == len(set(ids)) and len(ids) == (30 if suite == 'full' else 6), 'Invalid case inventory')
        _require(set(ids) <= cases.keys(), 'Unknown case identifier')
        _require(len(rows) == len(ids)*4 and {(r['case_id'], r['method']) for r in rows} == {(i,m) for i in ids for m in METHODS}, 'Missing or duplicate case/method')
        _require([r['sequence'] for r in rows] == list(range(1, len(rows)+1)), 'Inconsistent sequence')
        raw = _read(folder/'generations.jsonl', True)
        if task == 'json':
            for name in ('runs.jsonl', 'operational_runs.jsonl', 'prompts.jsonl', 'prompt_template.txt'):
                _require((folder/name).is_file(), 'Missing '+name)
            _equal(rows, _read(folder/'runs.jsonl', True), 'redundant evaluated rows')
            op = _read(folder/'operational_runs.jsonl', True)
            _require(len(op) == len(rows), 'Incomplete operational rows')
            for r, o in zip(rows, op):
                _equal({k:r[k] for k in o}, o, 'raw operational consistency')
            prompts = _read(folder/'prompts.jsonl', True)
            _require(len(prompts) == len(ids) and {r['case_id'] for r in prompts} == set(ids), 'Incomplete exact prompts')
            by_id = {r['case_id']:r['prompt'] for r in prompts}
            _require(len(raw) == sum(len(r['attempts']) for r in rows), 'Incomplete flat attempts')
            flat = [(r, i, a) for r in rows for i,a in enumerate(r['attempts'],1)]
            for g,(r,i,a) in zip(raw,flat):
                _require((g['case_id'],g['method'],g['attempt']) == (r['case_id'],r['method'],i), 'Flat attempt identity mismatch')
                _equal({k:g[k] for k in a}, a, 'flat attempt payload')
                _require(g['prompt_sha256'] == hashlib.sha256(g['prompt'].encode()).hexdigest(), 'Prompt hash mismatch')
                _require(r['attempts'][0]['prompt'] == by_id[r['case_id']], 'Exact prompt mismatch')
            for name,digest in hashes.items():
                copy = folder/'sources'/name
                _require(copy.is_file() and _sha(copy) == digest, 'Archived source hash mismatch: '+name)
        else:
            _require(len(raw) == len(rows), 'Incomplete raw generation records')
            for r, o in zip(rows, raw):
                _equal({k:r[k] for k in o}, o, 'raw generation consistency')
            if run_id != 't2_local_20261204T155540Z':
                _require((folder/'runner_source.py').is_file(), 'Missing runner_source.py')
                _require(_sha(folder/'runner_source.py') == hashes['src/check_config_live.py' if task == 'config' else 'src/check_dsl_live.py'], 'Archived runner hash mismatch')
        for row in rows:
            _audit(row)
            if task == 'config':
                _require(row['expected_feasible'] is cases[row['case_id']]['expected']['feasible'], 'Feasibility label mismatch')
                _require(row['evaluable'] == (row['expected_feasible'] is not None), 'Evaluability mismatch')
                _require(len(row['attempt_statuses']) == len(row['attempts']), 'Missing attempt statuses')
            if task == 'dsl':
                _require(row['evaluation']['include_in_supported_metrics'] is not cases[row['case_id']]['expected'].get('unsupported', False), 'DSL exclusion mismatch')
        calculated = historical_summary(rows, task)
        if run_id == 't2_local_20261204T155540Z':
            for group in calculated.values():
                for key in ('mean_recall','mean_precision','recall_available_runs','precision_available_runs','conditions_equivalent'):
                    group.pop(key)
        _equal(calculated, report, 'archived summary')
        if task == 'json':
            _equal(calculated, _read(folder/'summary.json'), 'summary.json')
        if task != 'config':
            _require(exported['total_client_calls'] == sum(len(r['attempts']) for r in rows), 'Report call count mismatch')
        if task == 'dsl' and 'group_summaries' in exported:
            from_groups = exported['group_summaries']
            dev = {'DSL-002','DSL-005','DSL-006','DSL-015','DSL-016','DSL-022'}
            groups = {'supported': [r for r in rows if r['evaluation']['include_in_supported_metrics']],
                      'development_6': [r for r in rows if r['evaluation']['include_in_supported_metrics'] and r['case_id'] in dev],
                      'complementary_22': [r for r in rows if r['evaluation']['include_in_supported_metrics'] and r['case_id'] not in dev],
                      'clarification': [r for r in rows if not r['evaluation']['include_in_supported_metrics']]}
            # Clarifications are intentionally included in their historical group report.
            from .metrics import _historical_method
            expected = {k:{m:_historical_method([r for r in g if r['method']==m], task) for m in METHODS} for k,g in groups.items() if g}
            _equal(expected, from_groups, 'group_summaries')
        inventory = _read(Path(__file__).with_name('archive_inventory.json'))[run_id]
        files = {p.relative_to(folder).as_posix(): _sha(p) for p in folder.rglob('*') if p.is_file()}
        _equal(files, inventory, 'frozen archive fingerprint inventory')
        normalized = [_normalize(r,task,run_id,version,suite,cases) for r in rows]
        verification = {'archive_rows':len(rows), 'attempts':sum(len(r['attempts']) for r in rows),
                        'measurement_checks':len(rows)*6, 'aggregates_match':True,
                        'legacy_missing_files': ['runner_source.py', 'prompt_template.txt'] if run_id == 't2_local_20261204T155540Z' else [],
                        'file_sha256':dict(sorted(files.items()))}
        return Experiment(run_id,task,version,suite,manifest,normalized,calculated,verification)
    except (KeyError, TypeError, IndexError, AttributeError, OSError) as exc:
        raise ArchiveError(f'{run_id}: malformed archive ({exc})') from exc


def load_final(root=ROOT):
    return [load_experiment(run_id, root) for run_id in FINAL_RUNS.values()]


def load_history(root=ROOT):
    return [load_experiment(run_id, root) for run_id in EXPERIMENTS]
