"""End-to-end offline archive -> common source -> notebook contract."""
import json
from pathlib import Path
import socket
import subprocess
import sys

from src.analysis.archives import ROOT


def test_cli_export_works_without_server(tmp_path):
    # Network operations fail in the subprocess, including any accidental LLM request.
    code = """import socket,sys
from src.benchmark import main
def forbidden(*a,**k): raise RuntimeError('Network forbidden in offline integration test')
socket.socket.connect=forbidden
raise SystemExit(main(['--history','--output',sys.argv[1]]))
"""
    result=subprocess.run([sys.executable,'-B','-c',code,str(tmp_path/'history')],cwd=ROOT,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    bundle=json.loads((tmp_path/'history/analysis.json').read_text(encoding='utf-8'))
    assert bundle['evaluation_count']==936 and len(bundle['experiments'])==15
    assert len((tmp_path/'history/records.jsonl').read_text(encoding='utf-8').splitlines())==936


def test_notebook_uses_common_source_without_generation():
    notebook=json.loads((ROOT/'notebooks/benchmark_analysis.ipynb').read_text(encoding='utf-8'))
    code='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code')
    assert 'from src.analysis import' in code and 'load_history()' in code
    assert 'FINAL_RUNS' in code and "aggregate(records, 'primary')" in code
    assert 'LLMClient' not in code and 'requests.' not in code
    assert 'drop_duplicates' not in code
    headings='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='markdown')
    for i in range(1,12):assert f'## {i}.' in headings


def test_notebook_table_orders_and_translates_without_changing_data():
    import ast
    import pandas as pd
    from src.ui.french import COLUMNS
    from src.analysis.metrics import METHODS
    notebook=json.loads((ROOT/'notebooks/benchmark_analysis.ipynb').read_text(encoding='utf-8'))
    source=next(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code' and 'def table(' in ''.join(c['source']))
    tree=ast.parse(source)
    function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='table')
    shown=[]
    labels={m:m for m in METHODS}
    namespace={'METHODS':METHODS,'LABELS':labels,'COLUMNS':COLUMNS,'STATUS':{},'display':shown.append}
    exec(compile(ast.Module(body=[function],type_ignores=[]),'<notebook table>','exec'),namespace)
    frame=pd.DataFrame([{'method':m,'hallucination_rate':None,'generation_error':None,'evaluation_error':None,'n':30} for m in reversed(METHODS)])
    original=frame.copy(deep=True)
    namespace['table'](frame,list(frame))
    result=shown[0]
    assert result['Méthode'].tolist()==list(METHODS)
    for key in ('hallucination_rate','generation_error','evaluation_error'):
        assert COLUMNS[key] in result and result[COLUMNS[key]].isna().all()
    pd.testing.assert_frame_equal(frame,original)


def test_notebook_distinguishes_raw_llm_from_interpreted_dsl(capsys):
    import ast
    from src.analysis import load_history
    notebook=json.loads((ROOT/'notebooks/benchmark_analysis.ipynb').read_text(encoding='utf-8'))
    source=next(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code' and "('dsl','DSL-001','structured')" in ''.join(c['source']))
    tree=ast.parse(source)
    loop=next(n for n in tree.body if isinstance(n,ast.For))
    # Exécuter uniquement la boucle de présentation sur les archives, sans calcul ni génération.
    from src.analysis import FINAL_RUNS
    history=load_history()
    records=[r for e in history if e.run_id in FINAL_RUNS.values() for r in e.records]
    namespace={'records':records,'LABELS':{m:m for m in ('baseline','structured','grammar','post_validation')},'display':lambda x:None,'Markdown':lambda x:x}
    exec(compile(ast.Module(body=[loop],type_ignores=[]),'<notebook examples>','exec'),namespace)
    printed=capsys.readouterr().out
    r=next(r for r in records if r['task']=='dsl' and r['case_id']=='DSL-001' and r['method']=='structured')
    raw=r['archive_record']['attempts'][-1]['generation']['output']
    interpreted=r['archive_record']['generation']['output']
    assert raw!=interpreted and raw in printed and interpreted in printed
    assert 'Réponse brute du LLM' in printed and 'Sortie interprétée par le moteur' in printed
