import streamlit as st
from src.ui.french import choice,message_fr
from src.analysis import FINAL_RUNS
from src.ui.data import history,TASKS,METHODS,filter_records,reference_for
from src.ui.components import header,cards,nice_table,render_record


def render():
    header('Exploration des preuves hors ligne','Expérimentations','Résultats archivés · consultez chaque évaluation réelle sans serveur de modèle.')
    experiments=history()
    cols=st.columns([1.2,1,2.4])
    task=cols[0].selectbox('Tâche',list(TASKS),format_func=TASKS.get,key='archive_task')
    version=cols[1].selectbox('Version du prompt',['All versions','V1','V2','V3'],format_func=choice,key='archive_version')
    candidates=[e for e in experiments if e.task==task and (version=='All versions' or e.version==version)]
    options=[e.run_id for e in candidates];default=FINAL_RUNS[task] if FINAL_RUNS[task] in options else options[0]
    run=cols[2].selectbox('Expérience',options,index=options.index(default),key=f'archive_run_{task}_{version}')
    experiment=next(e for e in candidates if e.run_id==run)
    st.caption(f'{experiment.version} · {experiment.suite.upper()} · Archive sélectionnée explicitement. '+('Expérience finale explicitement retenue.' if run==FINAL_RUNS[task] else 'Expérience de développement, hors comparaison principale.'))
    cols=st.columns(4)
    case_id=cols[0].selectbox('Cas',['All cases']+sorted({r['case_id'] for r in experiment.records}),format_func=choice,key=f'archive_case_{run}')
    method=cols[1].selectbox('Méthode',['All methods']+list(METHODS),format_func=lambda x:METHODS.get(x,choice(x)),key='archive_method')
    outcome=cols[2].selectbox('Résultat',['All outcomes','Strict success','Not strictly correct','No reference verdict','Operational failure'],format_func=choice,key='archive_outcome')
    scope=cols[3].selectbox('Périmètre',['All cases','Main evaluations','Special cases'],format_func=choice,key='archive_scope')
    rows=filter_records(experiment.records,case_id,method,outcome,scope)
    cards([('Évaluations sélectionnées',len(rows)),('Évaluations dans l’archive',len(experiment.records)),('Appels réels dans l’archive',sum(r['llm_calls'] for r in experiment.records))])
    nice_table(rows,['case_id','method','group','status','syntax_valid','operational_valid','strict_success','semantic_score','total_tokens','wall_ms','llm_calls'])
    if not rows:return
    index=st.selectbox('Examiner une évaluation',range(len(rows)),format_func=lambda i:f"{rows[i]['case_id']} · {METHODS[rows[i]['method']]}",key=f'inspect_{run}_{case_id}_{method}_{outcome}_{scope}')
    render_record(rows[index],reference_for(task,rows[index]['case_id']),experiment.provenance)
