# Soutenance G09 — Allocation de fréquences radio

## Discours détaillé

### 1. Introduction

« Deux antennes proches risquent d’interférer si elles utilisent la même fréquence. Je cherche à leur attribuer des fréquences compatibles et à déterminer le plus petit nombre nécessaire. Le projet compare une référence gloutonne, DSATUR et une recherche exacte avec CP-SAT. »

**Transition.** « Pour formuler la question, je représente les interférences par un graphe. »

### 2. Modélisation

« Chaque antenne est un sommet. Je relie deux sommets si leur distance euclidienne est inférieure ou égale à un seuil. Une couleur représente une fréquence. Une arête impose deux couleurs différentes. Le générateur tire des positions fictives dans un carré à partir d’une graine. À graine et taille fixes, je peux faire varier le seuil sans changer les positions. Ce modèle binaire et symétrique ignore le relief, les obstacles et la puissance. »

**Transition.** « Une fois le graphe construit, je peux produire rapidement une première affectation. »

### 3. Heuristiques

« Le glouton visite les sommets dans l’ordre d’insertion et affecte la plus petite couleur absente chez les voisins déjà colorés. DSATUR garde cette règle d’affectation mais change l’ordre au fil des décisions. La saturation d’un sommet compte les couleurs distinctes déjà présentes dans son voisinage. Trois voisins de couleur 0 et un de couleur 1 donnent une saturation de deux. À égalité, je choisis le sommet de plus grand degré total, puis le premier dans l’ordre d’insertion. Le nombre de couleurs trouvé par DSATUR fournit une borne supérieure. »

**Transition.** « Cette borne donne une palette suffisante. Le solveur exact cherche quelles palettes plus petites suffisent encore. »

### 4. CP-SAT et dichotomie

« Pour une palette de taille k, chaque sommet reçoit une variable entière entre 0 et k − 1. Pour chaque arête, j’impose que ses deux variables soient différentes. Le modèle répond à une question de faisabilité. La borne inférieure vaut zéro pour le graphe vide, un pour un graphe non vide sans arêtes et deux dès qu’une arête existe. La borne supérieure provient du témoin DSATUR. Je teste une taille intermédiaire. Une solution permet d’abaisser la borne haute au nombre de couleurs utilisées. Une preuve d’infaisabilité fait passer la borne basse à k + 1. »

**Transition.** « Le triangle permet de voir à quoi ressemble une preuve complète. »

### 5. Preuve d’optimalité

« Les trois sommets du triangle sont voisins deux à deux. Je peux donner une couleur différente à chacun, ce qui fournit un témoin à trois. Avec deux couleurs, au moins deux sommets partagent une couleur et leur arête est en conflit. Le solveur confirme INFEASIBLE à deux. Le témoin à trois et cette preuve établissent l’optimum. UNKNOWN signifie que la décision n’a pas abouti. À l’échelle de la recherche, NON_PROUVE conserve un témoin valide avec les bornes disponibles. »

**Transition.** « Le triangle montre le principe. Le benchmark mesure ce que le solveur peut établir dans un budget limité. »

### 6. Résultats

« Le profil complet compare les quatre méthodes sur les mêmes 36 graphes, de 10 à 100 sommets, avec trois seuils et trois graines. Chaque variante CP-SAT dispose de 0,50 seconde par graphe et d’un seul fil. Les 144 colorations ont zéro conflit. Au moins une variante prouve l’optimum sur 31 graphes. Parmi ceux-ci, le glouton dépasse l’optimum 14 fois, contre deux pour DSATUR, d’une fréquence à chaque fois. Les médianes de temps restent sous la milliseconde pour les heuristiques. Les coupes donnent 30 preuves contre 29 sans coupes, avec un delta médian apparié de +6,93 ms. Elles aident sur certains graphes et allongent le calcul sur d’autres. »

**Transition.** « Je passe au notebook pour montrer un cas où une coloration valable peut être améliorée. »

### 7. Démonstration

« Sur ce graphe à huit sommets, DSATUR emploie quatre fréquences. CP-SAT trouve un témoin à trois et prouve l’infaisabilité à deux. Le vérificateur indépendant relit l’affectation, compte les couleurs et examine les arêtes. Il indique zéro conflit pour la solution à trois. Sur le triangle à budget nul, le contrôle valide le témoin et la recherche renvoie NON_PROUVE avec les bornes [2, 3]. »

**Transition.** « Ces sorties illustrent le compromis entre la rapidité d’un témoin et le coût de la preuve. »

### 8. Conclusion

« DSATUR fournit une bonne borne haute sur cet échantillon. CP-SAT peut améliorer le témoin et prouver le minimum tant que son budget le permet. Nos résultats portent sur une famille géométrique synthétique, avec trois graines par combinaison et une seule mesure par configuration. Pour étendre l’étude, je répéterais les chronométrages, testerais d’autres graphes et utiliserais une clique pour renforcer la borne basse. »

## Version courte

| Diapo | Phrase à dire |
|---|---|
| 1 | On cherche le plus petit nombre de fréquences compatibles pour un ensemble d’antennes. |
| 2 | Les antennes sont les sommets, les interférences les arêtes et les fréquences les couleurs. |
| 3 | DSATUR choisit selon les couleurs distinctes déjà vues, ce qui donne souvent un meilleur témoin que l’ordre fixe. |
| 4 | CP-SAT teste la faisabilité à k et la dichotomie exploite cette monotonie. |
| 5 | Le triangle a un témoin à trois et une preuve d’infaisabilité à deux. |
| 6 | Sur 36 graphes, 31 optima sont prouvés et DSATUR en atteint 29. Les coupes ont un effet variable. |
| 7 | À huit sommets, DSATUR utilise quatre fréquences, CP-SAT prouve trois et le vérificateur trouve zéro conflit. |
| 8 | Une preuve coûte du temps et les résultats dépendent du modèle, du budget et de l’échantillon. |

## Démonstration en trois minutes

1. **0:00–0:35.** Ouvrir la section 2 du notebook. Montrer les 12 positions, puis augmenter le seuil de 35 à 45 à graine fixe.
2. **0:35–1:30.** Exécuter les deux cellules de la section 6. Sur le triangle, lire le témoin puis l’infaisabilité. Sur huit sommets, comparer quatre à trois et montrer la preuve à deux.
3. **1:30–2:00.** Exécuter la section 7. Lire le statut NON_PROUVE, l’intervalle [2, 3] et les zéro conflits.
4. **2:00–3:00.** Montrer le tableau et les courbes des sections 8 et 9. Distinguer les résultats rapides affichés en direct des 36 graphes de référence. Si le noyau échoue, ouvrir outputs/01_demonstration_b1_secours.html.

## Questions possibles

| Question | Réponse argumentée |
|---|---|
| Pourquoi la dichotomie est-elle valable ? | Un témoin à k reste valable dans toute palette plus grande. Par contraposée, une palette infaisable exclut toutes les palettes plus petites. Un résultat indéterminé ne permet aucune mise à jour. |
| Pourquoi le degré et la saturation diffèrent-ils ? | Le degré compte les voisins. La saturation compte les couleurs distinctes chez les voisins déjà colorés. Elle estime le nombre d’options déjà interdites. |
| Que signifie OPTIMAL sur une décision à k ? | Ce statut local établit la faisabilité de la palette testée. Pour annoncer le minimum du graphe, la recherche doit également avoir une preuve d’infaisabilité à k − 1. |
| Pourquoi DSATUR emploie-t-il parfois plus de couleurs que nécessaire ? | Il choisit localement l’ordre et la première couleur libre. Il ne revient pas sur les décisions qui bloquent une autre affectation globale. |
| Pourquoi les coupes préservent-elles la faisabilité ? | Toute coloration peut être renommée selon l’ordre de première apparition des couleurs. Les inégalités entre couleurs restent vraies. Au moins un représentant de chaque classe de renommage subsiste. |
| Pourquoi les coupes peuvent-elles ralentir ? | Elles ajoutent des contraintes et des variables de maximum de préfixe. Leur coût et l’ordre de recherche peuvent compenser la réduction des permutations. |
| Que vérifie le vérificateur indépendant ? | La couverture des sommets, le domaine des couleurs, les couleurs distinctes et les conflits sur les arêtes. La preuve d’infaisabilité vient du solveur. |
| Comment améliorer la borne basse ? | Une clique de taille q impose q couleurs distinctes. Toute clique trouvée fournit une borne inférieure valide, même si sa taille n’est pas maximale. |
| Le résultat décrit-il un réseau radio réel ? | Les conclusions concernent les instances synthétiques et la règle de seuil étudiées. Des antennes réelles demanderaient notamment des hypothèses sur les puissances, les obstacles et les fréquences adjacentes. |
| Que recouvrent les temps mesurés ? | Pour CP-SAT, ils couvrent l’initialisation DSATUR, les décisions et les vérifications internes. Pour les heuristiques, ils couvrent la coloration. Les essais sans preuve restent dans les temps mesurés. |

## Erreurs théoriques à éviter

- Confondre degré total et nombre de couleurs distinctes déjà observées.
- Lire un témoin valide, une égalité de bornes sans trace adéquate ou un statut local OPTIMAL comme preuve finale.
- Compter les cinq optima inconnus parmi les écarts nuls.
- Interpréter le temps d’un essai interrompu comme un temps nécessaire à une preuve.
- Généraliser les résultats des coupes à toutes les tailles, tous les budgets et tous les graphes.
