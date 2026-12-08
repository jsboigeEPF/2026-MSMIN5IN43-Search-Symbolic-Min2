import streamlit as st
from src.ui.data import history,final_experiments,METHODS
from src.ui.components import header,nice_table


def render():
    header('Des tokens aux preuves','Méthodologie','La validité est nécessaire, mais elle ne garantit pas la fidélité.')
    st.markdown('''### Quatre stratégies, des garanties différentes

Un modèle de langage propose des tokens. Le décodage contraint limite les tokens suivants autorisés ; la validation indépendante vérifie la réponse terminée. Aucun de ces mécanismes ne garantit que le modèle a extrait les bons faits.
''')
    strategies=[
        {'strategy':METHODS['baseline'],'mechanism':'Prompt seul','limitation':'Peut enfreindre le format et inventer du contenu.'},
        {'strategy':METHODS['structured'],'mechanism':'Décodage contraint par JSON Schema','limitation':'Des champs conformes peuvent contenir des valeurs inventées ; la requête DSL interne peut rester invalide.'},
        {'strategy':METHODS['grammar'],'mechanism':'Contraintes explicites sur les tokens par GBNF','limitation':'La grammaire ne garantit ni l’intention, ni le budget, ni le stock.'},
        {'strategy':METHODS['post_validation'],'mechanism':'Vérifications indépendantes et nouvelles tentatives génériques','limitation':'Un contenu valide mais infidèle peut être accepté ; les mêmes erreurs peuvent se répéter.'},
    ]
    for row in strategies:
        with st.expander(row['strategy'],expanded=True):
            st.markdown('**Mécanisme :** '+row['mechanism'])
            st.markdown('**Limite :** '+row['limitation'])
    st.info('M1 à M4 n’offrent pas quatre niveaux de garanties sémantiques systématiquement croissantes. llama.cpp peut convertir un schéma en grammaire : M2 et M3 sont donc techniquement proches.')
    cols=st.columns(2)
    with cols[0]:
        st.markdown('''### JSON Schema et GBNF
JSON Schema définit les champs, les types et les bornes d’un objet. GBNF définit le texte admissible. Certaines contraintes nécessitent encore une post-validation, même avec un décodage contraint. Les sorties brutes sont conservées et les balises Markdown ne sont jamais retirées.

### DSL et Lark
La requête est analysée en catégorie et conditions logiques, puis exécutée sur le catalogue synthétique. Le F1 des produits et l’équivalence des conditions sont évalués séparément. M2 peut produire une requête interne invalide malgré une enveloppe JSON conforme.
''')
    with cols[1]:
        st.markdown('''### Z3 et faisabilité
La vérification de sélection fixe les variables aux identifiants réellement générés. Un contrôle séparé de faisabilité laisse les choix libres. SAT, UNSAT et UNKNOWN sont des résultats distincts : UNKNOWN n’est jamais une preuve d’acceptation. Un refus est correct seulement lorsqu’aucune sélection valide n’existe.

### Évaluation indépendante
Le moteur et M4 ne reçoivent aucune réponse attendue. T3 conserve les exigences structurées publiques. Les scores fondés sur les références sont calculés après génération. Une demande personnalisée n’a pas de score de référence ; la validation opérationnelle indépendante reste disponible.
''')
    st.subheader('Le protocole expérimental enregistré')
    final=final_experiments(history())
    nice_table([{'task':e.task,'run_id':e.run_id,'version':e.version,**e.manifest['configuration'],
                'max_attempts':3,'warmup':e.manifest.get('warmup_generations')} for e in final])
    st.caption('Appels séquentiels, ordre des méthodes décalé par cas, sans échauffement. Les tokens et durées incluent les tentatives infructueuses. M4 est limité à trois tentatives au total, et non trois tentatives supplémentaires.')
    st.markdown('''### Des métriques propres à chaque tâche

- **JSON :** accord sur dix champs, réponse entièrement correcte, score moyen sur les champs renseignés, hallucinations et conservation des faits avec couverture des objets valides.
- **DSL :** validité de l’analyse et des champs, F1, équivalence logique et fidélité stricte. Les clarifications sont séparées ; le F1 conditionnel affiche son dénominateur.
- **Z3 :** contraintes complètes, configurations valides sur les demandes faisables, refus justifiés sur les demandes infaisables, refus injustifiés et UNKNOWN. Le score partiel d’exigences ne couvre pas tous les invariants.

### Les résultats négatifs

JSON V2 dégrade le format libre ; JSON V3 invente encore des noms et perd une catégorie renseignée. M2 peut dégrader la validité DSL. Z3 V3 améliore les configurations faisables mais perd les refus justifiés : V1 reste la référence retenue. Le retour générique M4 peut répéter les erreurs ; une réparation opérationnelle n’est pas une récupération sémantique.

### Limites et recommandations d’ingénierie

Ces expériences de développement ont été conçues après observation, sur un petit jeu synthétique avec un modèle quantifié unique. Les cas complémentaires ne constituent pas un jeu de test indépendant. Il n’y a ni répétitions indépendantes ni estimation causale des latences ; cache, ordre et charge peuvent intervenir. Les trois scores sémantiques ne doivent pas être moyennés.

Choisir une méthode selon la tâche réelle, mesurer la fidélité séparément du format, conserver les preuves brutes et prévoir une démonstration par les archives. Les prompts retenus restent JSON V3, DSL V3 et Z3 V1. Tous les résultats négatifs restent visibles.
''')
