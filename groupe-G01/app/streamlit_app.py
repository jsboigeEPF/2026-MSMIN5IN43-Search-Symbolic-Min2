"""Interface Streamlit du projet F1 (groupe G01) : explorer un ADF pas à pas.

Lancement (depuis le dossier groupe-G01) ::

    streamlit run app/streamlit_app.py

Onglets : l'ADF (conditions, nature des liens, graphe), ses sémantiques
(avec vérificateur et comparaison Tweety), l'itération de Γ vers la sémantique
fondée, la comparaison avec un AF de Dung et une mini-mesure de performance.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")  # rendu hors écran : évite un blocage avec les backends interactifs
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from adf_g01 import verifier  # noqa: E402
from adf_g01.adf import ADF, link_types  # noqa: E402
from adf_g01.dung import AF  # noqa: E402
from adf_g01.generators import EXAMPLES, random_adf, random_bipolar_adf  # noqa: E402
from adf_g01.parser import ADFParseError, parse_adf, write_adf  # noqa: E402
from adf_g01.semantics import METHODS, SEMANTICS, Stats, compute, grounded  # noqa: E402

st.set_page_config(page_title="F1 — ADF (G01)", page_icon="⚖️", layout="wide")

SEM_LABELS = {"grounded": "fondée", "admissible": "admissible", "complete": "complète",
              "preferred": "préférée", "model": "modèle (2 valeurs)"}
METHOD_LABELS = {"naive": "naïve (3ⁿ)", "backtracking": "backtracking", "sat": "SAT"}
EXAMPLE_HELP = {
    "support": "a soutient b, b attaque c",
    "joint_attack": "c rejeté seulement si a ET b",
    "joint_attack_contested": "attaque conjointe, b contesté par d",
    "threshold": "r accepté si au moins 2 sur 3",
    "self_support": "a se soutient lui-même",
    "xor": "c accepté si exactement un de a, b",
    "odd_cycle": "cycle impair de Dung",
    "tweety_example": "exemple livré avec Tweety",
}
CELL = {True: "t", False: "f", None: "u"}
CELL_STYLE = {"t": "background-color:#DCEBFA;color:#14213D;font-weight:600",
              "f": "background-color:#FBE3D6;color:#14213D;font-weight:600",
              "u": "color:#6B7280"}


# ------------------------------------------------------------------ helpers
@st.cache_resource(show_spinner=False)
def tweety_status():
    """Démarre la JVM une seule fois par session serveur."""
    try:
        from adf_g01 import tweety_bridge
        tweety_bridge.start()
        return tweety_bridge, None
    except Exception as e:  # Java, JPype ou JAR absents
        return None, str(e)


def table(adf: ADF, interps) -> pd.DataFrame:
    df = pd.DataFrame([[CELL[x] for x in v] for v in interps], columns=adf.arguments)
    df.index = [f"#{i + 1}" for i in range(len(df))]
    return df


def show_table(adf: ADF, interps) -> None:
    if not interps:
        st.info("Aucune interprétation pour cette sémantique.")
        return
    df = table(adf, interps)
    st.dataframe(df.style.map(lambda c: CELL_STYLE.get(c, "")), width="stretch")
    st.caption("t = accepté · f = rejeté · u = indécis")


def draw(adf: ADF, values=None):
    """Graphe de l'ADF. Arc plein = attaque, tirets = support, pointillés =
    dépendant/redondant ; la nature du lien est aussi écrite sur l'arc."""
    lt = link_types(adf)
    g = nx.DiGraph()
    g.add_nodes_from(adf.arguments)
    g.add_edges_from(lt)
    pos = nx.circular_layout(g) if len(adf) > 2 else nx.spring_layout(g, seed=1)
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    fill = {True: "#DCEBFA", False: "#FBE3D6", None: "#FFFFFF"}
    colors = [fill[values[i]] if values else "#FFFFFF" for i in range(len(adf))]
    labels = {a: (f"{a}\n{CELL[values[i]]}" if values else a) for i, a in enumerate(adf.arguments)}
    nx.draw_networkx_nodes(g, pos, ax=ax, node_color=colors, edgecolors="#14213D", node_size=1100)
    nx.draw_networkx_labels(g, pos, labels=labels, ax=ax, font_size=10)
    style = {"attaque": ("solid", "#C2501A"), "support": ("dashed", "#1F6FC9"),
             "dépendant": ("dotted", "#4A5568"), "redondant": ("dotted", "#A0A0A0")}
    for (u, v), kind in lt.items():
        ls, col = style[kind]
        nx.draw_networkx_edges(g, pos, edgelist=[(u, v)], ax=ax, style=ls, edge_color=col,
                               arrowsize=16, node_size=1100, connectionstyle="arc3,rad=0.12")
    if len(lt) <= 16:
        nx.draw_networkx_edge_labels(g, pos, edge_labels=lt, ax=ax, font_size=7, label_pos=0.4,
                                     connectionstyle="arc3,rad=0.12")
    ax.axis("off")
    fig.tight_layout()
    return fig


def show_fig(fig, width="stretch") -> None:
    st.pyplot(fig, width=width)
    plt.close(fig)  # libère la mémoire à chaque réexécution


# ------------------------------------------------------------------ source
st.title("Abstract Dialectical Frameworks")
st.caption("Projet F1 · MSMIN5IN43 · groupe G01 — au-delà des attaques binaires de Dung")

with st.sidebar:
    st.header("1. Choisir un ADF")
    source = st.radio("Source", ["Exemple", "Texte / fichier", "Aléatoire"], horizontal=False)
    text = ""
    if source == "Exemple":
        name = st.selectbox("Exemple", list(EXAMPLES), format_func=lambda k: f"{k} — {EXAMPLE_HELP.get(k, '')}")
        text = EXAMPLES[name]
    elif source == "Texte / fichier":
        up = st.file_uploader("Fichier .adf (format k++ADF)", type=["adf", "txt"])
        default = up.read().decode("utf-8") if up else EXAMPLES["support"]
        text = st.text_area("Contenu", default, height=220,
                            help="s(a). déclare un argument ; ac(a, formule). sa condition. "
                                 "Connecteurs : c(v), c(f), neg, and, or, imp, iff, xor.")
    else:
        kind = st.selectbox("Famille", ["ADF général", "ADF bipolaire"])
        n = st.slider("Nombre d'arguments", 2, 30, 6)
        k = st.slider("Parents max par argument", 1, 5, 3)
        seed = st.number_input("Graine", 0, 10_000, 0, step=1)
        gen = random_adf if kind == "ADF général" else random_bipolar_adf
        text = write_adf(gen(n, k, seed=int(seed)))

    st.header("2. Calcul")
    method = st.selectbox("Méthode", METHODS, index=1, format_func=METHOD_LABELS.get)

try:
    adf = parse_adf(text)
except ADFParseError as e:
    st.error(f"Fichier ADF invalide : {e}")
    st.stop()

if method == "naive" and len(adf) > 10:
    st.sidebar.warning("La méthode naïve teste 3ⁿ interprétations : au-delà de 10 arguments, "
                       "le backtracking est utilisé à la place.")
    method = "backtracking"

tab_adf, tab_sem, tab_gamma, tab_dung, tab_perf = st.tabs(
    ["L'ADF", "Sémantiques", "Γ pas à pas", "ADF vs Dung", "Performance"])

# ------------------------------------------------------------------ onglet 1
with tab_adf:
    left, right = st.columns([1, 1])
    with left:
        st.subheader(f"{len(adf)} arguments, {len(adf.links)} liens")
        st.dataframe(pd.DataFrame({
            "argument": adf.arguments,
            "condition d'acceptation φ": [str(adf.condition(a)) for a in adf.arguments],
            "parents": [", ".join(adf.parents[a]) or "—" for a in adf.arguments],
        }), hide_index=True, width="stretch")
        lt = link_types(adf)
        if lt:
            counts = pd.Series(list(lt.values())).value_counts()
            st.write("**Nature des liens** : " + " · ".join(f"{v} {k}" for k, v in counts.items()))
            if "dépendant" in counts:
                st.info("Au moins un lien est *dépendant* (ni support ni attaque) : "
                        "il est inexprimable avec un AF de Dung ou un cadre bipolaire.")
        with st.expander("Format k++ADF"):
            st.code(write_adf(adf), language="prolog")
    with right:
        if len(adf) <= 25:
            show_fig(draw(adf))
            st.caption("Trait plein = attaque · tirets = support · pointillés = dépendant")
        else:
            st.info("Graphe masqué au-delà de 25 arguments.")

# ------------------------------------------------------------------ onglet 2
with tab_sem:
    c1, c2, c3 = st.columns([2, 1, 1])
    sem = c1.selectbox("Sémantique", SEMANTICS, index=3, format_func=SEM_LABELS.get)
    do_verify = c2.checkbox("Vérificateur indépendant", value=len(adf) <= 10,
                            help="Réapplique les définitions sans le code du moteur. "
                                 "Mode exhaustif (aucune solution manquante) jusqu'à 10 arguments.")
    do_tweety = c3.checkbox("Comparer à Tweety 1.30", value=False)

    stats = Stats()
    t0 = time.perf_counter()
    res = compute(adf, sem, method, stats)
    dt = time.perf_counter() - t0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Interprétations", len(res))
    m2.metric("Temps", f"{dt * 1000:.1f} ms")
    m3.metric("Nœuds explorés", stats.nodes)
    m4.metric("Appels SAT", stats.sat_calls)
    tcol, gcol = st.columns([3, 2])
    with tcol:
        show_table(adf, res)
    if res and len(adf) <= 25:
        with gcol:
            pick = st.selectbox("Afficher sur le graphe", range(len(res)), format_func=lambda i: f"#{i + 1}")
            show_fig(draw(adf, res[pick]))

    acc = [a for i, a in enumerate(adf.arguments) if res and any(v[i] is True for v in res)]
    sk = [a for i, a in enumerate(adf.arguments) if res and all(v[i] is True for v in res)]
    st.write(f"**Acceptés dans au moins une** (crédule) : {', '.join(acc) or '—'}  \n"
             f"**Acceptés dans toutes** (sceptique) : {', '.join(sk) or '—'}")

    if do_verify:
        try:
            rep = verifier.check_all(adf, res, sem)
            if rep and len(adf) <= 10:
                rep = verifier.check_exhaustive(adf, res, sem)
                scope = "exhaustif : aucune solution fausse, manquante ou en trop"
            else:
                scope = "chaque solution est correcte (complétude non vérifiée au-delà de 10 arguments)"
            if rep:
                st.success(f"Vérificateur : OK ({scope}).")
            else:
                st.error("Vérificateur : ÉCHEC — " + " ; ".join(rep.violations[:5]))
        except ValueError as e:
            st.warning(f"Vérificateur non applicable : {e}")

    if do_tweety:
        tb, err = tweety_status()
        if tb is None:
            st.warning(f"Tweety indisponible : {err}")
        else:
            t0 = time.perf_counter()
            ref = tb.compute(adf, sem)
            tdt = time.perf_counter() - t0
            if ref == res:
                st.success(f"Tweety : résultat identique ({len(ref)} interprétations, {tdt * 1000:.1f} ms).")
            else:
                st.error(f"Tweety : résultat DIFFÉRENT ({len(ref)} interprétations).")
                show_table(adf, ref)

# ------------------------------------------------------------------ onglet 3
with tab_gamma:
    st.markdown(
        "On part de « tout indécis » et on applique l'opérateur **Γ** jusqu'à ce que rien ne change. "
        "Γ(v)(s) = **t** si φₛ est vraie dans toutes les complétions de v, **f** si elle est fausse "
        "dans toutes, **u** sinon. Le point fixe atteint est la sémantique **fondée**.")
    trace = []
    grounded(adf, trace=trace)
    df = table(adf, trace)
    df.index = [f"Γ^{i}" for i in range(len(trace))]
    st.dataframe(df.style.map(lambda c: CELL_STYLE.get(c, "")), width="stretch")
    st.caption(f"Point fixe atteint après {len(trace) - 1} application(s) de Γ. "
               "Chaque ligne ne fait qu'ajouter des décisions : Γ est monotone.")

# ------------------------------------------------------------------ onglet 4
with tab_dung:
    st.markdown(
        "Un AF de Dung ne connaît que l'attaque. Ici, on construit la **meilleure approximation par "
        "attaques** de l'ADF : chaque lien d'attaque devient une attaque, les supports et les liens "
        "dépendants sont **oubliés**. On compare ensuite les conclusions.")
    lt = link_types(adf)
    attacks = {(p, c) for (p, c), k in lt.items() if k == "attaque"}
    dropped = {(p, c): k for (p, c), k in lt.items() if k != "attaque"}
    af = AF(list(adf.arguments), attacks)
    if dropped:
        st.write("Liens perdus dans l'AF : " + ", ".join(f"{p}→{c} ({k})" for (p, c), k in dropped.items()))
    else:
        st.write("Tous les liens sont des attaques : l'AF devrait donner le même résultat.")
    sem_d = st.selectbox("Sémantique comparée", ["grounded", "preferred"], format_func=SEM_LABELS.get)
    if len(adf) > 16:
        st.info("Comparaison limitée à 16 arguments (Dung est calculé par force brute).")
    else:
        adf_res = compute(adf, sem_d)
        exts = [af.grounded_extension()] if sem_d == "grounded" else af.preferred_extensions()
        af_res = sorted({af.labelling(e) for e in exts}, key=lambda v: [CELL[x] for x in v])
        a, b = st.columns(2)
        with a:
            st.markdown("**ADF**")
            show_table(adf, adf_res)
        with b:
            st.markdown("**AF (support oublié)**")
            show_table(adf, af_res)
        if set(adf_res) == set(af_res):
            st.success("Mêmes conclusions.")
        else:
            st.warning("Conclusions différentes : l'AF ne sait pas exprimer ces liens.")
    st.caption("Remarque : une attaque conjointe ¬(a ∧ b) est classée « attaque » pour chaque parent ; "
               "l'AF la remplace donc par deux attaques séparées, ce qui est plus fort.")

# ------------------------------------------------------------------ onglet 5
with tab_perf:
    st.markdown("Mesure rapide sur des ADF aléatoires (graine fixe, 3 parents au plus). "
                "Les résultats complets sont dans le notebook.")
    p1, p2 = st.columns(2)
    sem_p = p1.selectbox("Sémantique ", ["complete", "preferred"], format_func=SEM_LABELS.get)
    max_n = p2.slider("Taille max", 6, 30, 16, step=2)
    with_tw = st.checkbox("Inclure Tweety", value=False)
    if st.button("Lancer la mesure"):
        tb, err = tweety_status() if with_tw else (None, None)
        if with_tw and tb is None:
            st.warning(f"Tweety indisponible : {err}")
        rows, bar = [], st.progress(0.0)
        sizes = list(range(4, max_n + 1, 2))
        for j, n in enumerate(sizes):
            inst = random_adf(n, 3, seed=10_000 * n)
            for m in ("naive", "backtracking"):
                if m == "naive" and n > 9:
                    continue
                t0 = time.perf_counter()
                compute(inst, sem_p, m)
                rows.append(dict(n=n, méthode=m, temps_s=time.perf_counter() - t0))
            if tb is not None:
                t0 = time.perf_counter()
                tb.compute(inst, sem_p)
                rows.append(dict(n=n, méthode="tweety", temps_s=time.perf_counter() - t0))
            bar.progress((j + 1) / len(sizes))
        df = pd.DataFrame(rows).pivot(index="n", columns="méthode", values="temps_s")
        colors = {"naive": "#f47230", "backtracking": "#257de0", "tweety": "#00b894"}
        fig, ax = plt.subplots(figsize=(7, 3.6))
        for col in df.columns:
            ax.plot(df.index, df[col], marker="o", label=col, color=colors[col])
        ax.set_yscale("log")
        ax.set_xlabel("nombre d'arguments")
        ax.set_ylabel("temps (s, log)")
        ax.grid(alpha=0.25)
        ax.legend()
        show_fig(fig)
        st.dataframe(df.style.format("{:.4f}"), width="stretch")
