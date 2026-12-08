# B2 — Équilibrage de lignes de production : le problème du « balancer »

Projet IA II (EPF) · Python · OR-Tools (CP-SAT, GLOP, SCIP) · networkx / Graphviz

Une ligne de production (une usine, ou une base de *Factorio*) enchaîne des machines qui transforment
des ressources brutes en produits finis. Si les débits ne sont pas équilibrés, un poste devient
**goulot d'étranglement** : les postes en amont s'engorgent, ceux en aval attendent. Le projet
modélise ce réseau comme un **flot généralisé (avec gains et pertes)**, calcule le nombre et le
type de machines optimaux (CP-SAT, PL, PLNE), vérifie chaque solution avec un **simulateur
indépendant**, et dessine la ligne en **annotant les goulots**.

## Groupe et sujet

- **Groupe :** projet individuel (une seule personne).
- **Identifiant du catalogue :** B2
- **Problématique :** combien de machines, et de quel type, affecter à chaque poste pour qu'aucun ne limite le débit de la ligne ?
- **MVP :** une interface en ligne de commande qui résout, vérifie par simulation et dessine une ligne de production.
- **Usage d'un assistant IA :** le code et la documentation ont été produits avec l'aide de Claude (Anthropic).

## Installation et prise en main

```bash
pip install -r requirements.txt        # ortools, networkx, matplotlib, pytest
python main.py scenarios               # liste des scénarios Factorio
python main.py solve --scenario red-green --solver all --simulate --draw
python main.py generate --seed 3 --depth 5 --mode max_output --loss 0.03 --out instances/g3.json
python main.py solve --instance instances/g3.json --solver cpsat --simulate --draw
python main.py verify --instance instances/g3.json --solution resultats/gen-s3-d5-b3_cpsat.json
python main.py bench                   # campagne complète (~3 min) ; --quick pour une version courte
python -m pytest                       # 30 tests
```

Les schémas sont produits avec Graphviz si la commande `dot` est installée (rendu le plus lisible),
sinon avec matplotlib (`--engine matplotlib` pour forcer). Un fichier `.dot` est toujours écrit.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `balancer/model.py` | Structures `Problem`, `Recipe`, `Machine`, `Item`, `Solution` ; JSON ; bilans et utilisation |
| `balancer/factorio.py` | Recettes et machines de Factorio 1.1 ; 7 scénarios de démonstration |
| `balancer/formulation.py` | **Modèle formel** construit une seule fois avec des coefficients rationnels exacts |
| `balancer/solvers.py` | Traduction vers CP-SAT, GLOP et SCIP ; optimisation lexicographique |
| `balancer/baseline.py` | Baseline « calculateur Factorio » : propagation descendante + arrondi au supérieur |
| `balancer/verifier.py` | **Vérificateur indépendant** : recomptage des contraintes + simulation pas à pas |
| `balancer/analysis.py` | Détection et classement des goulots (capacité isolée, marge) |
| `balancer/generator.py` | Générateur reproductible d'instances « arbre de production » |
| `balancer/visualize.py` | Schéma de la ligne avec goulots annotés (Graphviz / matplotlib) |
| `main.py` | Interface en ligne de commande |
| `experiments/run_benchmarks.py` | Expériences E1 à E4 (CSV, figures, `RESULTATS.md`) |
| `tests/test_balancer.py` | Tests : cas calculés à la main, cohérence des solveurs, détection d'erreurs |

## 1. Modèle formel

### Données

- $I$ : items (solides ou fluides). Chaque item $i$ a un **taux de perte de manutention** $\ell_i \in [0,1)$.
- $R$ : recettes. Une recette $r$ consomme $a_{r,i}$ unités de $i$, produit $b_{r,i}$ unités, dure $t_r$ secondes
  à vitesse 1, appartient à une catégorie (assemblage, fonte, chimie, raffinage) et peut avoir un bonus de
  productivité $p_r$ (modules).
- $M$ : types de machines (vitesse $v_m$, coût $c_m$, nombre disponible $\bar n_m$). $M_r$ = machines capables de faire $r$.
- $S \subset I$ : ressources brutes, de débit plafonné à $\bar s_i$ (éventuellement illimité).
- Cibles : demandes $d_i$ (mode **`min_machines`**) ou ratios $\rho_i$ (mode **`max_output`**).
- Paliers de convoyeurs (optionnels) : capacité $\kappa_k$ (15 / 30 / 45 items/s), coût $c_k$.

### Variables

| Variable | Sens | Domaine |
|---|---|---|
| $x_r$ | débit de la recette $r$ (crafts/s) | réel ≥ 0 (entier ×échelle pour CP-SAT) |
| $n_{r,m}$ | nombre de machines de type $m$ affectées à $r$ | **entier** ≥ 0 |
| $s_i$ | extraction de la ressource brute $i$ | ≥ 0 |
| $o_i$ | débit de sortie de la cible $i$ | ≥ 0 |
| $\lambda$ | débit commun des cibles (mode `max_output`) | ≥ 0 |
| $B_{i,k}$ | nombre de convoyeurs du palier $k$ portant l'item $i$ | **entier** ≥ 0 |

### Contraintes

**Bilan matière — flot généralisé avec gains et pertes.** Le gain de l'arc « recette $r$ → item $i$ » vaut
$g_{r,i} = b_{r,i}(1+p_r)(1-\ell_i)$ : la productivité est un gain, la manutention une perte (Ahuja, Magnanti & Orlin, ch. 15).

$$\sum_{r} g_{r,i}\,x_r + s_i \;\ge\; \sum_{r} a_{r,i}\,x_r + o_i \qquad \forall i \in I$$

L'inégalité laisse un **surplus** $w_i \ge 0$ : c'est la **perte due au déséquilibre** (sous-produits non
utilisés, excédent dû à l'arrondi). Elle est minimisée en dernier objectif.

**Capacité des machines.** $\;t_r\,x_r \le \sum_{m \in M_r} v_m\,n_{r,m}\quad \forall r$

**Parc limité.** $\;\sum_r n_{r,m} \le \bar n_m\;\forall m$ et $\sum_{r,m} n_{r,m} \le N$ (variante « nombre de machines limité »).

**Ressources.** $\;s_i \le \bar s_i\quad \forall i \in S$

**Cibles.** $o_i \ge d_i$ (mode demande) ou $o_i \ge \rho_i\,\lambda$ (mode débit, **plusieurs produits** à ratio fixe).

**Convoyeurs.** $\;\sum_r g_{r,i}\,x_r + s_i \le \sum_k \kappa_k\,B_{i,k}\quad \forall i$ solide

### Non-linéarités par paliers et linéarisation

Deux grandeurs sont des **fonctions en escalier** du débit :

1. le nombre de machines nécessaires, $\lceil t_r x_r / v_m \rceil$ ;
2. le coût de transport, qui augmente d'une marche à chaque convoyeur ajouté.

Les deux sont linéarisées par des **variables entières** ($n_{r,m}$, $B_{i,k}$) dans une contrainte de
capacité linéaire. Le choix entre plusieurs types de machines ou de convoyeurs, par exemple « 3 assembleurs
lents ou 1 rapide », devient une combinaison entière que le solveur explore. Le modèle est donc un
**PLNE**, résolu tel quel par SCIP et CP-SAT. Sa relaxation continue, résolue par GLOP, donne les
**ratios idéaux** (machines fractionnaires) et une borne.

### Objectifs (lexicographiques)

- `min_machines` : ① min $\sum c_m n_{r,m} + \sum c_k B_{i,k}$ ; ② min ressources extraites + surplus.
- `max_output` : ① max $\lambda$ ; ② min coût du parc ; ③ min ressources + surplus.

Après chaque phase, la valeur optimale est figée par une contrainte, puis la phase suivante est résolue
avec la solution précédente comme point de départ.

### Détails d'implémentation

- **Coefficients exacts.** Le modèle est d'abord construit avec des `Fraction` (0,98 × 1,1 × 2 reste exact),
  puis chaque ligne est multipliée par le PPCM de ses dénominateurs pour CP-SAT.
- **Discrétisation pour CP-SAT.** CP-SAT ne travaille qu'avec des entiers : les débits sont exprimés en
  1/échelle d'item/s. L'échelle est choisie automatiquement (`auto_scale`) pour que le débit de sortie de la
  relaxation ait environ 4 chiffres significatifs. Avec une échelle fixe (1/1000), CP-SAT perdait jusqu'à
  4,8 % de débit sur les lignes très lentes ; avec l'échelle adaptative, l'écart à SCIP est d'au plus 0,05 %.

## 2. Baseline

C'est la méthode des « calculateurs Factorio » : on part des cibles et on remonte l'arbre. Pour chaque
item, on prend une recette productrice fixe, on calcule le débit nécessaire en tenant compte des pertes,
on propage aux entrées jusqu'à stabilisation (ce qui gère les intermédiaires partagés), puis chaque poste
reçoit ⌈besoin⌉ machines, en commençant par le type au meilleur rapport coût/vitesse. En mode
`max_output`, une dichotomie cherche le plus grand λ dont le plan arrondi respecte le parc et les
ressources. La baseline ignore les sous-produits et ne mélange pas intelligemment les types de machines.

## 3. Vérificateur indépendant

`verifier.py` n'importe ni la formulation ni les solveurs. Il relit le problème brut et la solution.

1. **Contrôle statique.** Il recompte toutes les violations : bilans avec pertes et productivité,
   capacités, catégories de machines, intégrité, parc par type et total, plafonds de ressources,
   demandes ou ratios, capacité des convoyeurs.
2. **Simulation de la ligne.** Chaque machine est simulée individuellement, avec des crafts discrets
   d'une durée de $t_r / v_m$, des tampons d'entrée bornés, des pertes appliquées à chaque sortie et un
   **répartiteur** (*splitter*) par item qui partage la production entre consommateurs selon les
   proportions du plan.
   - Ce qui ne trouve pas de place **reste sur le convoyeur** et est re-proposé au pas suivant
     (refoulement, comme dans le jeu), au lieu d'être détruit.
   - La simulation démarre **à chaud** : machines déjà en cours de cycle selon l'utilisation prévue,
     tampons à moitié pleins. Ce stock est fini : un plan déficitaire l'épuise en quelques dizaines de
     secondes.
   - Le **régime permanent** est détecté quand deux fenêtres de mesure successives donnent le même débit,
     à 0,5 % près. Les fenêtres contiennent environ 20 crafts de la dernière recette, et les crafts en
     cours sont comptés au prorata pour éviter l'erreur de quantification.
   - La solution est **confirmée** si le débit simulé atteint le débit annoncé à 3 % près.

Les tests vérifient que le vérificateur **détecte** les erreurs injectées : machine retirée (capacité
violée, débit simulé plus faible), sortie gonflée (bilan violé, simulation non confirmée), ressource
dépassée, machine non entière, parc dépassé, mauvaise catégorie.

> Deux choix du simulateur sont nés de la mise au point. Le générateur crée parfois des **boucles de
> recyclage** (une recette rend une partie de ses entrées, comme l'enrichissement Kovarex). Démarrée à
> vide, une telle boucle exactement équilibrée n'atteint jamais son débit, car son stock de
> « catalyseur » ne se reconstitue pas. Par ailleurs, détruire les débordements transformait un
> déséquilibre passager en perte définitive. Le démarrage à chaud et le refoulement corrigent ces deux
> artefacts sans masquer les vrais déficits : les tests d'erreurs injectées échouent toujours.

## 4. Goulots d'étranglement

Pour chaque poste (une recette et son groupe de machines) et chaque ressource plafonnée, `analysis.py`
calcule par PL la **capacité isolée** $\lambda_e$. C'est le débit que la ligne atteindrait si *seul* cet
élément était limité, en conservant les ratios entre produits et les pertes. La **marge** vaut
$\lambda_e/\lambda - 1$ ; un élément de marge nulle est un **goulot**, et le classement des marges donne
l'ordre dans lequel investir. Contrairement au test « ajouter une machine et voir », ce critère reste
correct quand plusieurs postes saturent ensemble (co-goulots).

Sur les schémas, les goulots sont en **rouge** (cadre épais, mention GOULOT), les postes à plus de 90 %
d'utilisation en orange, les autres en vert ; les ressources sont en beige, les sorties en bleu, les
surplus en gris. Chaque arc porte le débit de chaque item.

![Ligne electronic-limited](resultats/bench/ligne_electronic-limited.png)

## 5. Générateur d'instances

`generate(seed, depth, branching, share_prob, alt_prob, byproduct_prob, loss_max, n_targets, mode, …)`
construit l'arbre de haut en bas. Chaque item reçoit une recette dont les entrées sont de nouveaux
items du niveau inférieur, des ressources brutes, ou (avec la probabilité `share_prob`) un item déjà
créé plus bas. On obtient alors un **DAG** avec des intermédiaires partagés, sans cycle possible.

On peut aussi ajouter des **recettes alternatives**, des **sous-produits** et des **pertes**. En mode
demande, la demande est normalisée pour viser environ 5 machines par recette : les quantités se
multipliant d'un niveau à l'autre, une demande fixe donnait plus de 14 000 machines à profondeur 6.
Tout est reproductible à partir de la graine.

## 6. Résultats expérimentaux

Les résultats complets sont dans `resultats/bench/` (`RESULTATS.md`, CSV et figures).
Ils sont reproductibles avec `python main.py bench`.

### E1 — Scénarios Factorio (recettes réelles)

| Scénario | Mode | Baseline | CP-SAT (= SCIP) | GLOP (borne) |
|---|---|---|---|---|
| red-science : 1 pack rouge/s | coût | 33 | 33 | 31,6 |
| red-green : 1 rouge + 1 vert/s, convoyeurs | coût | 103 | 103 | 91,0 |
| red-green-lossy : idem, 2 % de pertes | coût | 103 (69 machines) | 103 (65 machines) | 93,1 |
| plastic : 10 plastiques/s (pétrole) | coût | 145 | **105** | 101,5 |
| chemical-science : 0,5 pack bleu/s | coût | 158 | **148** | 133,4 |
| electronic-limited : parc et minerai plafonnés | débit | 6,667/s | 6,667/s | 6,75/s |
| science-mix-limited : 60 machines | débit | 2,0/s | 2,0/s | 2,19/s |

**Les 28 solutions** (7 scénarios × 4 méthodes) passent le contrôle statique **et** la simulation.
Sur les arbres simples, la règle « arrondir au supérieur » suffit déjà. L'optimisation fait la
différence dès qu'il y a des **choix** :

- **plastic** : le solveur choisit le traitement avancé du pétrole plus le craquage de l'huile légère
  plutôt que le traitement basique. Il laisse même l'huile lourde en surplus, car un craqueur coûte plus
  cher que le pétrole économisé : −28 % de coût.
- **chemical-science** : un mélange de types de machines bien choisi donne −6 %.

### E2 — Passage à l'échelle (60 instances générées, 4 à 122 recettes, pertes ≤ 3 %)

| | Mode demande (coût) | Mode débit |
|---|---|---|
| Baseline : écart à l'optimum (médiane / max) | +4,1 % / +2 926 % | −11,5 % / −97,5 % |
| Baseline strictement moins bonne | 18 / 30 | 24 / 30 |
| CP-SAT : écart à SCIP (max) | 0,000 % | 0,046 % |
| Relaxation GLOP : écart moyen à l'entier | 5,7 % | 7,9 % |
| Temps moyen / max — CP-SAT | 0,13 s / 1,7 s | 0,99 s / 17 s |
| Temps moyen / max — SCIP | 0,02 s / 0,17 s | 0,26 s / 3,9 s |
| Vérification statique / simulation | 120/120 · 60/60 | 120/120 · 60/60 |

![E2](resultats/bench/e2_scaling.png)

Les écarts énormes de la baseline (×30 en coût) apparaissent sur les instances avec **sous-produits et
boucles de recyclage**, qu'elle ignore. Sur ce modèle, SCIP (PLNE) est plus rapide que CP-SAT : les
débits continus lui conviennent mieux que la discrétisation imposée à CP-SAT. Les deux trouvent le même
optimum, ce qui valide mutuellement les implémentations.

### E3 — Effet des pertes de manutention (1 rouge/s + 1 vert/s)

Passer de 0 % à 10 % de pertes fait monter le coût de 92 à 124 (+35 %) et l'extraction de minerai de
fer de 7,5 à 10,9 items/s. La courbe entière est **en escalier** : 1 % de pertes suffit à faire sauter
une machine de palier (92 → 102), alors que la relaxation continue ne croît que de 2 %. C'est
exactement l'effet de seuil que la linéarisation par entiers capture.

![E3](resultats/bench/e3_pertes.png)

### E4 — Variante « nombre de machines limité » (rouge = vert, 6 assembleurs 3 et 10 fours en acier max.)

CP-SAT fait toujours au moins aussi bien que la baseline gloutonne (à la résolution de 1e-4 item/s près), et jusqu’à **+12,5 %** de débit
(budget 25 : 0,75/s contre 0,667/s). Le goulot principal identifié est presque toujours l'assemblage
des packs verts. L'écart à la courbe GLOP mesure le prix de l'intégrité.

![E4](resultats/bench/e4_budget.png)

## 7. Limites et pistes

- Le modèle est en **régime permanent** : il ne gère ni l'ordonnancement, ni les temps de démarrage, ni
  la géométrie des convoyeurs et des bras (le simulateur suppose un répartiteur parfait par item).
- Les pertes sont **proportionnelles** au flux. Des pertes croissantes avec la saturation se
  linéariseraient de la même façon, par paliers avec des binaires (formulation SOS2).
- Les données Factorio couvrent les packs rouge, vert et bleu et la chaîne pétrolière en version 1.1.
  Les coûts des machines sont arbitraires (ordres de grandeur).
- Pistes :
  - énergie (contrainte de puissance) et modules ou beacons comme variables de décision ;
  - **balancers de convoyeurs** au sens strict du jeu (réseaux de splitters N→M), qui forment un autre
    problème combinatoire ;
  - objectif bi-critère coût/débit, avec le front de Pareto obtenu par la méthode ε-contrainte (E4 en
    est une coupe).

**Plan B pour la démonstration :** le projet fonctionne hors ligne, sans API ni GPU. Les schémas et résultats
déjà calculés sont dans `resultats/`, et matplotlib remplace Graphviz si `dot` n'est pas installé.

## Licences

OR-Tools : Apache 2.0 · networkx : BSD 3 clauses · matplotlib : licence matplotlib (type PSF) · pytest : MIT.
Provenance des données : voir [`data/README.md`](data/README.md).

## Références

- R. K. Ahuja, T. L. Magnanti, J. B. Orlin, *Network Flows: Theory, Algorithms, and Applications*, 1993 —
  flots généralisés (gains et pertes), ch. 15.
- Wiki officiel de Factorio : recettes, vitesses de fabrication des machines, débits des convoyeurs
  (source des données de `factorio.py`).
- Documentation OR-Tools : CP-SAT, `pywraplp` (GLOP, SCIP).
- Supports CoursIA : *Frontieres-02-Factorio-Balancer*, *CSP-5-Optimization*.
