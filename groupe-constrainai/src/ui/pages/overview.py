import streamlit as st
from src.ui.data import history,final_experiments,records,summaries,TASKS
from src.ui.components import header,cards,nice_table
from src.ui.charts import bars


def render():
    experiments=history();final=final_experiments(experiments);allrows=records(experiments);rows=records(final)
    header('Génération fiable par LLM','ConstrainAI','Un démonstrateur de recherche à la croisée des modèles de langage et de la vérification symbolique.')
    st.markdown('<div class="hero"><div class="pill">STRUCTURE ≠ FIDÉLITÉ</div><h2>Obtenir une sortie valide.<br>Puis vérifier son exactitude.</h2><p>Découvrez comment les schémas, grammaires et vérificateurs indépendants encadrent les réponses d’un petit modèle de langage — et pourquoi un format parfait n’empêche pas les hallucinations.</p></div>',unsafe_allow_html=True)
    cards([('Expériences historiques',len(experiments)),('Évaluations archivées',len(allrows)),('Évaluations finales',len(rows)),
           ('Évaluations principales',sum(r['primary'] for r in rows)),('Évaluations particulières',sum(not r['primary'] for r in rows))])
    st.subheader('Trois tâches, des critères de correction différents.')
    descriptions={'json':('Extraire sans inventer','Un objet produit complet, une validation JSON Schema et une comparaison aux champs de référence.'),
                  'dsl':('Traduire l’intention en requête','Un langage compact analysé avec Lark et exécuté sur un catalogue synthétique.'),
                  'config':('Vérifier les contraintes','Une configuration de poste de travail vérifiée par Z3, ou un refus justifié.')}
    for col,(task,(title,text)) in zip(st.columns(3),descriptions.items()):
        with col:st.markdown(f'<div class="task-card"><div class="task-tag">{TASKS[task]}</div><h3>{title}</h3><p>{text}</p></div>',unsafe_allow_html=True)
    model=final[0].manifest['configuration']['model'];filename=final[0].manifest['server'].get('model_filename','Indisponible')
    st.caption(f'Modèle local : {model} · {filename} · llama.cpp. Les expériences finales sont explicitement épinglées, jamais choisies par date.')
    st.subheader('Les résultats principaux, sans masquer les échecs')
    for task in TASKS:
        with st.expander(TASKS[task],expanded=task=='json'):
            a=[r for r in summaries(final) if r['task']==task]
            bars(a,{'syntax_valid_rate':'Syntaxe','operational_valid_rate':'Validité opérationnelle','strict_success_rate':'Réussite stricte selon la référence'},TASKS[task],True)
            nice_table(a,['method','n','syntax_valid_count','operational_valid_count','strict_success_count'])
    st.info('M1 : Génération par prompt simple · M2 : Sorties structurées · M3 : Décodage guidé par grammaire · M4 : Post-validation et nouvelles tentatives. Ces stratégies n’offrent pas des garanties sémantiques systématiquement croissantes.')
    st.caption('La page Expérimentations constitue le plan B entièrement hors ligne. La démonstration interactive n’appelle le modèle qu’après un clic explicite.')
