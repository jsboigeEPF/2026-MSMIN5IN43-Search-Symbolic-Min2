from dataclasses import replace
import streamlit as st
from src.ui.french import choice,message_fr
from src.contracts import TestCase,TaskType
from src.ui.data import TASKS,METHODS,cases
from src.ui.components import header,render_record,nice_table
from src.ui import services
from src.validators.z3_validator import check_requirements


def render():
    header('Uniquement sur action explicite','Démonstration interactive','Essayez un cas prédéfini ou votre propre demande. Les démonstrations ne sont jamais ajoutées aux archives expérimentales.')
    st.info('Aucune génération au chargement de la page ou lors d’un changement de filtre. Les résultats restent dans cette session. Pour une démonstration hors ligne, ouvrez Expérimentations.')
    if st.button('Vérifier le serveur local',key='check_server'):
        try:
            server=services.check_server();st.session_state['server_message']='Prêt · '+server.get('model_filename','modèle local attendu')
        except (RuntimeError,ValueError) as exc:st.session_state['server_message']=str(exc)
    if st.session_state.get('server_message'):st.caption(st.session_state['server_message'] if st.session_state['server_message'].startswith('Prêt') else message_fr(st.session_state['server_message']))
    left,right=st.columns([1.2,2])
    task=left.selectbox('Tâche',list(TASKS),format_func=TASKS.get,key='live_task')
    source=right.radio('Origine de la demande',['Existing benchmark case','Custom request'],horizontal=True,format_func=choice,key='live_source')
    preset=source=='Existing benchmark case'
    selected=None
    if preset:
        options=cases(task)
        cid=st.selectbox('Cas du jeu de données',[c.case_id for c in options],key=f'live_case_{task}')
        selected=next(c for c in options if c.case_id==cid)
    mode=st.radio('Mode de génération',['One method','Compare all four'],horizontal=True,format_func=choice,key='live_mode')
    method=st.selectbox('Méthode de génération',list(METHODS),format_func=METHODS.get,key='live_method',disabled=mode=='Compare all four')
    invalid_requirements=False
    with st.form(f'live_form_{task}_{selected.case_id if selected else "custom"}'):
        prompt=st.text_area('Demande originale' if preset else 'Votre demande',value=selected.prompt if preset else '',height=110,
                            disabled=preset,max_chars=6000,key=f'request_{task}_{selected.case_id if selected else "custom"}')
        requirements={}
        if task=='config':
            st.caption('Ces exigences structurées font foi. Elles ne sont pas extraites automatiquement du langage naturel. Les champs optionnels vides restent non renseignés.')
            defaults=selected.context.get('requirements',{}) if selected else {'max_budget':900}
            if preset:
                try:check_requirements(defaults)
                except ValueError:
                    invalid_requirements=True;st.warning('Les exigences de ce cas prédéfini sont invalides. Elles restent inchangées ; consultez ses évaluations archivées dans Expérimentations.')
            cols=st.columns(4)
            b=defaults.get('max_budget')
            budget=cols[0].number_input('Budget maximal (EUR)',value=float(b) if b is not None else None,
                                       min_value=None if preset else 0.01,step=50.0,disabled=preset,key=f'budget_{task}_{selected.case_id if selected else "custom"}')
            specs=[('min_ram_gb','RAM minimale (Go)',int,1),('min_storage_gb','Stockage minimal (Go)',int,1),('min_screen_inches','Écran minimal (pouces)',float,1.0)]
            if budget is not None:requirements['max_budget']=budget
            for col,(key,label,convert,minimum) in zip(cols[1:],specs):
                value=defaults.get(key)
                number=col.number_input(label,value=convert(value) if value is not None else None,min_value=minimum,
                                        step=1 if convert is int else .5,disabled=preset,key=f'{key}_{selected.case_id if selected else "custom"}')
                if number is not None:requirements[key]=number
        st.caption('Qwen2.5-1.5B Q4_K_M · température 0 · graine 42 · 512 tokens au maximum · délai 120 s · M4 : 3 tentatives au maximum. Le fichier .env reste inchangé.')
        submitted=st.form_submit_button('Générer la comparaison' if mode=='Compare all four' else 'Générer une réponse',type='primary',disabled=invalid_requirements)
    if submitted:
        case=selected if preset else TestCase('custom-'+task,TaskType(task),prompt,None,{'requirements':requirements} if task=='config' else {})
        try:
            with st.spinner('Exécution de la démonstration demandée. M4 peut retenter les sorties invalides…'):
                batch=services.run_demo(case,list(METHODS) if mode=='Compare all four' else [method])
            st.session_state.setdefault('demo_batches',[]).append(batch)
            st.session_state['live_error']=None
        except (RuntimeError,ValueError,OSError) as exc:
            st.session_state['live_error']=str(exc)
    if st.session_state.get('live_error'):st.error(message_fr(st.session_state['live_error']))
    batches=st.session_state.get('demo_batches',[])
    if batches:
        st.divider();st.subheader('Démonstrations conservées dans la session')
        index=st.selectbox('Série de démonstration',range(len(batches)),index=len(batches)-1,
                           format_func=lambda i:f"{i+1} · {batches[i]['created_utc']} · {batches[i]['results'][0]['request'][:55]}",key=f'batch_selector_{len(batches)}')
        batch=batches[index]
        nice_table(batch['results'],['task','method','syntax_valid','operational_valid','strict_success','semantic_score','total_tokens','wall_ms','llm_calls'])
        result_tabs=st.tabs([METHODS[r['method']] for r in batch['results']])
        for tab,record in zip(result_tabs,batch['results']):
            with tab:
                render_record(record,record['reference'],{k:v for k,v in batch.items() if k!='results'})
