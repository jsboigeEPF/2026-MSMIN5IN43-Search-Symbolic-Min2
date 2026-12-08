# Compatibilité native T1 avec llama.cpp — sans génération

## Vérification réellement effectuée

Version installée et serveur annoncé : llama.cpp 1.1.0, build 12774,
commit `171527522` (`b12774-171527522`). Le serveur local annonce
`qwen2.5-1.5b-instruct`, Q4_K_M, contexte 4096 et quatre slots. Seules les
requêtes GET health/models/props ont été utilisées ; aucune completion, aucun
échantillonnage et aucun chargement de modèle par les outils de contrôle.

Les outils C++ sont liés aux bibliothèques **installées**, pas à une réécriture
Python :

- `tests/json_schema_to_gbnf.cpp` appelle `json_schema_to_grammar` de libllama-common
  pour convertir le schéma T1 inchangé. Le header `common/json.h` vient du même
  commit officiel, téléchargé dans un dossier temporaire, non redistribué ici.
- `tests/json_gbnf_check.cpp` appelle le parseur et le reconnaisseur de grammaire de
  libllama. Il utilise des API internes versionnées, sans vocabulaire de modèle.
- `tests/check_json_grammars.py` vérifie les 30 références originales et 13
  perturbations synthétiques en mémoire. Toutes les chaînes sont des JSON ASCII
  avec échappements Unicode ; ce contrôle n'évalue pas les chaînes UTF-8 brutes.

Résultats : **30/30 références représentables pour M2 et M3**, soit 60 contrôles
positifs. Les 43 chaînes par méthode ont été vérifiées (86 reconnaissances), sans
modifier les cas, leurs références ou les ressources actives.

## Limites effectivement observées

| Ressource native | Chaînes acceptées malgré leur non-conformité au schéma |
|---|---|
| Schéma converti M2 | price=-1, price=100001, screen_inches=101, ports USB-A dupliqués |
| GBNF explicite M3 | price=100001, ram_gb=0, ram_gb=1025, storage_gb=0, screen_inches=101 |

Ces exemples ne prouvent pas que le modèle les générera. Ils prouvent que ces
contraintes ne sont pas toutes imposées par le décodage de cette version. Le
validateur Python indépendant reste impératif pour **toutes** les méthodes. Aucun
schéma ou grammaire n'a été changé pour masquer ces limites. Le convertisseur
n'a émis aucun diagnostic sur stderr, ce qui ne constitue pas une garantie de
prise en charge de tous les mots-clés.

Le contrôle valide la conversion et la reconnaissance dans les bibliothèques du
build installé. Il ne validait pas, à lui seul, l'intégralité du parcours HTTP
response_format/grammar + modèle : cette dernière étape a depuis été autorisée
et exécutée sur le premier Smoke réel, décrit dans le complément ci-dessous. Ne pas utiliser une requête avec
max_tokens=0 comme substitut : aucune requête de génération n'a été envoyée.

Rapport détaillé, empreintes des bibliothèques, du header et des sources :
[json_compatibility/report.json](json_compatibility/report.json).
Grammaire dérivée de contrôle :
[json_compatibility/converted_schema.gbnf](json_compatibility/converted_schema.gbnf).
Elle n'est pas la grammaire active de M3 et ne doit pas la remplacer.

## Reproduction du contrôle hors ligne

Depuis le dossier du groupe, sur le même build macOS/Homebrew. Les binaires et le
header restent temporaires ; aucune dépendance du moteur n'est ajoutée.

```bash
native_dir="$(mktemp -d)"
llama_prefix=/opt/homebrew/Cellar/llama.cpp/1.1.0
curl -fL https://raw.githubusercontent.com/ggml-org/llama.cpp/171527522/common/json.h \
  -o "$native_dir/json.h"
clang++ -std=c++17 tests/json_schema_to_gbnf.cpp -I"$native_dir" \
  "$llama_prefix/lib/libllama-common.dylib" -Wl,-rpath,"$llama_prefix/lib" \
  -o "$native_dir/schema_to_gbnf"
clang++ -std=c++17 tests/json_gbnf_check.cpp \
  "$llama_prefix/lib/libllama.dylib" -Wl,-rpath,"$llama_prefix/lib" \
  -o "$native_dir/check_gbnf"
.venv/bin/python tests/check_json_grammars.py \
  "$native_dir/check_gbnf" "$native_dir/schema_to_gbnf" \
  --report "$native_dir/report.json"
```

Les API internes et le chemin des bibliothèques sont spécifiques à ce build.
Vérifier leurs empreintes contre le rapport ; sur une autre version, reconstruire
les outils avec les headers correspondants et consigner un nouveau contrôle.
Cette procédure est un contrôle technique, pas une expérience LLM, ni une preuve
statistique de correction du contenu.


## Complément après le premier Smoke réel

Le Smoke V1 a depuis exécuté six requêtes M2 et six requêtes M3 avec le modèle,
sans erreur HTTP ou serveur ; leurs douze sorties sont conformes au schéma.
Voir [T1_RESULTS.md](T1_RESULTS.md). Cette observation valide le fonctionnement
sur ces demandes, sans annuler les limites de contraintes constatées hors ligne.
Le contrôle natif ci-dessus et son rapport restent inchangés.
