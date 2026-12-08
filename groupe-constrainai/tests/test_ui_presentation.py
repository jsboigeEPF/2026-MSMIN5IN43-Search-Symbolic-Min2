"""Garanties de présentation : ordre, données brutes et libellés lisibles."""
from copy import deepcopy
import json
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src.analysis.archives import ROOT
from src.ui.data import METHODS,filter_records
from src.ui.components import presentation_table
from src.ui import services


def test_table_orders_methods_per_case_without_changing_sources():
    rows=[{'case_id':case,'method':method,'semantic_score':None,'n':30}
          for case in ('B','A') for method in reversed(METHODS)]
    original=deepcopy(rows)
    table=presentation_table(rows)
    assert table['Méthode'].tolist()==list(METHODS.values())*2
    assert table['Cas'].tolist()==['A']*4+['B']*4
    assert table['Score propre à la tâche'].isna().all()
    assert table['Demandes'].tolist()==[30]*8
    assert rows==original


def test_archive_picker_uses_same_case_and_method_order_as_table():
    rows=[{'case_id':c,'method':m} for c in ('B','A') for m in reversed(METHODS)]
    assert [(r['case_id'],r['method']) for r in filter_records(rows)]==[(c,m) for c in ('A','B') for m in METHODS]


def test_charts_have_ordered_legends_wrapped_labels_and_measured_data(monkeypatch):
    from src.ui import charts
    specs=[]
    monkeypatch.setattr(charts.st,'vega_lite_chart',lambda spec,**kwargs:specs.append(spec))
    monkeypatch.setattr(charts.st,'markdown',lambda *a,**k:None)
    rows=[{'method':m,'n':30,'syntax_valid_rate':.5,'strict_success_rate':None} for m in reversed(METHODS)]
    original=deepcopy(rows)
    charts.bars(rows,{'syntax_valid_rate':'Validité syntaxique','strict_success_rate':'Réussite stricte selon la référence'},'Résultats',True)
    layer=specs[0]['layer'][0];encoding=layer['encoding']
    assert encoding['color']['sort']==list(METHODS)
    assert encoding['color']['legend']['values']==list(METHODS)
    assert encoding['color']['legend']['orient']=='top'
    assert encoding['xOffset']['sort']==list(METHODS)
    assert encoding['y']['scale']['domain']==[0,1]
    assert specs[0]['params'][0]['select']['zoom']=='wheel![event.shiftKey]'
    assert encoding['x']['axis']['labelLimit']==0
    assert encoding['x']['axis']['labelOverlap'] is False
    assert 'labelExpr' in encoding['x']['axis']
    values=layer['data']['values']
    assert [r['value'] for r in values[:4]]==[.5]*4
    assert all(pd.isna(r['value']) for r in values[4:])
    assert rows==original
    charts.evolution([{'task':'json','method':m,'version':'V1','suite':'smoke',
                       'strict_success_rate':.5,'run_id':'proof','n':6} for m in reversed(METHODS)],'json')
    assert specs[1]['layer'][0]['encoding']['color']['sort']==list(METHODS)


@pytest.mark.parametrize('task',['json','dsl','config'])
def test_benchmark_tables_and_charts_are_ordered_offline(monkeypatch,task):
    def forbidden(*a,**k):raise AssertionError('Aucun appel LLM pendant la vérification visuelle')
    monkeypatch.setattr(services,'LLMClient',forbidden)
    monkeypatch.setattr(services,'check_server',forbidden)
    at=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
    at.sidebar.radio[0].set_value('Benchmark').run()
    assert not at.error,[e.value for e in at.error]
    at.selectbox(key='benchmark_task').set_value(task).run()
    assert not at.exception
    for table in at.dataframe:
        frame=table.value
        assert not [c for c in frame if '_' in c]
        if 'Méthode' in frame:
            # Une ligne par méthode dans les tableaux agrégés de chaque version.
            if 'Expérience' in frame:
                for _,group in frame.groupby('Expérience',sort=False):assert group['Méthode'].tolist()==list(METHODS.values())
            else:assert frame['Méthode'].tolist()==list(METHODS.values())
    for item in at.get('arrow_vega_lite_chart'):
        encoding=json.loads(item.proto.spec)['layer'][0]['encoding']
        assert encoding['color']['scale']['domain']==list(METHODS)
        assert encoding['color']['legend']['values']==list(METHODS)


def test_column_width_accounts_for_values_without_changing_them():
    from src.ui.components import table_column_width
    values=pd.Series(['Smoke','Expérience complète Full',None])
    original=values.copy(deep=True)
    assert table_column_width('Suite',values)>=len('Expérience complète Full')*7+25
    pd.testing.assert_series_equal(values,original)


def test_empty_json_scope_does_not_hide_costs_and_history(monkeypatch):
    def forbidden(*a,**k):raise AssertionError('Aucun appel LLM')
    monkeypatch.setattr(services,'LLMClient',forbidden)
    at=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
    at.sidebar.radio[0].set_value('Benchmark').run()
    assert not at.error,[e.value for e in at.error]
    at.radio(key='benchmark_scope').set_value('Special cases').run()
    assert not at.exception
    assert [t.label for t in at.tabs]==['Validité et fidélité','Coûts et nouvelles tentatives','Évolution des prompts']
    assert any('restent accessibles' in x.value for x in at.info)
    assert any('Demandes' in t.value and set(t.value['Demandes'])=={30} for t in at.dataframe)
    assert at.radio(key='evolution_suite')


def test_config_special_scope_explains_independent_groups(monkeypatch):
    def forbidden(*a,**k):raise AssertionError('Aucun appel LLM')
    monkeypatch.setattr(services,'LLMClient',forbidden)
    at=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
    at.sidebar.radio[0].set_value('Benchmark').run()
    assert not at.error,[e.value for e in at.error]
    at.selectbox(key='benchmark_task').set_value('config').run()
    at.radio(key='benchmark_scope').set_value('Special cases').run()
    assert not at.exception
    assert any('Sous-périmètres indépendants' in x.value and 'exigences invalides' in x.value for x in at.caption)
    denominators=[set(t.value['Demandes']) for t in at.dataframe if 'Demandes' in t.value]
    for n in (2,18,10,30):assert {n} in denominators


def test_special_config_chart_transmits_unknown_as_json_null(monkeypatch):
    from src.ui import charts
    from src.analysis import load_final,aggregate
    specs=[]
    monkeypatch.setattr(charts.st,'vega_lite_chart',lambda spec,**kwargs:specs.append(spec))
    monkeypatch.setattr(charts.st,'markdown',lambda *a,**k:None)
    rows=[r for r in aggregate([r for e in load_final() for r in e.records],'special') if r['task']=='config']
    original=deepcopy(rows)
    charts.bars(rows,{'syntax_valid_rate':'Syntaxe','strict_success_rate':'Réussite stricte'},'Exigences invalides',True)
    encoded=json.dumps(specs[0],allow_nan=False)
    values=specs[0]['layer'][0]['data']['values']
    assert [r['value'] for r in values[:4]]==[.5,1.0,.5,1.0]
    assert [r['value'] for r in values[4:]]==[None]*4
    assert 'null' in encoded and rows==original
