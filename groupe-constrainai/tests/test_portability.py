"""Régressions Windows simulées ; aucune exécution native Windows prétendue."""
from pathlib import Path, PureWindowsPath, PurePosixPath
import hashlib
import json
import subprocess
import socket

import pytest
from streamlit.testing.v1 import AppTest
from src.analysis import ArchiveError, EXPERIMENTS, load_experiment, load_history
from src.analysis.archives import ROOT
from src.benchmark import export_analysis
from src.ui import data


@pytest.fixture(params=[PurePosixPath,PureWindowsPath],ids=['POSIX','Windows'])
def relative_style(monkeypatch,request):
    original=Path.relative_to
    def relative(path,*parents):return request.param(original(path,*parents))
    monkeypatch.setattr(Path,'relative_to',relative)
    return request.param


@pytest.mark.parametrize('run_id',EXPERIMENTS)
def test_all_archive_keys_are_posix_for_both_path_styles(relative_style,run_id):
    e=load_experiment(run_id)
    inventory=json.loads((ROOT/'src/analysis/archive_inventory.json').read_text(encoding='utf-8'))[run_id]
    assert e.verification['file_sha256']==inventory
    assert all('\\' not in key for key in e.verification['file_sha256'])
    assert e.verification['aggregates_match']


@pytest.mark.parametrize('mutation',['missing','extra','changed'])
def test_real_inventory_mismatches_remain_errors_for_both_styles(tmp_path,relative_style,mutation):
    import shutil
    run_id='json_full_20261206T133044Z'
    folder=tmp_path/'results'/run_id
    shutil.copytree(ROOT/'results'/run_id,folder)
    shutil.copytree(ROOT/'data',tmp_path/'data')
    (tmp_path/'src/validators').mkdir(parents=True)
    shutil.copy2(ROOT/'src/validators/json_validator.py',tmp_path/'src/validators/json_validator.py')
    report=folder/'REPORT.md'
    if mutation=='missing':report.unlink()
    elif mutation=='changed':report.write_bytes(report.read_bytes()+b'changed')
    else:
        (folder/'unexpected').mkdir()
        (folder/'unexpected/extra.txt').write_bytes(b'extra')
    with pytest.raises(ArchiveError,match='fingerprint inventory'):
        load_experiment(run_id,tmp_path)


def test_benchmark_task_is_created_with_windows_paths(monkeypatch):
    original=Path.relative_to
    monkeypatch.setattr(Path,'relative_to',lambda path,*parents:PureWindowsPath(original(path,*parents)))
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    monkeypatch.setattr(socket.socket,'connect',forbidden)
    data.history.clear()
    try:
        app=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
        app.sidebar.radio[0].set_value('Benchmark').run()
        assert not app.exception and not app.error
        for task in ('json','dsl','config'):
            app.selectbox(key='benchmark_task').set_value(task).run()
            assert not app.exception and not app.error
            assert app.selectbox(key='benchmark_task').value==task
    finally:data.history.clear()


def test_archive_failure_explains_absent_benchmark_widget(monkeypatch):
    from src.ui.pages import benchmark
    def broken():raise ArchiveError('frozen archive fingerprint inventory: inconsistent keys')
    monkeypatch.setattr(benchmark,'history',broken)
    app=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
    app.sidebar.radio[0].set_value('Benchmark').run()
    assert not app.exception
    assert any('contrôle d’intégrité' in error.value for error in app.error)
    assert not any(box.key=='benchmark_task' for box in app.selectbox)
    # C’est la recherche par le test du widget jamais créé qui produit le KeyError.
    with pytest.raises(KeyError,match='benchmark_task'):app.selectbox(key='benchmark_task')


def test_utf8_export_and_ui_with_legacy_default_encoding(monkeypatch,tmp_path):
    read=Path.read_text
    write=Path.write_text
    def cp1252_read(path,encoding=None,errors=None):
        return read(path,encoding=encoding or 'cp1252',errors=errors)
    def cp1252_write(path,text,encoding=None,errors=None,**kwargs):
        return write(path,text,encoding=encoding or 'cp1252',errors=errors,**kwargs)
    monkeypatch.setattr(Path,'read_text',cp1252_read)
    monkeypatch.setattr(Path,'write_text',cp1252_write)
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    monkeypatch.setattr(socket.socket,'connect',forbidden)
    data.history.clear()
    try:
        for task in ('json','dsl','config'):
            expected=json.loads((ROOT/'data'/f'{task}_cases.json').read_bytes())
            assert [c.prompt for c in data.cases(task)]==[c['prompt'] for c in expected]
        history=load_history()
        export_analysis(history,tmp_path/'export')
        assert len((tmp_path/'export/records.jsonl').read_bytes().decode('utf-8').splitlines())==936
        assert json.loads((tmp_path/'export/analysis.json').read_bytes())['evaluation_count']==936
        app=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
        for page in ('Overview','Live Playground','Experiments','Benchmark','Methodology'):
            app.sidebar.radio[0].set_value(page).run()
            assert not app.exception and not app.error
    finally:data.history.clear()


def test_git_attributes_protect_scientific_bytes_without_changing_files():
    paths=['results/json_full_20261206T133044Z/REPORT.md','data/json_cases.json',
           'docs/prompts/t3_versions.json','src/tasks/config_task.py']
    result=subprocess.run(['git','-c','core.autocrlf=true','check-attr','text','eol','--',*paths],
                          cwd=ROOT,check=True,capture_output=True,text=True,encoding='utf-8')
    for path in paths[:3]:assert f'{path}: text: unset' in result.stdout
    assert 'src/tasks/config_task.py: eol: lf' in result.stdout
