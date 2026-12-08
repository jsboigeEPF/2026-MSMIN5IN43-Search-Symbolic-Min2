"""Vérification linguistique de la présentation, sans appel au modèle."""
import json
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from src.analysis import load_final,aggregate
from src.analysis.archives import ROOT
from src.ui import services
from src.ui.data import METHODS,filter_records
from src.ui.french import PAGE_LABELS


def test_method_names_match_notebook_and_user_vocabulary():
    from src.analysis.plots import LABELS
    assert METHODS==LABELS
    assert list(METHODS.values())==['M1 — Génération par prompt simple','M2 — Sorties structurées',
       'M3 — Décodage guidé par grammaire','M4 — Post-validation et nouvelles tentatives']


@pytest.mark.parametrize('page',PAGE_LABELS)
def test_french_page_titles_and_navigation_without_llm(monkeypatch,page):
    def forbidden(*args,**kwargs):raise AssertionError('Appel au modèle interdit pendant la francisation')
    monkeypatch.setattr(services,'check_server',forbidden)
    monkeypatch.setattr(services,'LLMClient',forbidden)
    at=AppTest.from_file(str(ROOT/'src/app.py'),default_timeout=30).run()
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception
    assert list(at.sidebar.radio[0].options)==list(PAGE_LABELS.values())
    title='ConstrainAI' if page=='Overview' else PAGE_LABELS[page]
    assert at.title[0].value==title


def test_internal_identifiers_and_denominators_are_preserved():
    rows=[r for e in load_final() for r in e.records]
    assert len(rows)==360 and len(filter_records(rows,scope='Main evaluations'))==344
    assert len(filter_records(rows,scope='Special cases'))==16
    data={a['task']:{m['method']:m for m in aggregate(rows) if m['task']==a['task']} for a in aggregate(rows)}
    assert data['json']['baseline']['strict_success_count']==1
    assert data['dsl']['structured']['conditions_equivalent_all_rate']==19/28
    assert data['config']['baseline']['structure_valid_all_rate']==17/28


def test_translated_figures_use_unchanged_numeric_heights():
    import pandas as pd
    import matplotlib.pyplot as plt
    from src.analysis.plots import grouped
    rows=aggregate([r for e in load_final() for r in e.records])
    fig=grouped(pd.DataFrame(rows),'config',['structure_valid_all_rate'],['Structure prouvée valide'],
                'Vérification numérique','Taux (%)',True)
    assert [p.get_height() for p in fig.axes[0].patches]==pytest.approx([100*17/28,100,100,100*13/28])
    plt.close(fig)
