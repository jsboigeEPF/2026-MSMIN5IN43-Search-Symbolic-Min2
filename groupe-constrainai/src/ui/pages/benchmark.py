import streamlit as st
from src.ui.french import choice,message_fr
from src.analysis import aggregate
from src.ui.data import history,final_experiments,records,TASKS
from src.ui.components import header,cards,nice_table
from src.ui.charts import bars,evolution


def render():
    header('Expériences épinglées · métriques vérifiées','Analyse comparative','Comparez les méthodes au sein de chaque tâche. Aucun score sémantique global n’est calculé.')
    experiments=history();final=final_experiments(experiments);rows=records(final)
    cards([('Évaluations finales',len(rows)),('Évaluations principales',sum(r['primary'] for r in rows)),
           ('Évaluations particulières',sum(not r['primary'] for r in rows)),('Appels archivés',sum(r['llm_calls'] for r in rows))])
    with st.expander('Sélection finale explicite et provenance'):
        nice_table([{'task':e.task,'version':e.version,'run_id':e.run_id,'suite':e.suite} for e in final])
    task=st.selectbox('Tâche analysée',list(TASKS),format_func=TASKS.get,key='benchmark_task')
    scope=st.radio('Périmètre de validité et de fidélité',['Main evaluations','All executed cases','Special cases'],horizontal=True,format_func=choice,key='benchmark_scope')
    scope_key={'Main evaluations':'primary','All executed cases':'all','Special cases':'special'}[scope]
    selected=[r for r in aggregate(rows,scope_key) if r['task']==task]
    st.caption('Ce filtre concerne uniquement l’onglet Validité et fidélité. Les coûts couvrent toujours les 30 cas exécutés ; l’évolution conserve les séries de développement de la tâche.')
    tabs=st.tabs(['Validité et fidélité','Coûts et nouvelles tentatives','Évolution des prompts'])
    with tabs[0]:
        if not selected:
            st.info('Cette tâche ne comporte pas de cas dans ce périmètre. Les coûts et l’évolution des prompts restent accessibles dans les autres onglets.')
        else:
            n=selected[0]['n']
            st.caption(f'{n} demandes par méthode dans ce périmètre. La validité opérationnelle a un sens propre à chaque tâche.')
            bars(selected,{'syntax_valid_rate':'Syntaxe','structure_valid_all_rate':'Structure prouvée valide','operational_valid_rate':'Validité opérationnelle','strict_success_rate':'Réussite stricte'},TASKS[task]+' · validité',True)
            nice_table(selected,['method','n','syntax_valid_count','structure_valid_count','structure_valid_n','operational_valid_count','strict_success_count','strict_success_n'])
            if task=='json':
                st.caption('Score historique : accord sur dix champs. Score renseigné : moyenne par cas sur les champs de référence non null. Le taux d’hallucination dépend de la couverture des objets valides.')
                bars(selected,{'semantic_score_mean':'Accord sur dix champs','explicit_field_score_mean':'Score sur les champs renseignés','hallucination_rate':'Taux d’hallucination'},'JSON · fidélité et hallucinations',True)
                nice_table(selected,['method','semantic_score_mean','semantic_score_n','explicit_field_score_mean','explicit_field_score_n','hallucinations','null_analyzed','null_total','provided_correct','provided_analyzed','provided_total','provided_erased'])
            elif task=='dsl':
                st.caption('Le F1 est conditionnel aux requêtes analysables ; l’équivalence et la réussite stricte portent sur toutes les recherches du périmètre principal. Consultez les dénominateurs disponibles.')
                bars(selected,{'f1_mean':'F1 conditionnel','conditions_equivalent_all_rate':'Équivalence logique','semantic_score_mean':'Score de synthèse'},'DSL · composantes sémantiques',True)
                nice_table(selected,['method','f1_mean','f1_n','conditions_equivalent_count','conditions_equivalent_n','semantic_score_mean','semantic_score_n'])
            else:
                st.caption('Le score partiel porte sur les exigences demandées de budget et de matériel, pas sur tous les invariants. Un refus justifié est une réussite ; un refus sur une demande faisable est une erreur.')
                nice_table(selected,['method','valid_count','correct_refusal_count','wrong_refusal_count','unknown_count','semantic_score_mean','semantic_score_n'])
                with st.expander('Zoom T3 : 18 demandes faisables et 10 infaisables',expanded=scope_key!='special'):
                    st.caption('Sous-périmètres indépendants du filtre ci-dessus : les 28 demandes aux exigences valides du Full V1. Les deux exigences invalides n’appartiennent à aucun de ces groupes et ne reçoivent pas de score de référence.')
                    for group in ('feasible','infeasible'):
                        a=aggregate(rows,group)
                        label='18 demandes faisables — configurations' if group=='feasible' else '10 demandes infaisables — refus'
                        st.markdown('**'+label+'**')
                        bars(a,{'strict_success_rate':'Réussite stricte'},label,True)
                        nice_table(a,['method','n','valid_count','correct_refusal_count','wrong_refusal_count','strict_success_count'])
    with tabs[1]:
        st.caption('Les coûts ci-dessous couvrent tous les cas exécutés : 30 par tâche et méthode, exclusions comprises. La durée autour du moteur inclut les validations et nouvelles tentatives M4, mais exclut les écritures et l’évaluation de référence.')
        allrows=[r for r in aggregate(rows,'all') if r['task']==task]
        bars(allrows,{'total_tokens_mean':'Tokens par demande'},'Tokens cumulés par demande')
        bars(allrows,{'wall_ms_mean':'Moyenne (ms)','wall_ms_median':'Médiane (ms)'},'Durée autour du moteur · millisecondes')
        nice_table(allrows,['method','n','prompt_tokens','completion_tokens','total_tokens','total_tokens_mean','wall_ms_mean','wall_ms_median','llm_calls','retried','operational_recovery','semantic_recovery','retry_failed'])
        st.caption('Une réparation opérationnelle n’est pas une récupération sémantique. Aucune causalité de vitesse n’est affirmée : cache, ordre et charge serveur ne sont pas contrôlés.')
    with tabs[2]:
        suite=st.radio('Suite de développement',['smoke','full'],format_func=choice,horizontal=True,key='evolution_suite')
        a=[r for r in aggregate(records(experiments)) if r['task']==task and r['suite']==suite]
        evolution(a,task)
        nice_table(a,['version','suite','run_id','method','n','strict_success_count','strict_success_rate','semantic_score_mean','total_tokens','llm_calls'])
        st.warning('Développement après observation, et non évaluation indépendante. Les versions sans Full restent sans mesure. Les suites Smoke et Full ne sont pas regroupées.')
