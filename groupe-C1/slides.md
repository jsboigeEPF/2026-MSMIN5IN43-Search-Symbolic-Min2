Ce plan correspond au diaporama `slides.pptx`, généré avec `python src/create_slides.py`.

# Plan de soutenance — C1

1. **Question** — pourquoi une méthode change de performance d'une instance à l'autre ?
2. **Banc d'essai** — cinq fonctions continues, TSP-15 et QAP-15 ; instances synthétiques à graine fixe.
3. **Indicateurs** — autocorrélation, dispersion, contenu en information, FDC et neutralité.
4. **Méthodes** — RS, HC, SA, GA et spécialiste DE/Tabou ; préciser que le spécialiste change de méthode selon le domaine.
5. **Protocole** — budget de 5 000 évaluations, 10 répétitions, graines enregistrées.
6. **Résultats** — utiliser la carte des rangs et les CSV dans `results/`. DE gagne Sphere, GA Rosenbrock et Ackley, SA Rastrigin et Schwefel, HC QAP. Sur TSP, HC, SA, GA et DE/Tabou ont des médianes pratiquement identiques et partagent le rang moyen 2,5.
7. **Prédiction et échecs** — FDC est associé aux rangs de SA (rho = 0,949) et DE/Tabou (rho = -0,975), mais sur cinq cas seulement ; discuter le petit échantillon, RS constant et les égalités TSP.
8. **Conclusion** — résultats exploratoires, pas de règle générale validée ; proposer davantage d'instances et des validations séparées.
