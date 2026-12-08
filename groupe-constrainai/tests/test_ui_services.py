"""Demo integration only: no real model calls and no experimental writes."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import socket
import pytest
from src.contracts import GenerationResult,TestCase as Case,TaskType
from src.llm import LLMConfig
from src.ui import services
from src.ui.data import cases,filter_records
from src.analysis import load_final


class FakeClient:
    def __init__(self,outputs):self.outputs=iter(outputs);self.calls=[]
    def generate(self,prompt,**kwargs):
        self.calls.append((prompt,kwargs))
        out=next(self.outputs)
        return out if isinstance(out,GenerationResult) else GenerationResult(out,0,10,5)


def run(case,outputs,methods=('baseline',)):
    client=FakeClient(outputs)
    batch=services.run_demo(case,methods,client,LLMConfig(),verify_server=False)
    return batch,client


@pytest.mark.parametrize('task,cid', [('json','json-19'),('dsl','DSL-001'),('config','CFG-001')])
def test_public_cases_remove_private_annotations(task,cid):
    case=next(c for c in cases(task) if c.case_id==cid)
    private=replace(case,expected={'PRIVATE_EXPECTED':'SECRET_ANSWER'},context={**case.context,'SECRET':'PRIVATE_TAG'})
    public=services.public_case(private)
    assert public.expected is None and 'SECRET' not in public.context
    builder,*_=services.resources(case.task)
    assert builder(public)==builder(services.public_case(case))
    assert 'SECRET_ANSWER' not in builder(public)
    if task=='config':assert public.context['requirements']==case.context['requirements']


def test_json_reference_metrics_reuse_normalizer():
    case=next(c for c in cases('json') if c.case_id=='json-19')
    batch,client=run(case,[json.dumps(case.expected)])
    r=batch['results'][0]
    assert r['strict_success'] and r['semantic_score']==1 and r['hallucinations']==0
    assert r['provided_correct']==r['provided_total']
    assert r['archive_record']['attempts'][0]['prompt']==client.calls[0][0]
    assert 'Live Demo' in r['origin']


@pytest.mark.parametrize('task,output', [('json','{"id":null,"name":null,"category":null,"price":null,"ram_gb":null,"storage_gb":null,"ports":null,"screen_inches":null,"connection":null,"stock":null}'),('dsl','FIND laptop'),('config','{"no_solution":true}')])
def test_custom_without_reference_keeps_unknown(task,output):
    case=Case('custom',TaskType(task),'A custom public request.',None,{'requirements':{'max_budget':1}} if task=='config' else {})
    batch,_=run(case,[output]);r=batch['results'][0]
    assert r['strict_success'] is None and r['semantic_score'] is None
    assert not r['reference_available'] and r['reference'] is None
    assert r['operational_valid']


def test_dsl_m2_preserves_raw_wrapper_and_interpreted_query():
    case=next(c for c in cases('dsl') if c.case_id=='DSL-001')
    batch,client=run(case,['{"query":"FIND laptop"}'],['structured'])
    r=batch['results'][0];raw=r['archive_record']
    assert raw['generation']['output']=='FIND laptop'
    assert raw['attempts'][0]['generation']['output']=='{"query":"FIND laptop"}'
    assert r['interpretation']['products']
    assert r['interpretation']['parsed_query']['category']=='laptop'
    assert r['f1']==1 and r['strict_success']
    assert 'Return the DSL query inside a JSON object' in client.calls[0][0]


def test_m4_no_reference_feedback_no_cleaning():
    case=next(c for c in cases('json') if c.case_id=='json-19')
    final=json.dumps(case.expected);fenced='```json\n'+final+'\n```'
    batch,client=run(case,[fenced,final],['post_validation'])
    r=batch['results'][0]
    assert r['llm_calls']==2 and r['operational_recovery'] and r['semantic_recovery']
    assert r['archive_record']['attempts'][0]['generation']['output']==fenced
    assert '\nPrevious output:\n'+fenced in client.calls[1][0]
    assert 'expected' not in client.calls[1][0].lower()


def test_m4_exhaustion_and_unknown_usage():
    case=next(c for c in cases('json') if c.case_id=='json-19')
    g=GenerationResult('```json\n{}\n```',0,None,None)
    batch,client=run(case,[g,g,g],['post_validation']);r=batch['results'][0]
    assert len(client.calls)==3 and r['retry_failed']
    assert r['total_tokens'] is None and r['semantic_score']==0
    assert not r['operational_valid'] and not r['strict_success']


def test_backend_error_cannot_count_as_success():
    case=next(c for c in cases('json') if c.case_id=='json-19')
    g=GenerationResult(json.dumps(case.expected),0,None,None,error='Backend unavailable')
    batch,client=run(case,[g],['post_validation']);r=batch['results'][0]
    assert len(client.calls)==1 and not r['strict_success'] and not r['operational_valid']
    assert r['semantic_score'] is None and r['explicit_field_score'] is None


def test_four_methods_reference_evaluation_after_all_generation(monkeypatch):
    case=next(c for c in cases('json') if c.case_id=='json-19')
    client=FakeClient([json.dumps(case.expected)]*4)
    original=services.json_validator.evaluate
    def evaluate(*args,**kwargs):
        assert len(client.calls)==4
        return original(*args,**kwargs)
    monkeypatch.setattr(services.json_validator,'evaluate',evaluate)
    batch=services.run_demo(case,['baseline','structured','grammar','post_validation'],client,LLMConfig(),False)
    assert len(batch['results'])==4 and all(r['strict_success'] for r in batch['results'])
    assert len({p for p,kw in client.calls})==1
    assert 'json_schema' in client.calls[1][1] and 'grammar' in client.calls[2][1]


def test_config_independent_refusal_and_structured_requirements():
    case=Case('custom',TaskType.CONFIG,'No budget.',None,{'requirements':{'max_budget':1},'private':'do not send'})
    batch,client=run(case,['{"no_solution":true}'])
    r=batch['results'][0];d=r['archive_record']['details']
    assert d['status']=='correct_refusal' and d['feasibility']=='unsat'
    assert r['semantic_score'] is None and r['strict_success'] is None
    assert 'private' not in client.calls[0][0]


def test_invalid_requirements_fail_before_any_model_call():
    case=Case('custom',TaskType.CONFIG,'Missing budget',None,{'requirements':{}})
    client=FakeClient([])
    with pytest.raises(ValueError):services.run_demo(case,['baseline'],client,LLMConfig(),False)
    assert not client.calls


@pytest.mark.parametrize('methods',[[],['baseline','baseline'],['baseline','grammar']])
def test_invalid_comparisons_refused(methods):
    with pytest.raises(ValueError):run(cases('json')[0],[],methods)


def test_server_failure_is_actionable(monkeypatch):
    import requests
    monkeypatch.setattr(services,'preflight',lambda c: (_ for _ in ()).throw(requests.Timeout('timeout')))
    with pytest.raises(RuntimeError,match='Experiments'):services.check_server(LLMConfig())


def test_catalog_interpretation_does_not_clean_markdown():
    case=cases('json')[0]
    result=services.interpret(TaskType.JSON,'```json\n{}\n```',False,case)
    assert 'object' not in result and result['interpretation_error']


def test_archive_filters_preserve_special_unknown_and_failures():
    rows=[r for e in load_final() for r in e.records]
    assert len(filter_records(rows,scope='Special cases'))==16
    assert len(filter_records(rows,scope='Main evaluations'))==344
    assert all(r['strict_success'] is True for r in filter_records(rows,outcome='Strict success'))
    assert all(r['strict_success'] is None for r in filter_records(rows,outcome='No reference verdict'))
    assert all(not r['operational_valid'] for r in filter_records(rows,outcome='Operational failure'))


def test_valid_z3_configuration_uses_existing_verifier():
    e=next(e for e in load_final() if e.task=='config')
    r=next(r for r in e.records if r['status']=='valid' and r['method']=='grammar')
    case=next(c for c in cases('config') if c.case_id==r['case_id'])
    batch,_=run(case,[r['archive_record']['generation']['output']],['grammar'])
    result=batch['results'][0]
    assert result['strict_success'] and result['operational_valid']
    assert len(result['interpretation']['products'])==4
    assert result['archive_record']['details']['solver_status']=='sat'


def test_custom_false_refusal_has_solver_verdict_not_reference_score():
    case=Case('custom',TaskType.CONFIG,'A workstation.',None,{'requirements':{'max_budget':10000}})
    batch,_=run(case,['{"no_solution":true}'])
    result=batch['results'][0]
    assert result['status']=='wrong_refusal' and not result['operational_valid']
    assert result['strict_success'] is None and result['semantic_score'] is None


def test_unknown_z3_never_accepted_or_given_zero(monkeypatch):
    from src.contracts import ValidationResult
    def unknown(*args):
        return ValidationResult(True,False,None,['SOLVER_UNKNOWN']),{'status':'unknown','structure_valid':True,'refusal':True,
            'solver_status':'unknown','feasibility':'unknown','violations':[],'skipped':[],'total_price':None}
    monkeypatch.setattr(services.z3_validator,'analyze',unknown)
    case=Case('custom',TaskType.CONFIG,'A workstation.',None,{'requirements':{'max_budget':900}})
    batch,_=run(case,['{"no_solution":true}'])
    r=batch['results'][0]
    assert r['status']=='unknown' and not r['operational_valid'] and r['semantic_score'] is None
