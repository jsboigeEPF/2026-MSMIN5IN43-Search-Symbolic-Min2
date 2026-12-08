"""Présentation française des résultats, avec accès aux preuves originales."""
from html import escape
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from src.ui.data import TASKS,METHODS
from src.ui.french import COLUMNS,STATUS,choice,message_fr,validation_message_fr


def unknown(value,precision=3):
    if value is None or (isinstance(value,float) and pd.isna(value)):return 'Indisponible'
    if isinstance(value,bool):return 'Oui' if value else 'Non'
    return f'{value:,.{precision}f}'.replace(',', '\u202f').replace('.', ',') if isinstance(value,float) else str(value)


def verdict(value):
    return 'Valide' if value is True else 'Invalide' if value is False else 'Indéterminé'


def header(eyebrow,title,description):
    st.markdown(f'<div class="eyebrow">{escape(eyebrow)}</div>',unsafe_allow_html=True)
    st.title(title)
    st.markdown(description)


def cards(items):
    columns=st.columns(len(items))
    for col,(label,value) in zip(columns,items):col.metric(label,value)


def presentation_table(rows,columns=None):
    """Copie de présentation : libellés et tri uniquement, jamais les preuves."""
    frame=pd.DataFrame(rows)
    if frame.empty:return frame
    if columns:frame=frame[[c for c in columns if c in frame]]
    if 'method' in frame:
        frame['_order']=frame.method.map({m:i for i,m in enumerate(METHODS)})
        frame=frame.sort_values([k for k in ('task','run_id','version','suite','case_id') if k in frame]+['_order'],kind='stable').drop(columns='_order')
        frame['method']=frame.method.map(METHODS)
    if 'task' in frame:frame['task']=frame.task.map(TASKS)
    frame=frame.rename(columns={'n':'Demandes','method':'Méthode','task':'Tâche','run_id':'Expérience','case_id':'Cas',
        'syntax_valid_count':'Syntaxe valide','operational_valid_count':'Validité opérationnelle','strict_success_count':'Réussites strictes',
        'structure_valid_count':'Structure prouvée valide','structure_valid_n':'Verdicts de structure disponibles','strict_success_n':'Verdicts stricts disponibles',
        'wall_ms':'Durée autour du moteur (ms)','wall_ms_mean':'Durée moyenne (ms)','wall_ms_median':'Durée médiane (ms)',
        'llm_calls':'Appels LLM','total_tokens':'Tokens totaux','total_tokens_mean':'Tokens par demande',
        'semantic_score':'Score propre à la tâche','semantic_score_mean':'Score moyen propre à la tâche'})
    frame=frame.rename(columns=COLUMNS)
    for key in ('Groupe','Statut','Suite'):
        if key in frame:frame[key]=frame[key].map(lambda v:STATUS.get(v,choice(v)))
    return frame


def table_column_width(name,values):
    """Dimensionner les cellules lisibles sans modifier leurs valeurs."""
    minimum={'Méthode':350,'Stratégie':350,'Expérience':290,'Mécanisme':400,'Limite':500,'Contrainte':280}.get(name,90)
    longest=max([len(name),*(len(str(v)) for v in values.dropna())])
    return max(minimum,min(500,longest*7+25))


def nice_table(rows,columns=None):
    frame=presentation_table(rows,columns)
    if frame.empty:
        st.info('Aucune mesure ne correspond à cette sélection.');return
    config={name:st.column_config.Column(name,width=table_column_width(name,frame[name]),help=name) for name in frame}
    st.dataframe(frame,use_container_width=True,hide_index=True,column_config=config,
                 height=min(530,(len(frame)+1)*35+3))
    st.markdown('<div class="table-hint">Faites défiler le tableau horizontalement pour consulter toutes les colonnes.</div>',unsafe_allow_html=True)


def constraint_rows(details,requirements):
    labels={'C1_UNKNOWN_PRODUCT':'Existence des produits','C2_CATEGORY':'Catégories correctes','C3_BUDGET':'Budget total',
            'C4_STOCK':'Disponibilité en stock','C5_RAM':'RAM minimale','C6_STORAGE':'Stockage minimal',
            'C7_SCREEN':'Taille minimale de l’écran','C8_CONNECTION':'Compatibilité des périphériques'}
    optional={'C5_RAM':'min_ram_gb','C6_STORAGE':'min_storage_gb','C7_SCREEN':'min_screen_inches'}
    rows=[]
    for code,label in labels.items():
        if code in optional and optional[code] not in (requirements or {}):
            status='Non demandé'
        elif details.get('refusal'):
            status='Refus : consulter la faisabilité'
        elif code in details.get('violations',[]):status='Violée'
        elif any(s.startswith(code) for s in details.get('skipped',[])):status='Non vérifiée / non prouvée'
        elif details.get('status') not in ('valid','invalid_configuration'):status='Indéterminé'
        elif 'C1_UNKNOWN_PRODUCT' in details.get('violations',[]) and code in ('C2_CATEGORY','C4_STOCK'):
            status='Vérification partielle : produit inconnu'
        else:status='Satisfaite'
        rows.append({'constraint':label,'code':code,'verdict':status})
    return rows


def render_record(record,reference=None,provenance=None):
    raw=record['archive_record'];g=raw['generation'];task=record['task']
    available=record.get('reference_available',reference is not None)
    origin=record.get('origin','Résultats archivés')
    if origin.startswith('Live Demo'):origin='Démonstration en direct — hors résultats expérimentaux'
    st.markdown(f'<div class="result-label">{escape(origin)}</div>',unsafe_allow_html=True)
    st.subheader(f"{record['case_id']} · {METHODS[record['method']]}")
    st.write(record['request'])
    cards([('Syntaxe',verdict(record['syntax_valid'])),('Validité opérationnelle',verdict(record['operational_valid'])),
           ('Réussite stricte selon la référence',unknown(record['strict_success'])),('Tokens totaux',unknown(record['total_tokens'],0))])
    st.caption(f"Durée autour du moteur : {unknown(record['wall_ms'],1)} ms · Appels : {record['llm_calls']} · "
               f"Score de référence propre à la tâche : {unknown(record['semantic_score']) if available else 'Indisponible — aucune référence'}")
    if g['error']:
        st.error(message_fr(g['error']))
        with st.expander('Détail technique original'):st.code(g['error'],language='text')
    tabs=st.tabs(['Résultat','Validation','Référence','Prompts et tentatives','Provenance'])
    with tabs[0]:
        last=raw['attempts'][-1]['generation']['output'] if raw['attempts'] else g['output']
        st.markdown('**Réponse brute du LLM — inchangée**')
        st.code(last,language='text')
        if last!=g['output']:
            st.markdown('**Sortie interprétée par le moteur**')
            st.code(g['output'],language='text')
        interpretation=record.get('interpretation')
        if interpretation is None:
            from src.ui.services import interpret
            from src.contracts import TestCase,TaskType
            interpretation=interpret(TaskType(task),g['output'],record['operational_valid'],TestCase('public',TaskType(task),'',None))
        if 'object' in interpretation:
            st.markdown('**JSON analysé — affichage uniquement, sans réparation**');st.json(interpretation['object'])
        if 'parsed_query' in interpretation:
            st.markdown('**Résultat de l’analyse Lark**');st.json(interpretation['parsed_query'])
        if 'products' in interpretation:
            st.markdown('**Produits du catalogue**')
            if interpretation['products']:nice_table(interpretation['products'])
            else:st.info('Aucun produit du catalogue sélectionné ou retourné.')
        if interpretation.get('interpretation_error'):
            st.caption('Analyse indisponible ; aucune réparation de la sortie n’a été effectuée.')
            with st.expander('Détail original de l’analyse'):st.code(interpretation['interpretation_error'],language='text')
    with tabs[1]:
        operational=raw.get('operational',raw.get('validation',{}))
        st.markdown('**Validation opérationnelle indépendante**')
        for error in operational.get('errors',[]):st.warning(validation_message_fr(error))
        st.markdown('**Verdict : '+verdict(record['operational_valid'])+'**')
        with st.expander('Preuves techniques originales de validation'):
            st.json(operational)
            st.caption('Champs et messages techniques originaux conservés sans modification.')
        details=raw.get('details')
        if details:
            st.caption('Le champ technique semantic_score du validateur mesure partiellement les exigences du solveur ; il ne s’agit pas d’un score de référence externe.')
            cards([('Solveur de sélection',unknown(details.get('solver_status')).upper()),
                   ('Solveur de faisabilité',unknown(details.get('feasibility')).upper()),
                   ('Prix total (EUR)',unknown(details.get('total_price'),2))])
            nice_table(constraint_rows(details,record.get('public_requirements')))
            with st.expander('Explication Z3 complète'):st.json(details)
        if record.get('operational_recovery'):
            st.info('Une nouvelle tentative a rétabli la validité opérationnelle, sans garantir l’exactitude sémantique.')
        if record.get('semantic_recovery'):st.success('Une nouvelle tentative a aussi rétabli l’exactitude stricte selon la référence.')
    with tabs[2]:
        if not available:
            st.info('Cette demande personnalisée n’a pas de référence de benchmark. Les scores sémantiques de référence sont indisponibles ; les vérifications opérationnelles restent applicables.')
            if task=='config':st.caption('Z3 peut vérifier indépendamment les exigences et les refus ; ce résultat n’est pas un score de référence de benchmark.')
        else:
            st.caption('La référence est utilisée uniquement après génération, jamais transmise au modèle ni au retour correctif M4.')
            st.json(reference if reference is not None else record.get('reference'))
            metrics=raw.get('evaluation')
            if metrics:st.json(metrics)
            if task=='json' and record.get('field_errors') is not None and record['operational_valid']:
                ref=reference if reference is not None else record.get('reference',{})
                st.write('Champs corrects :',', '.join(COLUMNS.get(k,k) for k in ref if k not in record['field_errors']) or 'Aucun')
                st.write('Champs hallucinés :',', '.join(COLUMNS.get(k,k) for k in record.get('hallucinated_fields',[])) or 'Aucun')
                st.write('Faits omis :',', '.join(COLUMNS.get(k,k) for k in record.get('lost_fields',[])) or 'Aucun')
    with tabs[3]:
        for i,a in enumerate(raw['attempts'],1):
            with st.expander(f"Tentative {i} · {unknown(a['generation']['prompt_tokens'],0)} tokens en entrée · {unknown(a['generation']['completion_tokens'],0)} tokens en sortie",expanded=i==1):
                st.markdown('**Prompt exact transmis au modèle**');st.code(a['prompt'],language='text')
                st.markdown('**Réponse brute**');st.code(a['generation']['output'],language='text')
                st.json({k:v for k,v in a['generation'].items() if k!='output'})
    with tabs[4]:
        if provenance:st.json(provenance)
        st.download_button('Télécharger ce résultat',json.dumps(record,ensure_ascii=False,indent=2,default=str),
                           file_name=f"{record['case_id']}_{record['method']}.json",mime='application/json',
                           key=f"download_{record.get('run_id',origin)}_{record['case_id']}_{record['method']}")
