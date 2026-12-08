"""Streamlit AppTest coverage with all live calls forbidden unless explicitly tested."""
import json
import socket
import pytest
from streamlit.testing.v1 import AppTest
from src.ui import services
from src.ui.data import history,cases
from src.analysis.archives import ROOT
from src.contracts import GenerationResult


@pytest.fixture
def app(monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError('Unexpected LLM/network call')
    monkeypatch.setattr(services,'check_server',forbidden)
    monkeypatch.setattr(services,'LLMClient',forbidden)
    monkeypatch.setattr(socket.socket,'connect',forbidden)
    return AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()


def go(app,page):
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception,[e.message for e in app.exception]
    assert not app.error,[e.value for e in app.error]
    from src.ui.french import PAGE_LABELS
    expected='ConstrainAI' if page=='Overview' else PAGE_LABELS[page]
    assert any(h.value==expected for h in app.title)
    return app


@pytest.mark.parametrize('page',['Overview','Live Playground','Experiments','Benchmark','Methodology'])
def test_five_pages_work_without_server(app,page):
    go(app,page)


def test_overview_counts_match_common_source(app):
    values={m.label:m.value for m in app.metric}
    experiments=history();rows=[r for e in experiments for r in e.records]
    assert values['Évaluations archivées']==str(len(rows))
    assert values['Expériences historiques']==str(len(experiments))
    assert values['Évaluations finales']=='360' and values['Évaluations principales']=='344'


def test_archive_filters_and_special_cases_no_calls(app):
    go(app,'Experiments')
    app.selectbox(key='archive_task').set_value('config').run()
    app.selectbox(key='archive_scope').set_value('Special cases').run()
    assert not app.exception
    assert next(m.value for m in app.metric if m.label=='Évaluations sélectionnées')=='8'
    app.selectbox(key='archive_method').set_value('grammar').run()
    assert next(m.value for m in app.metric if m.label=='Évaluations sélectionnées')=='2'
    app.selectbox(key='archive_outcome').set_value('Strict success').run()
    assert next(m.value for m in app.metric if m.label=='Évaluations sélectionnées')=='0'


@pytest.mark.parametrize('task',['json','dsl','config'])
def test_benchmark_task_and_scope_render(app,task):
    go(app,'Benchmark');app.selectbox(key='benchmark_task').set_value(task).run()
    app.radio(key='benchmark_scope').set_value('Special cases').run()
    assert not app.exception
    app.radio(key='benchmark_scope').set_value('All executed cases').run()
    assert not app.exception


def test_live_switches_never_generate(app):
    go(app,'Live Playground')
    app.radio(key='live_source').set_value('Custom request').run()
    app.radio(key='live_mode').set_value('Compare all four').run()
    app.selectbox(key='live_task').set_value('config').run()
    assert not app.exception
    assert 'demo_batches' not in app.session_state


def test_invalid_config_case_is_preserved_and_submit_disabled(app):
    go(app,'Live Playground');app.selectbox(key='live_task').set_value('config').run()
    app.selectbox(key='live_case_config').set_value('CFG-029').run()
    assert not app.exception
    assert next(b for b in app.button if b.label=='Générer une réponse').disabled


def test_server_error_keeps_session_results(app,monkeypatch):
    go(app,'Live Playground')
    monkeypatch.setattr(services,'check_server',lambda *a: (_ for _ in ()).throw(RuntimeError('Server unavailable; offline archive remains available')))
    app.button(key='check_server').click().run()
    next(b for b in app.button if b.label=='Générer une réponse').click().run()
    assert not app.exception and any('indisponible' in x.value for x in app.error)


def test_explicit_comparison_and_rerun_persistence(app,monkeypatch):
    outputs=[json.dumps(cases('json')[0].expected)]*4
    calls=[]
    class Fake:
        def generate(self,prompt,**kw):calls.append(prompt);return GenerationResult(outputs[len(calls)-1],0,10,5)
    monkeypatch.setattr(services,'LLMClient',lambda c:Fake())
    monkeypatch.setattr(services,'check_server',lambda c=None:{'model_filename':'simulated'})
    go(app,'Live Playground');app.radio(key='live_mode').set_value('Compare all four').run()
    assert not calls
    next(b for b in app.button if b.label=='Générer la comparaison').click().run()
    assert not app.exception,[e.message for e in app.exception]
    assert len(calls)==4 and len(app.session_state['demo_batches'])==1
    assert all(r['strict_success'] for r in app.session_state['demo_batches'][0]['results'])
    app.run();go(app,'Overview');go(app,'Live Playground')
    assert len(calls)==4 and len(app.session_state['demo_batches'])==1


def test_custom_generation_has_no_reference_score(app,monkeypatch):
    class Fake:
        def generate(self,*a,**kw):return GenerationResult(json.dumps(cases('json')[-5].expected),0,None,None)
    monkeypatch.setattr(services,'LLMClient',lambda c:Fake())
    monkeypatch.setattr(services,'check_server',lambda c=None:{'model_filename':'simulated'})
    go(app,'Live Playground');app.radio(key='live_source').set_value('Custom request').run()
    app.text_area(key='request_json_custom').set_value('An unspecified product.').run()
    next(b for b in app.button if b.label=='Générer une réponse').click().run()
    assert not app.exception,[e.message for e in app.exception]
    r=app.session_state['demo_batches'][0]['results'][0]
    assert r['semantic_score'] is None and r['strict_success'] is None and r['total_tokens'] is None


def test_custom_config_optional_requirements_remain_absent(app,monkeypatch):
    class Fake:
        def generate(self,*a,**kw):return GenerationResult('{"no_solution":true}',0,10,5)
    monkeypatch.setattr(services,'LLMClient',lambda c:Fake())
    monkeypatch.setattr(services,'check_server',lambda c=None:{'model_filename':'simulated'})
    go(app,'Live Playground');app.selectbox(key='live_task').set_value('config').run()
    app.radio(key='live_source').set_value('Custom request').run()
    app.text_area(key='request_config_custom').set_value('Configure a workstation.').run()
    assert all(x.value is None for x in app.number_input if x.label in ('RAM minimale (Go)','Stockage minimal (Go)','Écran minimal (pouces)'))
    next(b for b in app.button if b.label=='Générer une réponse').click().run()
    assert not app.exception,[e.message for e in app.exception]
    r=app.session_state['demo_batches'][0]['results'][0]
    assert r['public_requirements']=={'max_budget':900.0}
    assert r['semantic_score'] is None


def test_interactive_chart_has_inline_measured_values(app):
    chart=app.get('arrow_vega_lite_chart')[0]
    spec=json.loads(chart.proto.spec)
    values=spec['layer'][0]['data']['values']
    assert len(values)==12 and all(isinstance(r['value'],float) for r in values)
    measured={r['method']:r['value'] for r in values if r['metric']=='Syntaxe'}
    assert measured['baseline']==25/30 and measured['structured']==1
