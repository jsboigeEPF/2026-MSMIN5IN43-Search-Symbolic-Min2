# ConstrainAI — scénario court de soutenance

## Préparation

```sh
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Garder Expérimentations prête, même si llama.cpp fonctionne. Ne pas lancer un benchmark complet. Les exemples ci-dessous proviennent des expériences finales existantes, sans nouvelle sélection de résultats fabriqués.

## Parcours hors ligne de quatre minutes

1. **Vue d'ensemble — 30 secondes.** Expliquer : une structure valide n’est pas un contenu fidèle. Montrer les compteurs dynamiques et les trois tâches.
2. **Expérimentations / JSON — 45 secondes.** Full V3, json-19/M2 : extraction entièrement correcte ; json-04/M1 : JSON valide mais nom et connexion inventés. Ouvrir Référence pour distinguer faits et inventions.
3. **Expérimentations / DSL — 40 secondes.** Full V3, DSL-001/M1 est correct. DSL-008/M1 est syntaxiquement valide mais emploie `stock = 512` au lieu du filtre de stockage demandé. Montrer score, analyse et produits retournés.
4. **Expérimentations / Z3 — 55 secondes.** Full V1, CFG-008/M3 : sélection valide. CFG-001/M3 : budget et connectique violés malgré un JSON valide. CFG-006/M3 : refus justifié. Ouvrir Validation pour le solveur.
5. **Expérimentations / JSON M4 — 30 secondes.** json-27/M4 du Full V3 répare le littéral invalide 1TB en nombre JSON au deuxième appel ; stockage et autres attributs restent inventés. Montrer les deux prompts et réponses brutes : récupération opérationnelle sans récupération sémantique.
6. **Analyse comparative / Méthodologie — 40 secondes.** Montrer versions épinglées, métriques et dénominateurs distincts. Aucune moyenne sémantique globale. Rappeler développement après observation, absence de test indépendant, retour générique et limites du petit modèle. Ne pas présenter M1–M4 comme des garanties croissantes.

Dans les graphiques, les méthodes suivent M1, M2, M3, M4. Le survol donne les mesures exactes ; Maj + molette permet un zoom volontaire, et le double-clic le réinitialise. Sur mobile, ouvrir le menu en haut à gauche. Les tableaux larges se lisent par défilement horizontal.

L’inspecteur donne preuves et provenance. Si un filtre ne retourne rien, réinitialiser Méthode, Résultat et Périmètre avant de changer de cas.

## Insertion directe facultative pour la soutenance

Cette proposition de scénario ne constitue pas une autorisation de génération pendant la francisation.

1. Dans Démonstration interactive, cliquer **Vérifier le serveur local**. S’il est indisponible, poursuivre immédiatement le parcours hors ligne, sans dépannage sur scène.
2. JSON / json-19 / M2 : cliquer une seule fois **Générer une réponse**. Montrer sortie brute, syntaxe, schéma, référence, prompt et tokens. Un échec est un résultat honnête, pas un motif de nettoyage.
3. Facultativement DSL-001/M2 : distinguer `{"query": ...}` de la requête extraite ; ou CFG-008/M3 avec ses exigences publiques inchangées.
4. Quitter la page puis revenir pour montrer la série conservée, sans répétition de génération.

La comparaison des quatre méthodes est disponible mais facultative si le temps est court. M4 peut nécessiter trois appels ; chaque appel a un délai de 120 secondes. Température/graine ne garantissent pas une réponse identique. Une demande personnalisée n’a pas de référence ; les exigences Z3 sont saisies explicitement.

## Présentation du plan B

« Voici des résultats archivés : sorties réelles recueillies sous le protocole enregistré, et non simulations présentées comme du direct. Les validations, prompts, tentatives et éléments de provenance restent consultables sans serveur de modèle. »
