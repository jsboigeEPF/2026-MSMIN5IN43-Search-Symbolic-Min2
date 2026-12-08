"""ConstrainAI Streamlit entry point. No generation on import or navigation."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import streamlit as st
from src.analysis import ArchiveError
from src.ui.french import PAGE_LABELS
from src.ui.pages import overview,live,experiments,benchmark,methodology

PAGES={'Overview':overview,'Live Playground':live,'Experiments':experiments,'Benchmark':benchmark,'Methodology':methodology}


def main():
    st.set_page_config(page_title='ConstrainAI — Génération fiable par LLM',page_icon='◈',layout='wide')
    st.markdown('<style>'+(ROOT/'src/ui/style.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('<div class="brand"><span class="brand-mark">C/</span>ConstrainAI</div>',unsafe_allow_html=True)
        st.caption('Génération fiable par LLM')
        st.divider()
        st.caption('Parcours conseillé : vue d’ensemble → archives → analyse. La démonstration interactive est facultative.')
        initial=st.query_params.get('page','Overview')
        if initial not in PAGES:initial='Overview'
        if 'navigation' not in st.session_state:st.session_state['navigation']=initial
        page=st.radio('Navigation',list(PAGES),format_func=PAGE_LABELS.get,key='navigation')
        if st.query_params.get('page')!=page:st.query_params['page']=page
        st.markdown('<div class="sidebar-note">DÉMONSTRATION PAR LES ARCHIVES<br>Preuves réelles. Vérifications indépendantes.<br>Aucun appel automatique au modèle.</div>',unsafe_allow_html=True)
    st.markdown('<div class="mobile-nav-hint">Navigation : ouvrez le menu en haut à gauche pour changer de page.</div>',unsafe_allow_html=True)
    try:PAGES[page].render()
    except ArchiveError as exc:
        st.error('Échec du contrôle d’intégrité des archives. Ces résultats ne seront pas utilisés. '+str(exc))
    st.divider();st.caption('ConstrainAI · EPF IA II · Expériences de développement, sans évaluation indépendante.')


if __name__=='__main__':main()
