"""Interactive views of validated aggregates, not new scientific calculations."""
import altair as alt
import pandas as pd
import json
import math
import textwrap
import streamlit as st
from src.ui.data import METHODS,COLORS


def display_chart(chart):
    # Keep small presentation datasets as native JSON inside the layer. This
    # avoids Arrow transport differences between installed Streamlit/Vega versions.
    with alt.data_transformers.enable('default',consolidate_datasets=False):
        spec=chart.to_dict()
    root={k:spec.pop(k) for k in ('$schema','config','height','title','params') if k in spec}
    root['config']={**root.get('config',{}), 'view':{'stroke':None},
        'axis':{'labelFontSize':12,'titleFontSize':12},
        'legend':{'labelFontSize':12,'titleFontSize':12}}
    if 'layer' in spec:root.update(spec)
    else:root['layer']=[spec]
    # Les inconnues pandas peuvent devenir NaN lors du passage en dictionnaire.
    # JSON n’autorise pas NaN : transmettre null, sans inventer une barre à zéro.
    def json_value(value):
        if isinstance(value,dict):return {k:json_value(v) for k,v in value.items()}
        if isinstance(value,list):return [json_value(v) for v in value]
        if isinstance(value,float) and not math.isfinite(value):return None
        return value
    st.vega_lite_chart(json_value(root),use_container_width=True)


def readable_interaction(chart):
    # Le défilement normal de la page ne doit pas changer l’échelle des valeurs.
    return chart.add_params(alt.selection_interval(bind='scales',encodings=['y'],
        on='[mousedown[event.shiftKey], window:mouseup] > window:mousemove!',
        zoom='wheel![event.shiftKey]'))


def bars(rows,fields,title,percent=False):
    frame=pd.DataFrame(rows)
    if frame.empty:st.info('Aucune mesure pour ce périmètre.');return
    long=frame.melt(id_vars=['method','n'],value_vars=list(fields),var_name='metric',value_name='value')
    long['metric']=long.metric.map(fields);long['method_label']=long.method.map(METHODS)
    wrapped={label:textwrap.wrap(label,width=12,break_long_words=False) for label in fields.values()}
    axis=alt.Axis(labelAngle=0,labelExpr=json.dumps(wrapped,ensure_ascii=False)+'[datum.label]',
                  labelLimit=0,labelPadding=10,labelOverlap=False,labelFontSize=10)
    st.markdown('**'+title+'**')
    chart=alt.Chart(long).mark_bar(cornerRadiusTopLeft=3,cornerRadiusTopRight=3).encode(
        x=alt.X('metric:N',title=None,sort=list(fields.values()),axis=axis),
        xOffset=alt.XOffset('method:N',sort=list(METHODS)),
        y=alt.Y('value:Q',title='Taux' if percent else 'Valeur',axis=alt.Axis(format='.0%' if percent else '~s'),stack=None,scale=alt.Scale(domain=[0,1]) if percent else alt.Scale(zero=True)),
        color=alt.Color('method:N',scale=alt.Scale(domain=list(COLORS),range=list(COLORS.values())),
                        sort=list(METHODS),legend=alt.Legend(title='Méthode',orient='top',direction='horizontal',columns=4,values=list(METHODS),labelExpr="{'baseline':'M1','structured':'M2','grammar':'M3','post_validation':'M4'}[datum.label]")),
        tooltip=[alt.Tooltip('method_label:N',title='Méthode'),alt.Tooltip('metric:N',title='Métrique'),alt.Tooltip('value:Q',title='Valeur',format='.3f'),alt.Tooltip('n:Q',title='Demandes du périmètre')]
    ).properties(height=290)
    display_chart(readable_interaction(chart))


def evolution(rows,task):
    frame=pd.DataFrame([r for r in rows if r['task']==task])
    if frame.empty:return
    frame['method_label']=frame.method.map(METHODS)
    frame=frame.sort_values('method',key=lambda s:s.map({m:i for i,m in enumerate(METHODS)}),kind='stable')
    chart=alt.Chart(frame).mark_line().encode(
        x=alt.X('version:O',sort=['V1','V2','V3'],title='Version du prompt en développement'),
        y=alt.Y('strict_success_rate:Q',title='Réussite stricte propre à la tâche',axis=alt.Axis(format='.0%'),scale=alt.Scale(domain=[0,1])),
        color=alt.Color('method:N',scale=alt.Scale(domain=list(COLORS),range=list(COLORS.values())),sort=list(METHODS),legend=alt.Legend(title='Méthode',orient='top',direction='horizontal',columns=4,values=list(METHODS),labelExpr="{'baseline':'M1','structured':'M2','grammar':'M3','post_validation':'M4'}[datum.label]")),
        tooltip=[alt.Tooltip('run_id:N',title='Expérience'),alt.Tooltip('method_label:N',title='Méthode'),alt.Tooltip('suite:N',title='Suite'),alt.Tooltip('n:Q',title='Demandes'),alt.Tooltip('strict_success_rate:Q',title='Réussite stricte',format='.1%')]
    ).properties(height=280)
    # Full V1/V3 points must not imply a measured V2: show absent versions as gaps.
    if frame.suite.iloc[0]=='full':
        display_chart(readable_interaction(chart.mark_point(size=85)))
    else:
        # Une couche de points explicite évite les signaux de sélection dupliqués
        # produits par Vega-Lite avec mark_line(point=True).
        line=readable_interaction(chart.properties(name='evolution_line'))
        display_chart(alt.layer(line,chart.mark_point(size=65)))
