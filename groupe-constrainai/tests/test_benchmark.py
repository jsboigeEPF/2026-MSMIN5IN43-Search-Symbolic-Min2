"""Offline scientific regression tests; never call llama.cpp."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import socket

import pytest

from src.analysis import ArchiveError, EXPERIMENTS, FINAL_RUNS, aggregate, load_experiment, load_final, load_history
from src.analysis.archives import ROOT, _audit, _read, _normalize
from src.benchmark import analysis_bundle, export_analysis, main


@pytest.fixture(scope='module')
def history():
    return load_history()


@pytest.fixture(scope='module')
def final(history):
    return [next(e for e in history if e.run_id==n) for n in FINAL_RUNS.values()]


def test_explicit_selection_not_chronological(final):
    assert [e.run_id for e in final] == [
        'json_full_20261206T133044Z','t2_full_20261204T171906Z','t3_full_20261205T235341Z']
    assert 't3_full_20261206T002841Z' not in [e.run_id for e in final]


def test_final_and_historical_denominators(history, final):
    bundle=analysis_bundle(final)
    assert (bundle['evaluation_count'],bundle['primary_count'],bundle['special_count'])==(360,344,16)
    assert len(history)==15 and sum(len(e.records) for e in history)==936
    assert sum(e.verification['measurement_checks'] for e in history)==5616
    assert all(e.verification['aggregates_match'] for e in history)


@pytest.mark.parametrize('run_id',EXPERIMENTS)
def test_every_historical_report_recomputed(history,run_id):
    e=next(e for e in history if e.run_id==run_id)
    assert e.verification['aggregates_match']
    assert e.verification['archive_rows']==(120 if e.suite=='full' else 24)
    assert len(e.verification['file_sha256'])>=4


def test_json_metrics_and_coverage(final):
    e=next(e for e in final if e.task=='json')
    rows={r['method']:r for r in aggregate(e.records)}
    assert [rows[m]['strict_success_count'] for m in ['baseline','structured','grammar','post_validation']]==[1,2,2,1]
    a=rows['structured']
    assert (a['hallucinations'],a['null_analyzed'],a['null_total'])==(54,205,205)
    assert (a['provided_correct'],a['provided_analyzed'],a['provided_erased'])==(94,95,1)
    assert a['explicit_field_score_n']==29
    assert a['semantic_score_mean']==pytest.approx(.8166666666666667)
    r=next(r for r in e.records if r['case_id']=='json-03' and r['method']=='grammar')
    assert r['lost_fields']==['category']


def test_dsl_exclusions_and_conditional_f1(final):
    e=next(e for e in final if e.task=='dsl')
    assert {r['case_id'] for r in e.records if not r['primary']}=={'DSL-029','DSL-030'}
    a={r['method']:r for r in aggregate(e.records)}
    assert a['baseline']['n']==28 and a['baseline']['strict_success_count']==23
    assert a['structured']['f1_n']==21
    assert a['structured']['conditions_equivalent_all_rate']==19/28
    assert a['structured']['conditions_equivalent_n']==21
    # Raw JSON wrapper and extracted query remain separate.
    raw=next(r for r in e.records if r['method']=='structured')['archive_record']
    assert raw['attempts'][0]['json_schema']['properties']['query']['type']=='string'


def test_config_groups_refusals_unknown_policy(final):
    e=next(e for e in final if e.task=='config')
    assert len([r for r in e.records if r['group']=='feasible'])==72
    assert len([r for r in e.records if r['group']=='infeasible'])==40
    assert {r['case_id'] for r in e.records if not r['primary']}=={'CFG-029','CFG-030'}
    a={r['method']:r for r in aggregate(e.records)}
    assert (a['grammar']['n'],a['grammar']['valid_count'],a['grammar']['correct_refusal_count'])==(28,2,6)
    assert a['grammar']['strict_success_count']==8
    assert (a['baseline']['structure_valid_count'],a['baseline']['structure_valid_n'])==(17,17)
    assert a['baseline']['structure_valid_all_rate']==17/28
    assert a['post_validation']['structure_valid_all_rate']==13/28
    assert a['structured']['wrong_refusal_count']==7
    r=deepcopy(e.records[0]);r.update(status='unknown',strict_success=False,operational_valid=False,semantic_score=None)
    a=aggregate([r])[0]
    assert a['unknown_count']==1 and a['strict_success_count']==0
    assert a['semantic_score_mean'] is None and a['semantic_score_n']==0


def test_strict_retry_recovery_differs_from_operational(history,final):
    e=next(e for e in final if e.task=='json')
    m=next(r for r in aggregate(e.records) if r['method']=='post_validation')
    assert (m['llm_calls'],m['retried'],m['operational_recovery'],m['semantic_recovery'],m['retry_failed'])==(39,5,1,0,4)
    old=next(e for e in history if e.run_id=='json_full_20261206T125308Z')
    m=next(r for r in aggregate(old.records) if r['method']=='post_validation')
    assert m['operational_recovery']==1 and m['semantic_recovery']==0


def test_positive_semantic_retry_recovery_is_counted(final):
    # Synthetic ANALYSIS fixture only; no generation and no archive write.
    raw=deepcopy(next(r for r in final[0].records if r['strict_success'])['archive_record'])
    last=deepcopy(raw['attempts'][0]);first=deepcopy(last)
    first['generation']['output']='{bad'
    raw.update(method='post_validation',attempts=[first,last],attempt_count=2)
    raw['generation']['attempts']=2
    cases={c['case_id']:c for c in json.loads((ROOT/'data/json_cases.json').read_text(encoding='utf-8'))}
    r=_normalize(raw,'json','synthetic-analysis-only','test','smoke',cases)
    a=aggregate([r])[0]
    assert a['semantic_recovery']==1 and a['llm_calls']==2
    assert a['operational_recovery']==1 and r['first_strict_success'] is False


def test_unknown_tokens_are_not_zero_or_partial_total(final):
    rows=deepcopy(final[0].records[:2]);rows[1]['method']=rows[0]['method']
    rows[1].update(prompt_tokens=None,total_tokens=None,semantic_score=None,wall_ms=None)
    a=aggregate(rows)[0]
    assert a['total_tokens'] is None and a['total_tokens_mean'] is None and a['total_tokens_n']==1
    assert a['prompt_tokens'] is None and a['semantic_score_n']==1
    assert a['wall_ms_median'] is None and a['wall_ms_n']==1


def test_error_never_strict_success_in_adapter(final):
    from src.analysis.archives import _json_adapter
    r=deepcopy(next(r for r in final[0].records if r['strict_success'])['archive_record'])
    r['generation']['error']='backend error';r['operational_valid']=False
    cases=json.loads((ROOT/'data/json_cases.json').read_text(encoding='utf-8'))
    expected=next(c['expected'] for c in cases if c['case_id']==r['case_id'])
    d=_json_adapter(r,expected)
    assert d['strict_success'] is False and d['null_analyzed']==0


@pytest.fixture
def copy_archive(tmp_path):
    run_id=FINAL_RUNS['json']
    shutil.copytree(ROOT/'results'/run_id,tmp_path/'results'/run_id)
    shutil.copytree(ROOT/'data',tmp_path/'data')
    (tmp_path/'src/validators').mkdir(parents=True)
    shutil.copy2(ROOT/'src/validators/json_validator.py',tmp_path/'src/validators/json_validator.py')
    return tmp_path,run_id


def edit_report(copy_archive,edit):
    root,run_id=copy_archive;p=root/'results'/run_id/'evaluations.json'
    data=json.loads(p.read_text(encoding='utf-8'));edit(data);p.write_text(json.dumps(data))
    return root,run_id


def test_missing_archive_refused(tmp_path):
    with pytest.raises(ArchiveError):load_experiment(FINAL_RUNS['config'],tmp_path)


def test_unregistered_run_no_fallback():
    with pytest.raises(ArchiveError,match='Unregistered'):load_experiment('latest')


@pytest.mark.parametrize('edit',[
    lambda d:d.update(completed_runs=119),
    lambda d:d['runs'].pop(),
    lambda d:d['runs'].__setitem__(1,{**d['runs'][0],'sequence':2}),
    lambda d:d['summary']['baseline'].update(fully_correct=99),
])
def test_incomplete_duplicate_or_false_report_refused(copy_archive,edit):
    root,run_id=edit_report(copy_archive,edit)
    with pytest.raises(ArchiveError):load_experiment(run_id,root)


def test_interrupted_manifest_refused(copy_archive):
    root,run_id=copy_archive;p=root/'results'/run_id/'manifest.json'
    d=json.loads(p.read_text(encoding='utf-8'));d['status']='interrupted';p.write_text(json.dumps(d))
    with pytest.raises(ArchiveError,match='not completed'):load_experiment(run_id,root)


def test_changed_reference_hash_refused(copy_archive):
    root,run_id=copy_archive;p=root/'data/json_cases.json';p.write_text(p.read_text(encoding='utf-8')+'\n')
    with pytest.raises(ArchiveError,match='dataset hash'):load_experiment(run_id,root)


def test_changed_public_schema_refused(copy_archive):
    root,run_id=copy_archive;p=root/'data/product_schema.json';p.write_text(p.read_text(encoding='utf-8')+'\n')
    with pytest.raises(ArchiveError,match='schema hash'):load_experiment(run_id,root)


def test_changed_posthoc_validator_refused(copy_archive):
    root,run_id=copy_archive;p=root/'src/validators/json_validator.py';p.write_text(p.read_text(encoding='utf-8')+'\n')
    with pytest.raises(ArchiveError,match='validator source'):load_experiment(run_id,root)


def test_changed_raw_attempt_refused(copy_archive):
    root,run_id=copy_archive;p=root/'results'/run_id/'generations.jsonl'
    rows=[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()];rows[0]['prompt']='altered'
    p.write_text('\n'.join(json.dumps(r) for r in rows)+'\n')
    with pytest.raises(ArchiveError):load_experiment(run_id,root)


def test_missing_archived_source_refused(copy_archive):
    root,run_id=copy_archive;(root/'results'/run_id/'sources/src/llm.py').unlink()
    with pytest.raises(ArchiveError,match='source hash'):load_experiment(run_id,root)


def test_changed_report_fingerprint_refused(copy_archive):
    root,run_id=copy_archive;p=root/'results'/run_id/'REPORT.md';p.write_text(p.read_text(encoding='utf-8')+'changed')
    with pytest.raises(ArchiveError,match='fingerprint'):load_experiment(run_id,root)


@pytest.mark.parametrize('text',['{"x":1,"x":2}','{"x":NaN}','{"x":Infinity}'])
def test_ambiguous_or_nonfinite_json_refused(tmp_path,text):
    p=tmp_path/'bad.json';p.write_text(text)
    with pytest.raises(ArchiveError):_read(p)


def test_recalculated_audit_does_not_trust_flag(final):
    r=deepcopy(final[0].records[0]['archive_record']);r['generation']['prompt_tokens']+=1
    with pytest.raises(ArchiveError):_audit(r)


def test_read_only_offline_and_no_llm_import(monkeypatch):
    import sys
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    monkeypatch.setattr(socket.socket,'connect',forbidden)
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'results').rglob('*') if p.is_file()}
    experiments=load_history()
    assert sum(len(e.records) for e in experiments)==936
    assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'results').rglob('*') if p.is_file()}
    # Imported elsewhere by the existing suite is fine; the analysis source itself has no LLM dependency.
    assert 'LLMClient' not in (ROOT/'src/analysis/archives.py').read_text(encoding='utf-8')


def test_export_preserves_raw_nulls_and_refuses_overwrite(final,tmp_path):
    output=tmp_path/'new';bundle=export_analysis(final,output)
    assert bundle['evaluation_count']==360
    rows=[json.loads(l) for l in (output/'records.jsonl').read_text(encoding='utf-8').splitlines()]
    assert rows[0]['archive_record']==final[0].records[0]['archive_record']
    assert rows[0]['f1'] is None
    assert all('task' in r for r in bundle['summary'])
    with pytest.raises(FileExistsError):export_analysis(final,output)
    with pytest.raises(ValueError):export_analysis(final,ROOT/'results'/'not-an-export')


def test_cli_offline_final_and_missing_run(capsys):
    assert main([])==0
    assert '360 evaluations, 344 primary, 16 special' in capsys.readouterr().out
    assert main(['--run','missing'])==2
