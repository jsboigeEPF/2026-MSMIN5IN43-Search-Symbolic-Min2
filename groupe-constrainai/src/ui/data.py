"""Read-only access to the validated common benchmark API."""
import json
from pathlib import Path
import streamlit as st
from src.analysis import load_history, FINAL_RUNS, aggregate
from src.analysis.archives import ROOT
from src.contracts import TestCase, TaskType

TASKS = {'json':'T1 · Extraction JSON', 'dsl':'T2 · Génération de requêtes DSL', 'config':'T3 · Configuration Z3'}
METHODS = {'baseline':'M1 — Génération par prompt simple', 'structured':'M2 — Sorties structurées',
           'grammar':'M3 — Décodage guidé par grammaire', 'post_validation':'M4 — Post-validation et nouvelles tentatives'}
COLORS = {'baseline':'#0072B2','structured':'#E69F00','grammar':'#009E73','post_validation':'#CC79A7'}


@st.cache_data(show_spinner=False)
def history():
    return load_history()


def final_experiments(experiments):
    return [next(e for e in experiments if e.run_id==run) for run in FINAL_RUNS.values()]


def records(experiments):
    return [r for e in experiments for r in e.records]


def summaries(experiments, scope='primary'):
    return aggregate(records(experiments),scope)


def cases(task):
    name={'json':'json_cases.json','dsl':'dsl_cases.json','config':'config_cases.json'}[task]
    rows=json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
    return [TestCase(**{**r,'task':TaskType(task)}) for r in rows]


def reference_for(task, case_id):
    return next((c.expected for c in cases(task) if c.case_id==case_id),None)


def filter_records(rows, case_id='All cases', method='All methods', outcome='All outcomes', scope='All cases'):
    selected=[]
    for r in rows:
        if case_id!='All cases' and r['case_id']!=case_id:continue
        if method!='All methods' and r['method']!=method:continue
        if scope=='Main evaluations' and not r['primary']:continue
        if scope=='Special cases' and r['primary']:continue
        if outcome=='Strict success' and r['strict_success'] is not True:continue
        if outcome=='Not strictly correct' and r['strict_success'] is not False:continue
        if outcome=='No reference verdict' and r['strict_success'] is not None:continue
        if outcome=='Operational failure' and r['operational_valid']:continue
        selected.append(r)
    return sorted(selected,key=lambda r:(r['case_id'],list(METHODS).index(r['method'])))
