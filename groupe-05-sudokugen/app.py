import csv
import json
from pathlib import Path
from statistics import mean

import streamlit as st
from src.generator import generate
from verify import verify

ROOT = Path(__file__).resolve().parent
LABELS = {'easy': 'Facile', 'medium': 'Intermédiaire', 'hard': 'Difficile', 'invalid': 'Invalide'}


def board_html(puzzle, solution=None):
    cells = []
    for i, clue in enumerate(puzzle):
        r, c = divmod(i, 9)
        value = clue or (solution[i] if solution is not None else '')
        bg = '#e2e8f0' if clue else '#ffffff'
        color = '#172554' if clue else '#087f5b'
        border = (f'border-top:{3 if r % 3 == 0 else 1}px solid #64748b;'
                  f'border-left:{3 if c % 3 == 0 else 1}px solid #64748b;'
                  f'border-right:{3 if c == 8 else 0}px solid #64748b;'
                  f'border-bottom:{3 if r == 8 else 0}px solid #64748b;')
        cells.append(f'<div style="{border}background:{bg};color:{color};display:grid;'
                     f'place-items:center;aspect-ratio:1;font-size:clamp(12px,2.4vw,25px);'
                     f'font-weight:{700 if clue else 400};box-sizing:border-box">{value}</div>')

    return '<div style="display:grid;grid-template-columns:repeat(9,1fr);max-width:460px;margin:12px auto">' + ''.join(
        cells) + '</div>'


def show_grid(x, reveal, key):
    verified = verify(x)

    if x['unique'] and verified:
        st.success('Solution unique : SAT et contrôle indépendant concordants.')
    elif not x['unique'] and not verified:
        st.warning('Plusieurs solutions : cette grille ne respecte pas le critère d’unicité.')
    else:
        st.error('Les deux contrôles ne concordent pas.')

    st.markdown(board_html(x['puzzle'], x['solution'] if reveal else None), unsafe_allow_html=True)
    st.caption('Fond gris : indices. Chiffres verts : solution témoin révélée.')
    a, b = st.columns(2)
    a.metric('Indices', x['clues'])
    b.metric('Durée de génération', f"{1000 * x['seconds']:.2f} ms")
    st.write(f"Difficulté demandée : **{LABELS[x['requested']]}** · obtenue : **{LABELS[x['level']]}**")

    if x['requested'] != x['level']:
        st.warning('La difficulté cible n’a pas été atteinte.')
    st.caption(f"Graine {x['seed']} · Symétrie : {'oui' if x['symmetry'] else 'non'} · {x['backend']}")

    with st.expander('Détails de la génération et de la calibration'):
        st.write(f"Vérifications pendant les retraits : {x['checks']}.")
        st.write(f"groupes de cases retirés : {x['accepted']}.")
        st.write(f"Naked singles : {x['naked']}.")
        st.write(f"Hidden singles : {x['hidden']}.")
        st.write(f"Noeuds de recherche : {x['nodes']}.")
        st.caption('Compteurs du candidat retenu, pas de toutes les tentatives.')

    st.download_button('Exporter la grille et sa solution (JSON)', json.dumps(x, indent=2),
                       file_name=f"sudoku-{x['method']}-{x['seed']}.json", mime='application/json', key=key)


st.set_page_config(page_title='SudokuGen | G05', layout='wide')
st.title('SudokuGen - G05 / B3')
st.caption('Search & Symbolic · Génération sous contraintes, unicité et calibration')
generation, results, proof = st.tabs(['Générateur'])

with generation:
    with st.form('generation'):
        a, b, c = st.columns(3)
        level = a.selectbox('Difficulté cible', ['easy', 'medium', 'hard'], format_func=LABELS.get)
        symmetry = b.checkbox('Symétrie à 180°')
        seed = c.number_input('Graine', min_value=0, value=42, step=1)
        compare = st.checkbox('Comparer avec le retrait aléatoire', value=True)
        submitted = st.form_submit_button('Générer', type='primary')

    if submitted:
        with st.spinner('Génération et vérification SAT…'):
            st.session_state['generated'] = [generate(int(seed), level, symmetry)]
            if compare:
                st.session_state['generated'].append(generate(int(seed), level, symmetry, baseline=True))

    if 'generated' in st.session_state:
        reveal = st.checkbox('Afficher la solution témoin')
        items = st.session_state['generated']
        for col, x in zip(st.columns(len(items)), items):
            with col:
                st.subheader('Générateur SAT' if x['method'] == 'sat' else 'Baseline aléatoire')
                show_grid(x, reveal, x['method'])

    else:
        st.info('Choisissez les paramètres puis cliquez sur Générer.')
