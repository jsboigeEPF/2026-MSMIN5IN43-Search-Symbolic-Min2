"""Libellés français uniquement : aucune modification des identifiants ou données."""
PAGE_LABELS={'Overview':"Vue d'ensemble",'Live Playground':'Démonstration interactive',
             'Experiments':'Expérimentations','Benchmark':'Analyse comparative','Methodology':'Méthodologie'}
CHOICES={'All cases':'Tous les cas','All methods':'Toutes les méthodes','All outcomes':'Tous les résultats',
 'All versions':'Toutes les versions','Main evaluations':'Évaluations principales','Special cases':'Cas particuliers',
 'Strict success':'Réussite stricte','Not strictly correct':'Réponse non strictement correcte',
 'No reference verdict':'Sans verdict de référence','Operational failure':'Échec opérationnel',
 'Existing benchmark case':'Cas existant du benchmark','Custom request':'Demande personnalisée',
 'One method':'Une méthode','Compare all four':'Comparer les quatre méthodes','All executed cases':'Tous les cas exécutés',
 'smoke':'Smoke — suite réduite','full':'Full — suite complète'}
STATUS={'standard':'Cas standard','search':'Recherche','clarification':'Clarification','feasible':'Faisable',
 'infeasible':'Infaisable','invalid_requirements':'Exigences invalides','custom_no_reference':'Demande sans référence',
 'evaluated':'Évalué','unsupported':'Hors langage','invalid_output':'Sortie invalide','valid':'Valide',
 'invalid_configuration':'Configuration invalide','correct_refusal':'Refus justifié','wrong_refusal':'Refus injustifié',
 'syntax_error':'Erreur de syntaxe','structure_error':'Erreur de structure','generation_error':'Erreur de génération',
 'evaluation_error':'Erreur d’évaluation','unknown':'UNKNOWN — indéterminé','no_reference':'Sans référence'}
COLUMNS={'version':'Version','suite':'Suite','group':'Groupe','status':'Statut','syntax_valid':'Syntaxe valide',
 'operational_valid':'Validité opérationnelle','strict_success':'Réussite stricte','strategy':'Stratégie',
 'mechanism':'Mécanisme','limitation':'Limite','constraint':'Contrainte','code':'Code','verdict':'Verdict',
 'f1_mean':'F1 moyen','f1_n':'Cas avec F1 disponible','semantic_score_n':'Scores disponibles',
 'explicit_field_score_mean':'Score moyen sur les champs renseignés','explicit_field_score_n':'Cas avec score renseigné',
 'hallucinations':'Champs hallucinés','null_analyzed':'Champs null analysés','null_total':'Champs null de référence',
 'provided_correct':'Faits correctement conservés','provided_analyzed':'Faits analysés','provided_total':'Faits de référence',
 'provided_erased':'Faits effacés','conditions_equivalent_count':'Équivalences logiques','conditions_equivalent_n':'Équivalences évaluables',
 'valid_count':'Configurations valides','correct_refusal_count':'Refus justifiés','wrong_refusal_count':'Refus injustifiés',
 'unknown_count':'Verdicts UNKNOWN','prompt_tokens':'Tokens en entrée','completion_tokens':'Tokens en sortie',
 'retried':'Cas retentés','operational_recovery':'Récupérations opérationnelles','semantic_recovery':'Récupérations strictes',
 'retry_failed':'Échecs après nouvelles tentatives','model':'Modèle','temperature':'Température','seed':'Graine',
 'max_tokens':'Limite de tokens','timeout':'Délai (s)','max_attempts':'Tentatives maximales','warmup':'Échauffement',
 'id':'Identifiant','name':'Nom','category':'Catégorie','price':'Prix (EUR)','ram_gb':'RAM (Go)',
 'storage_gb':'Stockage (Go)','ports':'Ports','screen_inches':'Écran (pouces)','connection':'Connexion','stock':'Stock'}

def choice(value):return CHOICES.get(value,value)

def message_fr(text):
    """Résumé français ; le détail technique original reste dans les preuves brutes."""
    text=str(text)
    if 'token limit' in text:return 'La génération a atteint la limite de tokens et ne peut pas être acceptée comme réussite.'
    if 'timeout' in text.lower() or 'timed out' in text.lower():return 'Le délai maximal de réponse du serveur a été dépassé.'
    if 'Local llama.cpp is unavailable' in text or 'Server unavailable' in text:return 'Serveur llama.cpp indisponible. Consultez les résultats archivés dans Expérimentations.'
    if 'settings differ' in text:return 'La configuration locale ne correspond pas au modèle ou au protocole attendu. Vérifiez votre environnement ; aucun fichier n’a été modifié.'
    if 'does not confirm' in text:return 'Le serveur ne confirme pas le modèle Q4_K_M attendu.'
    if 'positive finite number' in text:return 'Chaque exigence renseignée doit être un nombre fini strictement positif.'
    if 'max_budget is missing' in text:return 'Le budget maximal est obligatoire.'
    if 'non-empty request' in text:return 'Veuillez saisir une demande non vide.'
    if 'local server on port 8080' in text:return 'Seul le serveur local attendu sur le port 8080 est autorisé.'
    return 'Une erreur technique empêche cette opération. Le détail original est conservé dans les preuves de validation.'

COLUMNS.update({'method':'Méthode','task':'Tâche','run_id':'Expérience','case_id':'Cas','n':'Demandes',
 'syntax_valid_count':'Syntaxes valides','operational_valid_count':'Validités opérationnelles',
 'strict_success_count':'Réussites strictes','strict_success_rate':'Taux de réussite stricte',
 'structure_valid_count':'Structures prouvées valides','semantic_score_mean':'Score moyen propre à la tâche',
 'total_tokens':'Tokens totaux','llm_calls':'Appels LLM','wall_ms_mean':'Durée moyenne (ms)',
 'wall_ms_median':'Durée médiane (ms)','total_tokens_mean':'Tokens par demande',
 'evaluations':'Évaluations','principales':'Principales','appels':'Appels','controles':'Contrôles',
 'agregats_verifies':'Agrégats vérifiés','limites_trace':'Limites de traçabilité','cas':'Cas','violation':'Violation'})


def validation_message_fr(text):
    """Traduire l’explication d’une erreur sans changer son code ni son verdict."""
    text=str(text)
    labels={'C1_UNKNOWN_PRODUCT':'Identifiant de produit absent du catalogue.',
      'C2_CATEGORY':'Produit sélectionné dans une catégorie incorrecte.',
      'C3_BUDGET':'Budget maximal dépassé.', 'C4_STOCK':'Stock insuffisant.',
      'C5_RAM':'RAM minimale non respectée.', 'C6_STORAGE':'Stockage minimal non respecté.',
      'C7_SCREEN':'Taille minimale d’écran non respectée.', 'C8_CONNECTION':'Connexion périphérique incompatible.',
      'C9_STRUCTURE':'Structure de configuration incorrecte.', 'WRONG_REFUSAL':'Refus injustifié : une configuration valide existe.',
      'SOLVER_UNKNOWN':'Le solveur ne peut pas conclure ; la sortie n’est pas acceptée.',
      'EVALUATION_ERROR':'Exigences ou données d’évaluation invalides.'}
    for code,label in labels.items():
        if text.startswith(code):return code+' : '+label
    if text.startswith('Schema violation at '):
        path=text.split('Schema violation at ',1)[1].split(':',1)[0]
        return 'Violation du schéma pour le champ '+path+' : type, borne ou propriété non conforme.'
    if 'DSL syntax' in text:return 'Syntaxe DSL invalide ou longueur maximale dépassée.'
    if 'incompatible with the selected category' in text:return 'Champ incompatible avec la catégorie sélectionnée.'
    if 'Duplicate' in text or 'Duplicate' in text.title():return 'Clé JSON dupliquée ; le contenu original est conservé.'
    if 'JSON' in text:return 'JSON vide, malformé, tronqué ou non conforme. Le détail technique original est conservé ci-dessous.'
    return message_fr(text)

COLUMNS.update({'hallucination_rate':'Taux d’hallucination',
                'generation_error':'Erreur de génération',
                'evaluation_error':'Erreur d’évaluation'})
