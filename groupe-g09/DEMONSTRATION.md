# Démonstration B1

## Préparation

Depuis `groupe-g09/`, utiliser Python 3.12. Créer l’environnement une fois si nécessaire. L’installation des dépendances requiert l’accès aux paquets. Le notebook génère ensuite ses données localement et le serveur tourne sur la machine.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m notebook notebooks/01_demonstration_b1.ipynb
```

Choisir le noyau Python 3 de l’environnement virtuel, le redémarrer et exécuter toutes les cellules une fois. Le profil `rapide` exécute 8 instances. Le profil `complet` exécute 36 instances et sert à la répétition avant la soutenance.

La validation sous Windows avec Python 3.12.4 et Notebook 7.4.7 a exécuté les 12 cellules de code en 12,17 s, démarrage du noyau et sauvegarde compris. Ce temps dépend de la machine.

## Parcours oral en trois minutes

| Durée indicative | Section et manipulation | Point à expliquer |
|---|---|---|
| 35 s | Section 2. Montrer les 12 positions, puis remplacer le seuil 35 par 45 et relancer les cellules de la section. | La même graine garde les positions. Un seuil plus élevé peut ajouter des arêtes. |
| 55 s | Section 6. Exécuter le triangle, puis le graphe à huit sommets. | Le triangle a un témoin à trois et une preuve d’infaisabilité à deux. Sur le second graphe, DSATUR utilise quatre fréquences et CP-SAT prouve l’optimum à trois. |
| 30 s | Section 7. Exécuter le triangle à budget nul. | La coloration reste valide et les bornes restent disponibles. La trace indique une décision indéterminée et le résultat global est `NON_PROUVE`. |
| 60 s | Sections 8 et 9. Présenter le tableau et les figures de taux de preuve et d’effet des coupes. | Sur le profil complet de phase 4, au moins une variante prouve 31 optima sur 36. DSATUR atteint 29 de ces 31 optima. Le gain en preuves et le coût de calcul se lisent séparément. |

Garder la taille entre 10 et 20 pour le tracé en direct. Après un changement des paramètres de génération, rejouer les sections 2 à 5 dans l’ordre pour actualiser les résultats associés. Employer « meilleure coloration connue » lorsque la trace ne contient pas la preuve à `k − 1`. Une preuve issue d’une variante peut servir à calculer l’écart d’une autre, dont le statut de résolution reste distinct. Les temps de la répétition peuvent différer de ceux du rapport.

## Copie de secours à préparer avant l’oral

Depuis `groupe-g09/`, exécuter le notebook dans un noyau neuf, puis enregistrer une page HTML avec les résultats et les figures. Les fichiers sont générés sous `outputs/`, ignoré par Git.

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'outputs/matplotlib'
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=120 --output-dir=outputs --output=01_demonstration_b1_execute notebooks/01_demonstration_b1.ipynb
.\.venv\Scripts\python.exe -m nbconvert --to html --template classic --HTMLExporter.embed_images=True --HTMLExporter.mathjax_url= --HTMLExporter.require_js_url= --HTMLExporter.jquery_url= --output-dir=outputs --output=01_demonstration_b1_secours outputs/01_demonstration_b1_execute.ipynb
```

Si l'exécution en direct échoue, ouvrir `outputs/01_demonstration_b1_secours.html` dans le navigateur et reprendre aux sections 6, 7 et 9. Les images et les sorties numériques sont incorporées. Les formules utilisent des caractères Unicode lisibles hors ligne. Les valeurs de référence, avec les détails du protocole, figurent aussi dans [ANALYSE.md](ANALYSE.md).
