# Données

Le générateur `src/instances.py` tire des positions uniformes dans un carré de côté paramétrable en unités arbitraires. La graine détermine les tirages. Deux positions à distance euclidienne inférieure ou égale au seuil forment une arête. Les émetteurs sont fictifs et le générateur fonctionne hors ligne. La démonstration construit les positions en mémoire et peut écrire une image sous `outputs/`, ignoré par Git.

Si une source ouverte est retenue par la suite, indiquer son URL, sa version, sa licence et les transformations appliquées. Le script de récupération fera partie du dépôt. Les jeux téléchargés resteront sous `data/raw/`.
