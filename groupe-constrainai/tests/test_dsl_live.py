"""Measurement checks use simulated calls, never the live local server."""
from dataclasses import replace
from unittest.mock import Mock

from src.check_dsl_live import RecordingClient, audit_run, total_if_known
from src.contracts import GenerationMethod, GenerationResult


def test_recording_preserves_the_request_and_raw_response():
    delegate = Mock()
    raw = GenerationResult('{"query":"FIND monitor"}', 20, 10, 5)
    delegate.generate.return_value = raw
    recorder = RecordingClient(delegate)
    schema = {'type': 'object'}
    assert recorder.generate('request', json_schema=schema) is raw
    delegate.generate.assert_called_once_with('request', json_schema=schema)
    assert recorder.attempts[0]['generation']['output'] == raw.output
    assert recorder.attempts[0]['json_schema'] == schema


def test_retry_audit_detects_missing_token_accumulation():
    attempts = [{'generation': vars(GenerationResult('bad', 10, 20, 4))},
                {'generation': vars(GenerationResult('FIND monitor', 12, 30, 5))}]
    accumulated = GenerationResult('FIND monitor', 25, 50, 9, attempts=2)
    result = audit_run(accumulated, attempts, GenerationMethod.POST_VALIDATION, 26)
    assert result['all_passed'] and result['client_latency_sum_ms'] == 22
    broken = replace(accumulated, prompt_tokens=30, completion_tokens=5)
    assert not audit_run(broken, attempts, GenerationMethod.POST_VALIDATION, 26)['all_passed']


def test_unknown_usage_is_never_replaced_by_zero():
    assert total_if_known([10, None]) is None
    attempts = [{'generation': vars(GenerationResult('bad', 10, None, 4))},
                {'generation': vars(GenerationResult('FIND monitor', 12, 30, 5))}]
    result = GenerationResult('FIND monitor', 25, None, 9, attempts=2)
    assert result.total_tokens is None
    assert audit_run(result, attempts, GenerationMethod.POST_VALIDATION, 26)['all_passed']


def test_audit_distinguishes_client_latency_from_retry_loop_latency():
    attempts = [{'generation': vars(GenerationResult('FIND monitor', 10, 20, 4))}]
    loop = GenerationResult('FIND monitor', 12, 20, 4)
    assert audit_run(loop, attempts, GenerationMethod.POST_VALIDATION, 13)['all_passed']
    # The same extra overhead does not belong to M1-M3's reported client latency.
    assert not audit_run(loop, attempts, GenerationMethod.BASELINE, 13)['all_passed']


def test_suite_selection_is_fixed_and_independent_of_annotations():
    import json
    from src.check_dsl_live import ROOT, CASE_IDS, select_cases
    rows = json.loads((ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8'))
    assert tuple(c.case_id for c in select_cases(rows, 'smoke')) == CASE_IDS
    assert len(select_cases(rows, 'full')) == 30
    for row in rows:
        row['expected'] = {'unsupported': True, 'private': 'NOT_FOR_GENERATION'}
    assert tuple(c.case_id for c in select_cases(rows, 'smoke')) == CASE_IDS
    assert len(select_cases(rows, 'full')) == 30


def test_prompt_examples_do_not_reuse_dataset_requests_or_answers():
    import json
    from src.check_dsl_live import ROOT
    from src.contracts import TestCase, TaskType
    from src.tasks.dsl_task import build_prompt
    template = build_prompt(TestCase('template', TaskType.DSL, '', None))
    for row in json.loads((ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8')):
        assert row['prompt'] not in template
        if 'query' in row['expected']:
            # Compare complete example lines, not prefixes such as FIND monitor.
            assert row['expected']['query'] not in template.splitlines()
    assert 'Query:' not in template
    assert 'JSON' not in template
    assert 'FIND category' not in template
    assert 'output the query text alone' in template


def test_full_runner_hides_annotations_and_evaluates_only_after_generation(monkeypatch, tmp_path):
    import json
    import sys
    import src.check_dsl_live as live
    from src.validators.dsl_validator import validate, evaluate

    rows = json.loads((live.ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8'))
    for row in rows:
        row['expected']['private_annotation'] = 'PRIVATE_REFERENCE_MARKER'
        row['context'] = {'private': 'PRIVATE_CONTEXT_MARKER'}
    relative_paths = [
        'src/contracts.py', 'src/llm.py', 'src/methods.py', 'src/tasks/dsl_task.py',
        'src/validators/dsl_validator.py', 'src/grammars/products.lark',
        'src/grammars/products.gbnf', 'data/dsl_cases.json', 'data/catalog.json',
        'src/check_dsl_live.py',
    ]
    for name in relative_paths:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('fixture')
    (tmp_path / 'data/dsl_cases.json').write_text(json.dumps(rows))
    calls = []

    class SimulatedClient:
        def __init__(self, config):
            pass

        def generate(self, prompt, **kwargs):
            assert 'PRIVATE_REFERENCE_MARKER' not in prompt
            assert 'PRIVATE_CONTEXT_MARKER' not in prompt
            calls.append(prompt)
            output = json.dumps({'query': 'FIND monitor'}) if 'json_schema' in kwargs else 'FIND monitor'
            return GenerationResult(output, 0, 10, 5)

    def operational(output, case):
        assert case.expected is None and case.context == {}
        return validate(output, case)

    def after_generation(output, case):
        assert len(calls) == 120
        return evaluate(output, case)

    monkeypatch.setattr(live, 'ROOT', tmp_path)
    monkeypatch.setattr(live, 'LLMClient', SimulatedClient)
    monkeypatch.setattr(live, 'preflight', lambda config: {})
    monkeypatch.setattr(live, 'load_grammar', lambda: 'root ::= "FIND monitor"')
    monkeypatch.setattr(live, 'validate_operational', operational)
    monkeypatch.setattr(live, 'evaluate', after_generation)
    output = tmp_path / 'results/full'
    monkeypatch.setattr(sys, 'argv', ['check_dsl_live', '--suite', 'full', '--output-dir', str(output)])
    live.main()
    report = json.loads((output / 'evaluations.json').read_text(encoding='utf-8'))
    assert report['completed_runs'] == 120
    for group, size in [('supported', 28), ('development_6', 6),
                        ('complementary_22', 22), ('clarification', 2)]:
        assert all(m['runs'] == size for m in report['group_summaries'][group].values())
