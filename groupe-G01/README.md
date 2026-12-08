# F1 — Abstract Dialectical Frameworks : au-delà des attaques binaires

Groupe **G01** · MSMIN5IN43 Intelligence Artificielle II (EPF, Min2) · 2026-2027

## Groupe

| Membre (compte GitHub) | Contribution principale |
|---|---|
| @tristanbrouille| Tout le projet|

> **Usage d'un assistant IA (déclaration conforme à `AGENTS.md`).** Une grande partie du code, des tests, du notebook et de ce README a été produite avec l'aide de Claude (Anthropic), puis relue par le groupe.

## Sujet

- **Identifiant du catalogue :** F1 — *Abstract Dialectical Frameworks : au-delà des attaques binaires* (difficulté 4/5)
- **Problématique :** les AF de Dung ne connaissent que l'attaque binaire. Dans un ADF, chaque argument porte une **condition d'acceptation** propositionnelle, ce qui permet d'exprimer le support, l'attaque conjointe ou des dépendances arbitraires. Comment calculer les sémantiques d'un ADF, prouver que les résultats sont justes, et que gagne-t-on par rapport à Dung ?
- **MVP réalisé :**
  - lecture et écriture du format k++ADF (celui de DIAMOND et de Tweety) ;
  - opérateur caractéristique à trois valeurs **Γ exact**, et sémantiques fondée, admissible, complète, préférée et modèle à deux valeurs ;
  - trois moteurs : énumération naïve (baseline), recherche arborescente avec élagage et propagation, variante SAT ;
  - un **vérificateur indépendant** ;
  - une **comparaison automatique avec TweetyProject 1.30** ;
  - des études de cas où ADF ≠ AF ;
  - des mesures de passage à l'échelle.

## Architecture

```text
groupe-G01/
├── src/adf_g01/
│   ├── formula.py       formules (⊤, ⊥, ¬, ∧, ∨, →, ↔, ⊕), simplification partielle
│   ├── adf.py           ADF, interprétations 3 valeurs, ordre ≤_i, AF→ADF, nature des liens
│   ├── parser.py        lecture/écriture du format k++ADF, erreurs explicites
│   ├── semantics.py     Γ, fondée, admissible, complète, préférée, modèle (naive / backtracking / sat)
│   ├── sat.py           Tseitin + PySAT : validité de φ, modèles 2 valeurs par SAT
│   ├── dung.py          AF de Dung par ensembles (baseline + référence croisée)
│   ├── verifier.py      vérificateur indépendant (définitions à la lettre, sans le code des solveurs)
│   ├── tweety_bridge.py TweetyProject 1.30 via JPype (solveur natif MiniSat ou PySAT)
│   ├── generators.py    instances aléatoires à graine fixe + exemples commentés
│   ├── bench.py         protocoles de mesure (utilisés par le notebook)
│   └── __main__.py      ligne de commande
├── tests/               pytest : 546 tests
├── notebooks/F1_ADF_analyse.ipynb   théorie, exemples, ADF vs AF, vérification, mesures
├── app/streamlit_app.py             interface web interactive (Streamlit)
├── scripts/download_tweety.py       récupère les JAR Tweety (Maven Central) dans libs/
├── data/                exemples .adf + provenance (data/README.md)
├── results/             CSV des mesures (régénérés par le notebook)
```

**Flux.** Un fichier `.adf` passe par le parseur, qui produit un objet `ADF`. `semantics.compute(adf, sémantique, méthode)` calcule les interprétations. Elles sont ensuite contrôlées par `verifier.check_*` et comparées à `tweety_bridge.compute`.

**Calcul de Γ.** Pour chaque argument, on simplifie d'abord sa condition avec les valeurs déjà décidées. S'il reste au plus 10 parents indécis, on énumère les complétions ; au-delà, on fait deux appels SAT (φ satisfiable ? ¬φ satisfiable ?). Le résultat est exact, y compris sur les tautologies, là où une évaluation de Kleene se tromperait.

**Recherche (backtracking).** On fixe les arguments un par un. Γ est ≤_i-monotone, donc si un argument fixé à t a déjà Γ = f, aucune extension ne convient (coupure). Pour la sémantique complète, toute valeur décidée par Γ est imposée (propagation). Γ est mis à jour de façon incrémentale. Les préférées sont les complètes ≤_i-maximales.

**Vérificateur indépendant.** Il réécrit l'évaluation des formules, énumère [v]_2 sur *tous* les arguments indécis et applique les définitions à la lettre : point fixe, minimalité pour la fondée, maximalité pour les préférées. Il n'utilise ni `gamma`, ni `simplify`, ni SAT. Le mode exhaustif détecte aussi les solutions **manquantes** ou **en trop** (jusqu'à 10 arguments).

**Pont Tweety.** Tweety 1.30 charge ses solveurs SAT natifs avec `getResource(...).getPath()`, ce qui échoue quand la bibliothèque est dans un JAR. De plus, `Configuration.Builder` instancie toujours `NativeMinisatSolver`. Le pont extrait donc les `.dll`/`.so` dans `libs/native/` et place ce dossier en tête du classpath. Il propose aussi un solveur `pysat` qui implémente l'interface Java `IncrementalSatSolver` en Python (`@JImplements`).

## Installation

Prérequis : Python ≥ 3.10 ; Java ≥ 11 (JDK ou JRE) **uniquement** pour la comparaison avec Tweety.

```bash
cd groupe-G01
python -m venv .venv
.venv\Scripts\activate            # Windows (sous Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .                   # rend « adf_g01 » importable (le code est dans src/)
python scripts/download_tweety.py  # JAR Tweety 1.30 dans libs/ (optionnel, environ 2 Mo)
```

Le projet n'utilise aucun service externe ni aucune clé : `.env.example` est livré vide, comme le demande le gabarit.

## Utilisation

```bash
# toutes les sémantiques d'un fichier, avec vérification et comparaison Tweety
python -m adf_g01 data/examples/joint_attack_contested.adf --verify --tweety

# une sémantique, une méthode
python -m adf_g01 data/examples/support.adf -s preferred -m naive
```

En Python :

```python
from adf_g01 import parse_adf, compute
adf = parse_adf("s(a). s(b). s(c). ac(a,c(v)). ac(b,a). ac(c,neg(b)).")
[adf.format(v) for v in compute(adf, "grounded")]   # ['{a:t, b:t, c:f}']
```

Notebook : `jupyter notebook notebooks/F1_ADF_analyse.ipynb`, puis « Run All » (environ 1 min 30).

**Interface web (Streamlit)** : `streamlit run app/streamlit_app.py`, qui s'ouvre sur http://localhost:8501. Elle comporte cinq onglets :

- **L'ADF** : on choisit un exemple, on colle un texte, on charge un fichier `.adf` ou on génère un ADF aléatoire. L'onglet affiche les conditions d'acceptation, la nature de chaque lien (support, attaque, dépendant) et le graphe.
- **Sémantiques** : on choisit la sémantique et la méthode. On voit les interprétations, le temps de calcul, le nombre de nœuds explorés et d'appels SAT, ainsi que les arguments acceptés de façon crédule ou sceptique. On peut lancer le vérificateur indépendant et la comparaison avec Tweety.
- **Γ pas à pas** : les itérations de Γ jusqu'à la sémantique fondée.
- **ADF vs Dung** : la meilleure approximation de l'ADF par un AF (on garde les attaques, on oublie les supports) et la comparaison des conclusions.
- **Performance** : une mesure rapide qui compare les méthodes naïve et backtracking, et Tweety en option.

## Tests

```bash
python -m pytest -q -rs
```

Résultat obtenu : **546 passed** (Linux, Python 3.13, Java 21, Tweety 1.30). Si Java ou les JAR sont absents, les 195 tests de `test_tweety.py` sont **sautés**, avec leur motif affiché par `-rs`. Ils ne sont jamais désactivés.

Les tests couvrent :

- **le parseur** : les 9 cas d'erreur, l'aller-retour sur 20 ADF aléatoires, la nature des liens ;
- **les sémantiques** :
  - des valeurs calculées à la main sur les exemples ;
  - l'accord naive = backtracking = sat sur 40 ADF × 5 sémantiques, chaque résultat passant le vérificateur exhaustif ;
  - l'équivalence ADF(AF) = Dung sur 60 AF ;
  - les cas SAT (Γ à beaucoup de parents) et les entrées invalides ;
- **le vérificateur** : il doit **rejeter** les solutions non admissibles, non maximales ou non minimales, et signaler les solutions manquantes ou en trop. On vérifie aussi que le Γ de référence est égal au Γ rapide ;
- **Tweety** : l'accord sur les 8 exemples et sur 30 ADF aléatoires, pour chacune des 5 sémantiques, et l'accord entre les solveurs natif et PySAT.

## Résultats et évaluation

Le protocole complet est dans le notebook (section 7). Les instances sont des ADF aléatoires d'au plus 3 parents par argument, avec 3 graines par taille ; on retient le temps médian. Une assertion vérifie que toutes les méthodes rendent le même résultat, et une méthode qui dépasse 3 s sur une instance est abandonnée pour les tailles suivantes.

| Expérience | Résultat |
|---|---|
| ADF(AF) vs Dung (300 AF) | identiques pour les 5 sémantiques (300/300) |
| Notre moteur vs Tweety 1.30 (300 ADF, 4 à 12 arguments) | identiques pour les 5 sémantiques (300/300) |
| Test de mutation du vérificateur | 1 490 / 1 490 mutants invalides rejetés, 0 faux rejet |
| Baseline naïve | 0,6 s à 9 arguments (croissance en 3^n) |
| Backtracking (complète / préférée) | moins de 0,02 s jusqu'à 30 arguments, environ 0,15 s à 40 |
| Tweety, préférées | environ 0,004 s jusqu'à 40 arguments : plus rapide que nous à 40 |
| Tweety, complètes | 1,7 s à 20 arguments, abandonné ensuite : notre recherche est bien plus rapide ici |
| Γ sur k parents indécis | SAT plus rapide que l'énumération dès k ≈ 8 ; à k = 18 : 0,002 s contre 1,3 s |
| Modèles à deux valeurs (SAT direct) | 640 arguments en environ 0,003 s |
| Moteur ADF vs Dung direct sur AF | ADF jusqu'à environ 10 fois plus lent à 14 arguments : c'est le coût de la généralité |

**Études de cas où ADF ≠ AF** (notebook, section 5) :

- **Support** : quand le soutien d'un argument tombe, l'ADF le rejette, alors que l'AF, qui ignore le support, l'accepte. La conclusion change sur l'argument que cet argument attaque.
- **Attaque conjointe** ¬(a ∧ b) : si `b` tombe, l'ADF accepte la cible. L'AF, où `a` et `b` attaquent séparément, la rejette.
- **Ou exclusif** : le lien est *dépendant* (ni support ni attaque) ; il est inexprimable en AF comme en cadre bipolaire.

## Limites et plan B

- L'**énumération des admissibles** peut produire des centaines de résultats : la taille de la sortie domine le temps de calcul.
- La méthode `sat` n'est pas un encodage complet des sémantiques à trois valeurs. Les préférées sont $\Pi_2^P$-complètes en vérification : il faudrait de la QBF, ou une boucle *guess & check* comme dans Tweety. C'est la principale piste d'amélioration.
- Le vérificateur est limité à 16 arguments indécis, et le mode exhaustif à 10 arguments.
- Les instances sont uniquement aléatoires : nous n'avons pas utilisé de benchmark ICCMA pour les ADF.
- Le pont Tweety est testé sous Linux. Sous Windows, il utilise `minisat.dll`, livré dans le JAR. Sous macOS, Tweety ne fournit pas de bibliothèque native.
- **Plan B de démonstration** : si Java ou Maven Central sont indisponibles, tout fonctionne sans Tweety. La ligne de commande sans `--tweety`, le notebook, l'interface Streamlit et les tests tournent, et les tests Tweety sont sautés. Dans l'interface, la case Tweety affiche un avertissement au lieu de planter. Les sorties du notebook sont déjà enregistrées.

## Licence et références

- Code du groupe : MIT (licence du dépôt).
- TweetyProject : LGPL-3.0. Il n'est pas redistribué : `scripts/download_tweety.py` le télécharge.
- PySAT : MIT ; JPype : Apache-2.0 ; pandas, matplotlib et networkx : BSD.

Références :

1. G. Brewka, S. Woltran. *Abstract Dialectical Frameworks*. KR 2010.
2. G. Brewka, S. Ellmauthaler, H. Strass, J. P. Wallner, S. Woltran. *Abstract Dialectical Frameworks Revisited*. IJCAI 2013.
3. T. Linsbichler *et al.* *A Higher-Order Semantics for Abstract Dialectical Frameworks*, 2016 (référence du catalogue).
4. P. M. Dung. *On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and n-person games*. Artificial Intelligence 77, 1995.
5. TweetyProject, module `org.tweetyproject.arg.adf` (v1.30) — https://tweetyproject.org
6. Notebooks CoursIA : Tweety-07 *Extended Frameworks*, Argumentation-03 *Dung AF Semantics*.
