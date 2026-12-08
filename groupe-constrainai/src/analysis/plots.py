"""Publication-friendly figures, shared by the notebook and later interfaces."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .metrics import METHODS

COLORS = {'baseline':'#0072B2', 'structured':'#E69F00', 'grammar':'#009E73', 'post_validation':'#CC79A7'}
LABELS = {'baseline':'M1 — Génération par prompt simple', 'structured':'M2 — Sorties structurées', 'grammar':'M3 — Décodage guidé par grammaire', 'post_validation':'M4 — Post-validation et nouvelles tentatives'}
TASK_LABELS = {'json':'T1 JSON · 30 cas', 'dsl':'T2 DSL · 28 recherches', 'config':'T3 Z3 · 28 évaluables'}


def configure():
    plt.rcParams.update({'font.size':10, 'axes.titlesize':13, 'axes.labelsize':10,
                         'figure.dpi':110, 'savefig.dpi':180, 'axes.spines.top':False,
                         'axes.spines.right':False, 'pdf.fonttype':42, 'svg.fonttype':'none'})


def save(fig, folder, name):
    """Export PNG for slides and vector SVG for editing; never touches archives."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    for suffix in ('png','svg'):
        fig.savefig(folder/f'{name}.{suffix}', bbox_inches='tight', metadata={'Creator':'ConstrainAI — analyse hors ligne'})
        if suffix == 'svg':
            path = folder / f'{name}.svg'
            path.write_text('\n'.join(line.rstrip() for line in path.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8')
    return fig


def grouped(summary, task, columns, labels, title, ylabel, percent=False, denominator=None):
    values = summary[summary.task.eq(task)].set_index('method').reindex(METHODS)
    fig,ax = plt.subplots(figsize=(10,4.6))
    x=np.arange(len(columns));width=.19
    for i,m in enumerate(METHODS):
        y=np.array([values.loc[m,k] if pd.notna(values.loc[m,k]) else np.nan for k in columns], dtype=float)
        if percent:y*=100
        bars=ax.bar(x+(i-1.5)*width,y,width,label=LABELS[m],color=COLORS[m])
        for b,v in zip(bars,y):
            if np.isfinite(v):ax.annotate(f'{v:.1f}',(b.get_x()+b.get_width()/2,v),xytext=(0,3),textcoords='offset points',ha='center',fontsize=8)
    ax.set_xticks(x,labels);ax.set_ylabel(ylabel);ax.set_title(title+(f'\n{denominator}' if denominator else ''))
    if percent:ax.set_ylim(0,116)
    ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.13),frameon=False,fontsize=8)
    return fig


def cost_figures(all_summary):
    figures={}
    specs=[('total_tokens_mean','Tokens par demande (toutes tentatives)','tokens / demande','cost_tokens'),
           ('wall_ms_mean','Latence moyenne autour du moteur','ms / demande','cost_latency_mean'),
           ('wall_ms_median','Latence médiane autour du moteur','ms / demande','cost_latency_median')]
    for key,title,unit,name in specs:
        fig,axes=plt.subplots(1,3,figsize=(13,4),sharey=True)
        for ax,task in zip(axes,('json','dsl','config')):
            a=all_summary[all_summary.task.eq(task)].set_index('method').reindex(METHODS)
            ax.bar(range(4),a[key],color=[COLORS[m] for m in METHODS])
            ax.set_xticks(range(4),['M1','M2','M3','M4']);ax.set_title(task.upper()+' · 30 demandes');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
        axes[0].set_ylabel(unit);fig.suptitle(title+'\nComparaison descriptive ; périmètre tous cas identique (30 par tâche/méthode)',y=1.09)
        figures[name]=fig
    return figures


def evolution(history_summary, suite):
    a=history_summary[history_summary.suite.eq(suite)]
    fig,axes=plt.subplots(1,3,figsize=(13,4.5),sharey=True)
    for ax,task in zip(axes,('json','dsl','config')):
        subset=a[a.task.eq(task)]
        for m in METHODS:
            b=subset[subset.method.eq(m)].set_index('version').reindex(['V1','V2','V3'])
            ax.plot(range(3),100*b.strict_success_rate,marker='o',label=LABELS[m],color=COLORS[m])
        ax.set_xticks(range(3),['V1','V2','V3']);ax.set_ylim(-3,105);ax.set_title(task.upper());ax.grid(alpha=.2)
    axes[0].set_ylabel('Réussite stricte propre à la tâche (%)')
    fig.suptitle(('Smoke · six cas par tâche/méthode' if suite=='smoke' else 'Full · T1 n=30, T2/T3 n=28 par méthode')+'\nDéveloppement après observation ; versions sans Full laissées absentes',y=1.08)
    axes[1].legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.15),frameon=False,fontsize=8)
    return fig
