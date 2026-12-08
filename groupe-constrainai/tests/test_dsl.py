"""T2 verification uses no model; mock integration is explicitly labelled."""
import json
from dataclasses import replace
from unittest.mock import Mock

import pytest
from lark import UnexpectedInput
from src.contracts import TestCase as Case, TaskType, GenerationMethod, GenerationResult
from src.tasks.dsl_task import build_prompt, load_grammar, QUERY_SCHEMA
from src.validators.dsl_validator import (
    ROOT, parse_query, execute_query, equivalent, validate, evaluate,
)
from src.methods import GenerationEngine

CASES = [Case(**{**row, 'task': TaskType(row['task'])})
         for row in json.loads((ROOT / 'data/dsl_cases.json').read_text(encoding='utf-8'))]


def make_case(query='FIND laptop WHERE price <= 800', ids=None):
    return Case('test', TaskType.DSL, 'Portables à 800 euros maximum.',
                {'query': query, 'product_ids': ids if ids is not None else ['L001','L002','L005','L006']})


@pytest.mark.parametrize('case', CASES[:28], ids=lambda c: c.case_id)
def test_reference_cases(case):
    result, metrics = evaluate(case.expected['query'], case)
    assert result.valid and result.semantic_score == 1
    assert metrics['precision'] == metrics['recall'] == metrics['f1'] == 1
    assert metrics['exact_match'] and metrics['conditions_equivalent']


INVALID = ['', ' ', 'FIND tablet', 'find laptop', 'FIND laptop WHERE brand = 1',
           'FIND laptop WHERE price == 800', 'FIND laptop WHERE price => 800',
           'FIND laptop WHERE price <', 'FIND laptop WHERE',
           'FIND laptop WHERE price < -1', 'FIND laptop WHERE price < 1e3',
           'FIND laptop WHERE price < NaN', 'FIND laptop WHERE price < Infinity',
           'FIND laptop WHERE price < .5', 'FIND laptop WHERE price < 1.',
           'FIND laptop WHERE (price < 800)', 'FIND laptop; DROP TABLE products',
           '__import__("os").system("id")', '```FIND laptop```',
           '{"query":"FIND laptop"}', 'FIND laptop FIND mouse',
           'FINDlaptop', 'FIND laptopWHERE price=1',
           'FIND laptop WHERE price=1AND stock=1', 'FIND laptop\u00a0WHERE price=1']


@pytest.mark.parametrize('output', INVALID)
def test_invalid_syntax(output):
    result = validate(output, make_case())
    assert not result.syntax_valid and not result.valid


@pytest.mark.parametrize('category,field', [('monitor','ram_gb'),('laptop','screen_inches'),
                                          ('keyboard','storage_gb'),('mouse','ram_gb')])
def test_category_fields(category, field):
    result = validate(f'FIND {category} WHERE {field} > 0', make_case())
    assert result.syntax_valid and result.constraints_valid is False


def test_precedence_and_no_implicit_stock_filter():
    query = parse_query('FIND laptop WHERE price <= 350 OR ram_gb >= 32 AND stock > 0')
    catalog = json.loads((ROOT/'data/catalog.json').read_text(encoding='utf-8'))
    assert execute_query(query, catalog) == ['L003','L004','L005']


@pytest.mark.parametrize('output', [
    'FIND laptop WHERE  price<=800.00',
    '\nFIND\tlaptop\r\nWHERE price <= 0800\n',
    'FIND laptop WHERE price <= 800 AND price < 1000',
    'FIND laptop WHERE price < 800 OR price = 800',
])
def test_equivalent_forms(output):
    result, metrics = evaluate(output, make_case())
    assert result.valid and result.semantic_score == 1
    assert metrics['conditions_equivalent']


def test_accidental_nonempty_match():
    result, metrics = evaluate('FIND laptop WHERE price < 801', make_case())
    assert metrics['exact_match'] and metrics['f1'] == 1
    assert not metrics['conditions_equivalent']
    assert result.valid and result.semantic_score == .5
    assert metrics["semantic_valid"] is False


def test_accidental_empty_match():
    result, metrics = evaluate('FIND laptop WHERE price > 99999',
                              make_case('FIND laptop WHERE price < 350', []))
    assert metrics['exact_match'] and metrics['f1'] == 1
    assert result.valid and result.semantic_score == .5
    assert metrics["semantic_valid"] is False


def test_partial_retrieval_metrics():
    result, m = evaluate('FIND laptop WHERE price <= 450', make_case())
    assert m['precision'] == 1 and m['recall'] == .5
    assert m['f1'] == pytest.approx(2/3)
    assert result.semantic_score == pytest.approx(1/3)


def test_empty_vs_nonempty_metrics():
    _, m = evaluate('FIND laptop WHERE price < 1', make_case())
    assert m['f1'] == m['precision'] == m['recall'] == 0


def test_wrong_category():
    result, metrics = evaluate('FIND mouse', make_case())
    assert result.valid and metrics['semantic_valid'] is False
    assert result.semantic_score == 0


def test_reference_data_errors_are_explicit():
    case = make_case(ids=['L999'])
    result, metrics = evaluate(case.expected['query'], case)
    assert result.valid and result.semantic_score is None
    assert 'Evaluation unavailable' in metrics['evaluation_errors'][0]
    assert result.errors == []
    assert validate('FIND laptop', replace(case, expected=[])).valid


@pytest.mark.parametrize('case', CASES[28:], ids=lambda c: c.case_id)
def test_unsupported_policy(case):
    result, metrics = evaluate('FIND monitor', case)
    assert result.valid and result.semantic_score is None
    assert metrics['status'] == 'unsupported'
    assert metrics['include_in_supported_metrics'] is False
    assert metrics['semantic_valid'] is None
    assert not validate('UNSUPPORTED', case).syntax_valid


def test_no_expected_or_context_leak():
    case = make_case()
    prompt = build_prompt(case)
    assert prompt == build_prompt(replace(case, expected={'secret':'PRIVATE'}, context={'secret':'PRIVATE'}))
    assert 'PRIVATE' not in prompt
    assert case.prompt in prompt


@pytest.mark.parametrize('method', list(GenerationMethod))
def test_mocked_shared_engine_integration(method):
    case = make_case()
    q = case.expected['query']
    client = Mock()
    client.generate.return_value = GenerationResult(json.dumps({'query':q}) if method == GenerationMethod.STRUCTURED else q, 1, 10, 5)
    result = GenerationEngine(client).run(case, method, build_prompt(case), validate,
                                          json_schema=QUERY_SCHEMA, grammar=load_grammar())
    assert result.validation.valid and result.validation.semantic_score is None
    final, metrics = evaluate(result.generation.output, case)
    assert final.semantic_score == 1 and metrics["semantic_valid"]
    assert result.generation.attempts == 1
    sent = client.generate.call_args
    if method == GenerationMethod.GRAMMAR:
        assert sent.kwargs['grammar'] == load_grammar()
    if method == GenerationMethod.STRUCTURED:
        assert sent.kwargs['json_schema'] == QUERY_SCHEMA


def test_mocked_retry_does_not_leak_reference():
    case = make_case()
    client = Mock()
    client.generate.side_effect = [GenerationResult('FIND mouse WHERE ram_gb > 0',1,10,5),
                                   GenerationResult(case.expected['query'],1,10,5)]
    result = GenerationEngine(client).run(case, GenerationMethod.POST_VALIDATION, build_prompt(case), validate)
    assert result.validation.valid and result.generation.attempts == 2
    assert result.generation.total_tokens == 30
    assert case.expected['query'] not in client.generate.call_args.args[0]
    assert 'L001' not in client.generate.call_args.args[0]


def test_partition_limit_and_output_limit():
    assert not validate('FIND laptop' + ' '*8192, make_case()).valid
    from src.validators.dsl_validator import Query
    from fractions import Fraction
    q = Query('laptop', (tuple((field, '<', Fraction(i)) for field in
                              ('price','ram_gb','stock','storage_gb') for i in range(12)),))
    with pytest.raises(ValueError, match='100000'):
        equivalent(q,q)


def test_integer_stock_equivalence():
    case = make_case('FIND laptop WHERE stock > 0', ['L001','L002','L003','L004','L006'])
    for output in ('FIND laptop WHERE stock >= 1', 'FIND laptop WHERE stock != 0'):
        result, metrics = evaluate(output, case)
        assert result.valid and metrics['conditions_equivalent']
        assert result.semantic_score == 1


def test_decimal_threshold_precision():
    left = parse_query('FIND mouse WHERE price < 0.1234567890123456789012345678901')
    right = parse_query('FIND mouse WHERE price < 0.1234567890123456789012345678902')
    assert not equivalent(left, right)


def test_semantic_order_and_distribution():
    left = parse_query('FIND laptop WHERE price < 800 AND ram_gb >= 16 OR price < 800 AND stock > 0')
    right = parse_query('FIND laptop WHERE stock > 0 AND price < 800 OR ram_gb >= 16 AND price < 800')
    assert equivalent(left, right)


def test_catalog_missing_is_reported(monkeypatch, tmp_path):
    import src.validators.dsl_validator as validator
    validator._parser()  # Grammar is already loaded; simulate missing catalog only.
    monkeypatch.setattr(validator, 'ROOT', tmp_path)
    result, metrics = evaluate('FIND laptop', make_case())
    assert result.valid and result.semantic_score is None
    assert 'Evaluation unavailable' in metrics['evaluation_errors'][0]


EXPECTED_VARIANTS = [
    {'query': 'FIND laptop WHERE price <= 800', 'product_ids': ['L001','L002','L005','L006']},
    {'query': 'FIND mouse', 'product_ids': ['S001','S002','S003']},
    {'query': 'FIND laptop WHERE price <= 800', 'product_ids': ['L999']},
    {'query': 'invalid reference', 'product_ids': []},
    {'unsupported': True, 'reason': 'PRIVATE_REFERENCE'},
    None,
]


@pytest.mark.parametrize('first_output,attempts', [
    ('FIND mouse', 1),  # Wrong meaning is not an operational error.
    ('FIND laptop WHERE price<801', 1),  # Coincidental result-set match.
    ('FIND laptop WHERE price==800', 2),
    ('FIND monitor WHERE ram_gb>=16', 2),
])
def test_expected_changes_never_change_m4_retry_decisions(first_output, attempts):
    calls = []
    for expected in EXPECTED_VARIANTS:
        case = replace(make_case(), expected=expected)
        client = Mock()
        client.generate.side_effect = [GenerationResult(first_output, 1, 10, 5),
                                       GenerationResult('FIND laptop', 1, 10, 5)]
        result = GenerationEngine(client).run(
            case, GenerationMethod.POST_VALIDATION, build_prompt(case), validate)
        assert result.generation.attempts == attempts
        assert result.generation.total_tokens == attempts * 15
        assert result.validation.valid and result.validation.semantic_score is None
        calls.append(client.generate.call_args_list)
    assert all(call == calls[0] for call in calls)
    assert 'PRIVATE_REFERENCE' not in str(calls)
    assert 'L999' not in str(calls)


def test_generation_does_not_read_any_case_annotations():
    class InputOnly:
        case_id = 'no-annotation-access'
        task = TaskType.DSL
        prompt = 'Portables à 800 euros maximum.'

        @property
        def expected(self):
            raise AssertionError('Generation read expected')

        @property
        def context(self):
            raise AssertionError('Generation read context')

    case = InputOnly()
    client = Mock()
    client.generate.side_effect = [GenerationResult('bad query', 1, 10, 5),
                                   GenerationResult('FIND mouse', 1, 10, 5)]
    result = GenerationEngine(client).run(
        case, GenerationMethod.POST_VALIDATION, build_prompt(case), validate)
    assert result.generation.attempts == 2 and result.validation.valid


@pytest.mark.parametrize('expected', EXPECTED_VARIANTS)
def test_evaluation_failure_never_changes_operational_validity(expected):
    case = replace(make_case(), expected=expected)
    before = validate('FIND mouse', case)
    after, metrics = evaluate('FIND mouse', case)
    assert (after.syntax_valid, after.constraints_valid, after.errors) == (
        before.syntax_valid, before.constraints_valid, before.errors)
    assert after.valid
    if metrics['status'] == 'evaluation_error':
        assert after.semantic_score is None and metrics['evaluation_errors']


def test_evaluation_is_only_called_after_all_m4_attempts(monkeypatch):
    import src.validators.dsl_validator as validator
    evaluate_spy = Mock(wraps=validator.evaluate)
    monkeypatch.setattr(validator, 'evaluate', evaluate_spy)
    client = Mock()
    client.generate.side_effect = [GenerationResult('FIND tablet', 1, 10, 5),
                                   GenerationResult('FIND mouse', 1, 10, 5)]
    case = make_case(ids=['L999'])  # Evaluation will fail on this reference.
    result = GenerationEngine(client).run(
        case, GenerationMethod.POST_VALIDATION, build_prompt(case), validate)
    evaluate_spy.assert_not_called()
    assert result.generation.attempts == 2
    final, metrics = validator.evaluate(result.generation.output, case)
    assert metrics['status'] == 'evaluation_error' and final.valid
    assert client.generate.call_count == 2


@pytest.mark.parametrize('output', ['FIND monitor', 'UNSUPPORTED', ''])
@pytest.mark.parametrize('case', CASES[28:], ids=lambda c: c.case_id)
def test_unsupported_is_separate_even_when_output_is_invalid(case, output):
    result, metrics = evaluate(output, case)
    assert metrics['status'] == 'unsupported'
    assert metrics['include_in_supported_metrics'] is False
    assert result.semantic_score is None
    assert metrics['f1'] is metrics['semantic_valid'] is None


@pytest.mark.parametrize('left,right,expected', [
    ('FIND mouse WHERE price<10 AND price>=10',
     'FIND mouse WHERE stock=0 AND stock!=0', True),
    ('FIND mouse WHERE price<10 AND price>=10',
     'FIND mouse WHERE price>9999', False),
    ('FIND mouse', 'FIND mouse WHERE price>=0', True),
    ('FIND mouse', 'FIND mouse WHERE stock<0.5 OR stock>=0.5', True),
    ('FIND mouse WHERE stock>0.5', 'FIND mouse WHERE stock>=1', True),
    ('FIND mouse WHERE price>0.5', 'FIND mouse WHERE price>=1', False),
    ('FIND laptop WHERE price<400 OR ram_gb>=32 AND stock>0',
     'FIND laptop WHERE price<400 AND stock>0 OR ram_gb>=32 AND stock>0', False),
])
def test_logical_boundary_cases(left, right, expected):
    assert equivalent(parse_query(left), parse_query(right)) is expected


def test_contradictory_queries_have_explicit_metrics():
    case = make_case('FIND laptop WHERE price<10 AND price>=10', [])
    result, metrics = evaluate('FIND laptop WHERE stock=0 AND stock!=0', case)
    assert result.valid and result.semantic_score == 1
    assert metrics['conditions_equivalent'] and metrics['exact_match']
    assert metrics['f1'] == 1


def test_invalid_output_is_scored_separately_from_missing_reference():
    result, metrics = evaluate('FIND laptop WHERE price==800', make_case())
    assert not result.syntax_valid and result.semantic_score == 0
    assert metrics['status'] == 'invalid_output' and metrics['semantic_valid'] is False
    assert metrics['include_in_supported_metrics'] is True
    assert metrics['f1'] is None  # No executable result set.


def test_partition_error_does_not_invalidate_operational_query(monkeypatch):
    import src.validators.dsl_validator as validator
    monkeypatch.setattr(validator, 'MAX_PARTITION_SIZE', 1)
    result, metrics = evaluate('FIND laptop WHERE price<800', make_case())
    assert result.valid and result.semantic_score is None
    assert metrics['status'] == 'evaluation_error'
    assert '100000' in metrics['evaluation_errors'][0]
    assert metrics['f1'] == 1 and metrics['exact_match']
    assert metrics['conditions_equivalent'] is None


@pytest.mark.parametrize('catalog', [
    {}, [None], [{'id': 'X', 'category': 'tablet'}],
    [{'id': 'X', 'category': 'mouse', 'price': 10, 'stock': -1}],
    [{'id': 'X', 'category': 'mouse', 'price': True, 'stock': 1}],
    [{'id': 'X', 'category': 'mouse', 'price': 10, 'stock': .5}],
    [{'id': 'X', 'category': 'mouse', 'price': float('nan'), 'stock': 1}],
    [{'id': 'X', 'category': 'mouse', 'price': 10}],
    [{'id': 'X', 'category': 'mouse', 'price': 10, 'stock': 1}]*2,
])
def test_corrupt_catalog_is_rejected(catalog):
    with pytest.raises(ValueError):
        execute_query(parse_query('FIND mouse'), catalog)


def test_catalog_decimal_threshold_is_exact(monkeypatch, tmp_path):
    import src.validators.dsl_validator as validator
    validator._parser()
    (tmp_path/'data').mkdir()
    (tmp_path/'data/catalog.json').write_text(
        '[{"id":"X","category":"mouse","price":0.123456789012345678901,"stock":1}]')
    monkeypatch.setattr(validator, 'ROOT', tmp_path)
    query = 'FIND mouse WHERE price = 0.123456789012345678901'
    result, metrics = evaluate(query, make_case(query, ['X']))
    assert result.semantic_score == 1 and metrics['product_ids'] == ['X']


def test_dataset_inventory_and_independent_catalog_oracles():
    # Direct predicates provide a second implementation for all reference IDs.
    predicates = [
        ('laptop', lambda p: True), ('monitor', lambda p: True),
        ('keyboard', lambda p: True), ('mouse', lambda p: True),
        ('laptop', lambda p: p['price'] <= 800),
        ('laptop', lambda p: p['ram_gb'] >= 16 and p['price'] <= 800 and p['stock'] > 0),
        ('laptop', lambda p: p['ram_gb'] >= 32),
        ('laptop', lambda p: p['storage_gb'] == 512),
        ('laptop', lambda p: p['storage_gb'] >= 1024 and p['price'] < 1000),
        ('laptop', lambda p: p['stock'] == 0),
        ('laptop', lambda p: p['price'] < 350),
        ('laptop', lambda p: p['price'] <= 350),
        ('laptop', lambda p: p['price'] == 650),
        ('laptop', lambda p: p['ram_gb'] != 8),
        ('laptop', lambda p: p['price'] <= 500 or p['ram_gb'] >= 32),
        ('laptop', lambda p: p['price'] <= 350 or (p['ram_gb'] >= 32 and p['stock'] > 0)),
        ('monitor', lambda p: p['screen_inches'] >= 24 and p['price'] <= 200),
        ('monitor', lambda p: p['screen_inches'] > 24 and p['stock'] > 0),
        ('monitor', lambda p: p['screen_inches'] < 24),
        ('monitor', lambda p: p['screen_inches'] == 24),
        ('monitor', lambda p: p['price'] <= 149.99),
        ('monitor', lambda p: p['screen_inches'] >= 40),
        ('keyboard', lambda p: p['price'] <= 50),
        ('keyboard', lambda p: 20 < p['price'] < 90),
        ('keyboard', lambda p: p['stock'] >= 10),
        ('mouse', lambda p: p['stock'] > 0 and p['price'] <= 30),
        ('mouse', lambda p: p['price'] != 25),
        ('mouse', lambda p: p['price'] < 10 or p['price'] > 50),
    ]
    catalog = json.loads((ROOT/'data/catalog.json').read_text(encoding='utf-8'))
    assert len(catalog) == len({p['id'] for p in catalog}) == 16
    assert len(CASES) == len({c.case_id for c in CASES}) == 30
    assert sum(c.expected.get('unsupported', False) for c in CASES) == 2
    for case, (category, predicate) in zip(CASES[:28], predicates):
        assert case.task == TaskType.DSL and case.context == {}
        ids = sorted(p['id'] for p in catalog if p['category'] == category and predicate(p))
        assert ids == sorted(case.expected['product_ids']), case.case_id
        assert parse_query(case.expected['query']).category == category
