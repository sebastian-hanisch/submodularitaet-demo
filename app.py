"""Submodularität - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 11 der Reihe „Matroide und Submodularität“ (Bereich Kombinatorik). Aufbau und Regeln: DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import smg_constants as C
from smg_algorithm import elements
from smg_evaluation import (
    Settings,
    bound_series,
    bound_table,
    card_series,
    card_table,
    dpp_rows,
    dpp_series,
    dpp_view,
    half_view,
    instance,
    household_rounds,
    matroid_series,
    matroid_table,
    num,
    play_view,
    prozent,
    round_rows,
    round_text,
    run_view,
    synergy_series,
    synergy_view,
    tight_rows,
    tight_view,
    verdict_bound,
    verdict_bound_series,
    verdict_card,
    verdict_dpp,
    verdict_dpp_series,
    verdict_half,
    verdict_matroid,
    verdict_play,
    verdict_quota,
    verdict_run,
    verdict_synergy,
    verdict_synergy_series,
    verdict_tight,
)
from smg_layout import dunkles_design, kopf_css
from smg_pdf_export import build_pdf
from smg_presets import bounds, init_session_state_defaults, load_permalink_settings, randomize_seed, sidebar_presets, sync_query_params
from smg_visualization import build_bar_chart, build_cover_map, build_dpp

st.set_page_config(page_title="Submodularität – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Greedy und Optimum rechnen …")
def _run(settings):
    return run_view(settings)


@st.cache_data(show_spinner="100 Pläne durchrechnen (einige Sekunden) …")
def _card(reach):
    return card_series(reach)


@st.cache_data(show_spinner="100 Pläne durchrechnen (einige Sekunden) …")
def _matroid(reach):
    return matroid_series(reach)


@st.cache_data(show_spinner="100 Pläne durchrechnen (einige Sekunden) …")
def _bound(reach):
    return bound_series(reach)


@st.cache_data(show_spinner="100 Pläne mit Bonus durchrechnen …")
def _syn_series(reach, cons, k, bonus):
    return synergy_series(reach, cons, k, bonus)


@st.cache_data(show_spinner="Alle Teilmengen der Punkte durchgehen …")
def _dpp(seed, k, sigma, quota):
    return dpp_view(seed, k, sigma, quota)


@st.cache_data(show_spinner="40 Punktwolken durchrechnen (einige Sekunden) …")
def _dpp_series(k, sigma):
    return dpp_series(k, sigma)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in smg_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("📉 Submodularität – wann Greedy fast optimal ist")
st.markdown(
    """
Bisher war Greedy **optimal**, weil die Struktur ein Matroid ist. Was bleibt, wenn sie keins ist, aber **abnehmender Zusatznutzen** gilt? Dann heißt die Zielfunktion **submodular**: Der Zuwachs einer Leitung **nimmt ab**, je mehr schon gewählt ist. Für solche Funktionen hat Greedy eine **Garantie**: mindestens **1 − (1 − 1/k)^k** des Optimums bei höchstens k Leitungen (nahe 63 % für große k) und **1/2** unter einer Matroidschranke. Beide Zahlen sind **scharf**, es gibt Instanzen (mit ungünstigem Gleichstand), bei denen Greedy so viel erreicht, aber auf den Plänen der Reihe liegt Greedy im Median **beim Optimum** und meist nahe daran. Nach dem Lauf gibt es eine **Schranke pro Instanz**, und ohne Submodularität ist die Garantie nicht mehr abgesichert. Im zweiten Tab: **Vielfalt** durch die Log-Determinante.

Dies ist das **elfte Stück** der Reihe „Matroide und Submodularität“. Beispiel: **Leitungen** wählen, die möglichst viele **Haushalte** abdecken. Weiter unten: fünf Experimente (🔬), eine **Spielwiese**, der Tab **Vielfalt**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**. Greedy auf Ausbreitung im Netz (Einflussmaximierung, CELF) zeigt die Netzwerkanalyse-Reihe.
"""
)

with st.expander("So hängt es zusammen", expanded=True):
    st.markdown(
        """
1. **Abdeckung:** f(S) = Zahl der Haushalte, die von mindestens einer Leitung in S erreicht werden. **Submodular:** f(A + e) − f(A) ≥ f(B + e) − f(B) für A ⊆ B und e ∉ B (der Zuwachs nimmt ab). **Monoton:** Hinzufügen schadet nie.
2. **Greedy:** in jeder Runde die zulässige Leitung mit dem größten Zuwachs nehmen. Die Zuwächse der Runden nehmen dabei nie zu.
3. **Garantie:** Greedy erreicht bei monotoner submodularer f mindestens 1 − (1 − 1/k)^k des Optimums (k Leitungen) beziehungsweise 1/2 (Matroidschranke). Scharf: Es gibt Familien, bei denen (mit ungünstigem Gleichstand) genau das herauskommt.
4. **Schranke nach dem Lauf:** Optimum ≤ f(S) + größtes Gewicht einer zulässigen Menge, wenn jede Leitung mit ihrem Zuwachs zu S gewichtet wird (bei Matroiden berechnet Greedy aus Stück 5 dieses Gewicht). Sie gilt für jede Instanz.
5. **Ohne Submodularität** (zum Beispiel ein Bonus für ein Leitungspaar) ist die Garantie nicht mehr abgesichert.
6. **Vielfalt:** log det(I + L_S) ist monoton und submodular; Greedy darauf wählt Punkte, die in 15 von 40 Punktwolken (k = 4, σ = 0,2) weiter auseinander liegen als bei „nur die beste Qualität“, in den übrigen 25 gleich weit, nie näher.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Plan**")
    n = st.slider("Standorte (mit Depot A)", *bounds("n_slider"), key="n_slider", help="Wie viele Standorte der Plan hat. Bis 8 (14 mögliche Leitungen, 16 384 Mengen).")
    seed = st.number_input("Zufalls-Seed (Plan und Haushalte)", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neuen Plan generieren", width="stretch", on_click=randomize_seed)
    reach = st.slider("Reichweite einer Leitung (in Hundertstel)", *bounds("reach_slider"), key="reach_slider", step=2, help="Ein Haushalt ist abgedeckt, wenn er höchstens so weit von einer gewählten Leitung entfernt ist (Einheitsquadrat).")
    st.markdown("**Nebenbedingung**")
    cons = st.selectbox("Welche Mengen sind zulässig?", C.CONSTRAINTS, key="cons_select", format_func=C.CONSTRAINT_NAMES.get,
                        help="Kardinalität: höchstens k Leitungen. Farben: höchstens eine Leitung je Kabelfarbe (Partitionsmatroid wie in Stück 7). Wald: keine Kreise (graphisches Matroid).")
    k = st.slider("Zahl k", *bounds("k_slider"), key="k_slider", help="Bei Kardinalität: höchstens k Leitungen; bei Farben: Zahl der Kabelfarben; beim Wald ohne Wirkung.")

sync_query_params({"n_slider": int(n), "seed_input": int(seed), "reach_slider": int(reach), "cons_select": cons, "k_slider": int(k)})

settings = Settings(int(n), int(seed), int(reach), cons, int(k))
ins = instance(settings)
v = _run(settings)
play_id = f"{settings.n}_{settings.seed}_{settings.reach}_{cons}_{settings.k}"

# --- Greedy-Lauf --------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Greedy-Lauf")
st.caption(f"Plan mit {settings.n} Standorten, {ins['inst'].m} möglichen Leitungen, {C.HOUSEHOLDS} Haushalte, Reichweite 0,{settings.reach:02d}. Zulässig: {C.CONSTRAINT_NAMES[cons]}"
           + (f", k = {settings.k}." if cons != "wald" else "."))
mc1, mc2, mc3, mc4 = st.columns(4)
mc1.metric("Greedy", num(v["greedy"]), help="Haushalte, die von den gewählten Leitungen abgedeckt werden.")
mc2.metric("Optimum", num(v["opt"]), help="Größter Wert über alle zulässigen Mengen (Aufzählung).")
ratio = v["greedy"] / v["opt"] if v["opt"] else 1.0
mc3.metric("Anteil", f"{prozent(ratio)} %", delta="optimal" if ratio > 1 - 1e-9 else f"{num(v['opt'] - v['greedy'])} fehlen", delta_color="off")
mc4.metric("Garantie", f"{prozent(v['guarantee'])} %", help="Worst-Case-Anteil für monotone submodulare Funktionen.")
r_idx = max(0, len(v["steps"]) - 1)
if len(v["steps"]) > 1:
    r_idx = st.slider("Runde", 1, len(v["steps"]), len(v["steps"]), key=f"round_{play_id}", help="Bis zu welcher Runde Greedys Wahl angezeigt wird.") - 1
show_opt = st.toggle("Optimum einblenden", value=False, key="show_opt", help="Zeigt die Leitungen des Optimums orange unterlegt.")
if v["steps"]:
    first = household_rounds(settings, v, r_idx)
    chosen = [st_["e"] for st_ in v["steps"][: r_idx + 1]]
else:
    first, chosen = [-1] * C.HOUSEHOLDS, []
col_a, col_b = st.columns([3, 2])
with col_a:
    st.plotly_chart(build_cover_map(ins["inst"], ins["homes"], first, chosen, elements(v["opt_mask"], ins["inst"].m) if show_opt else ()), width="stretch", key="map_run")
    st.caption("Quadrate: Standorte; dicke Linien: gewählte Leitungen; Punkte: Haushalte, gefärbt nach der Runde, in der sie zuerst abgedeckt werden (grau, offen: nicht abgedeckt).")
with col_b:
    st.markdown("**Die Runden von Greedy** (Zuwächse nehmen nie zu)")
    st.dataframe(round_rows(settings, v, r_idx), hide_index=True, width="stretch")

if st.button("📄 PDF des aktuellen Beispiels erstellen", key="pdf_make"):
    st.session_state["pdf_made"] = (settings, build_pdf(settings))
made = st.session_state.get("pdf_made")
if made and made[0] == settings:
    st.download_button("⬇️ PDF herunterladen", data=made[1], file_name="submodularitaet.pdf", mime="application/pdf", key="pdf_download")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie nah am Optimum bleibt Greedy, wenn der Zuwachs abnimmt?")
kind_v, text_v = verdict_run(settings, v)
getattr(st, kind_v)(text_v)
if v["steps"]:
    kind_v, text_v = round_text(settings, v, r_idx)
    getattr(st, kind_v)(text_v)

st.markdown("---")

tab_exp, tab_dpp = st.tabs(["🔬 Experimente", "🎲 Vielfalt (DPP)"])

with tab_exp:
    # --- Experimente -----------------------------------------------------------------------------------------------------------------------------

    st.subheader("🔬 Experiment 1: Garantie gegen Wirklichkeit")
    st.caption("Pläne mit 8 Standorten (Seeds 0 bis 99, Reichweite wie in der Seitenleiste), höchstens k Leitungen: Wie viel erreicht Greedy gegenüber dem Optimum, und wie oft liegt es unter der Garantie?")
    if st.button("📊 100 Pläne je k durchrechnen", key="card_run"):
        st.session_state["card_done"] = True
    if st.session_state.get("card_done"):
        rows = _card(settings.reach)
        st.dataframe(card_table(rows), hide_index=True, width="stretch")
        st.plotly_chart(build_bar_chart([f"k = {r['k']}" for r in rows], [100.0 * r["optimal"] / r["plans"] for r in rows], [C.COLOR_CHOSEN] * len(rows), "Schranke k", "Greedy optimal (%)", "%{x}: %{y:.0f} %"),
                        width="stretch", key="card_chart")
        kind_v, text_v = verdict_card(rows)
        getattr(st, kind_v)(text_v)

    st.subheader("🔬 Experiment 2: Die Garantie ist scharf")
    st.caption("Konstruierte Familie: k disjunkte optimale Mengen mit je k^k Haushalten; jede Greedy-Menge deckt ein Kter vom Rest jeder optimalen Menge ab und steht vorn (kleinere Nummer gewinnt den Gleichstand).")
    tk = st.slider("k der Familie", 1, C.TIGHT_K_MAX, 3, key="tight_k", help="Zahl der optimalen Mengen und der Runden.")
    kind_v, text_v = verdict_tight(int(tk))
    getattr(st, kind_v)(text_v)
    st.dataframe(tight_rows(), hide_index=True, width="stretch")

    st.subheader("🔬 Experiment 3: Matroidschranke")
    st.caption("Unter einer Matroidschranke garantiert Greedy nur 1/2. Auf den Plänen: Farben und Wald; dazu die konstruierte Familie, bei der die 1/2 fast erreicht wird.")
    if st.button("📊 100 Pläne mit Farben und Wald durchrechnen", key="matroid_run"):
        st.session_state["matroid_done"] = True
    if st.session_state.get("matroid_done"):
        mrows = _matroid(settings.reach)
        st.dataframe(matroid_table(mrows), hide_index=True, width="stretch")
        kind_v, text_v = verdict_matroid(mrows)
        getattr(st, kind_v)(text_v)
    eps = st.select_slider("ε der Familie", options=list(C.EPS_CHOICES), value=0.1, key="eps_slider", help="a und c decken Haushalt 1 (Gewicht 1 + ε), b deckt Haushalt 2 (Gewicht 1); a und b schließen sich aus. ε ist der Gewichtsvorsprung von Haushalt 1. a und c stehen gleich, Greedy nimmt wegen der Reihenfolge a und kann mit c nichts mehr dazugewinnen.")
    kind_v, text_v = verdict_half(float(eps))
    getattr(st, kind_v)(text_v)

    st.subheader("🔬 Experiment 4: Eine Schranke nach dem Lauf")
    st.caption("Optimum ≤ f(S) + größtes Gewicht einer zulässigen Menge, wenn jede Leitung mit ihrem Zuwachs zu S gewichtet wird. Hier für das Beispiel der Seitenleiste; auf Abruf über 100 Pläne.")
    kind_v, text_v = verdict_bound(settings, v)
    getattr(st, kind_v)(text_v)
    if st.button("📊 Schranke über 100 Pläne prüfen", key="bound_run"):
        st.session_state["bound_done"] = True
    if st.session_state.get("bound_done"):
        brows = _bound(settings.reach)
        st.dataframe(bound_table(brows), hide_index=True, width="stretch")
        kind_v, text_v = verdict_bound_series(brows)
        getattr(st, kind_v)(text_v)

    st.subheader("🔬 Experiment 5: Ohne Submodularität")
    st.caption("Bonus für das Paar der Leitungen 0 und 1 (Synergie): Die Funktion bleibt monoton, ist aber nicht mehr submodular. Wie oft verletzt sie die Zuwachs-Abnahme, und was wird aus der Garantie?")
    bonus = st.slider("Bonus für das Paar", 0, C.SYNERGY_MAX, C.DEFAULT_SYNERGY, key="syn_bonus", help="Zusätzliche Haushalte, wenn beide Leitungen gewählt sind (0: keine Synergie, die Abdeckung allein).")
    sv = synergy_view(settings, int(bonus))
    kind_v, text_v = verdict_synergy(settings, sv)
    getattr(st, kind_v)(text_v)
    if st.button("📊 100 Pläne mit diesem Bonus durchrechnen", key="syn_run"):
        st.session_state["syn_done"] = True
    if st.session_state.get("syn_done"):
        sr = _syn_series(settings.reach, cons, settings.k, int(bonus))
        kind_v, text_v = verdict_synergy_series(sr, int(bonus))
        getattr(st, kind_v)(text_v)

    st.markdown("---")

    # --- Spielwiese ------------------------------------------------------------------------------------------------------------------------------

    st.subheader("🛠️ Spielwiese: Nimmt der Zuwachs wirklich ab?")
    st.caption("Wählen Sie eine Menge B, eine Teilmenge A ⊆ B und eine Leitung e außerhalb von B. Die App vergleicht den Zuwachs von e zu A mit dem zu B.")
    labels = ins["labels"]
    b_set = st.multiselect("Menge B", list(range(ins["inst"].m)), default=[], key=f"play_b_{play_id}", format_func=lambda x: labels[x])
    a_set = st.multiselect("Teilmenge A ⊆ B", b_set, default=[], key=f"play_a_{play_id}", format_func=lambda x: labels[x])
    options = [None] + [x for x in range(ins["inst"].m) if x not in b_set]
    e_sel = st.selectbox("Leitung e", options, index=0, key=f"play_e_{play_id}", format_func=lambda x: "–" if x is None else labels[x])
    pv = play_view(settings, tuple(b_set), tuple(a_set), e_sel)
    kind_v, text_v = verdict_play(settings, pv)
    getattr(st, kind_v)(text_v)

with tab_dpp:
    st.subheader("🎲 Vielfalt auswählen: die Log-Determinante")
    st.caption("12 Punkte mit Qualität (Größe) in zwei Hälften (Gruppen links und rechts). f(S) = log det(I + L_S) mit L = q_i q_j exp(−d²/(2σ²)) belohnt gute **und** verschiedene Punkte: monoton und submodular, also gilt die Greedy-Garantie.")
    d1, d2, d3, d4 = st.columns(4)
    dseed = d1.number_input("Zufalls-Seed der Punkte", 0, C.SEED_MAX, C.DPP_SEED_DEFAULT, 1, key="dpp_seed")
    dk = d2.slider("Wie viele Punkte", C.DPP_K_MIN, C.DPP_K_MAX, C.DPP_K_DEFAULT, 1, key="dpp_k")
    dsigma = d3.select_slider("Ähnlichkeitsradius σ", options=[0.1, 0.2, 0.3, 0.4], value=C.DPP_SIGMA, key="dpp_sigma", help="Wie weit die Ähnlichkeit zweier Punkte reicht: größer heißt, nahe Punkte ersetzen sich stärker.")
    dquota = d4.slider("Höchstens je Seite (Quote)", 1, 5, 2, 1, key="dpp_quota", help="Fairness-Quote als Partitionsmatroid: höchstens so viele Punkte aus der linken und aus der rechten Hälfte (unabhängig von der Zahl der Punkte links).")
    dv = _dpp(int(dseed), int(dk), float(dsigma), int(dquota))
    names = list(dv["sets"])
    show = st.selectbox("Welche Auswahl zeigen?", names, index=0, key="dpp_show")
    st.plotly_chart(build_dpp(dv["pts"], dv["quality"], dv["groups"], dv["sets"][show], show), width="stretch", key="dpp_chart")
    st.dataframe(dpp_rows(dv), hide_index=True, width="stretch")
    kind_v, text_v = verdict_dpp(dv)
    getattr(st, kind_v)(text_v)
    kind_v, text_v = verdict_quota(dv)
    getattr(st, kind_v)(text_v)
    if st.button("📊 40 Punktwolken durchrechnen", key="dpp_run"):
        st.session_state["dpp_done"] = True
    if st.session_state.get("dpp_done"):
        ds = _dpp_series(int(dk), float(dsigma))
        kind_v, text_v = verdict_dpp_series(ds)
        getattr(st, kind_v)(text_v)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist (wer setzt an) |
|---|---|
| **Monoton und submodular** | Die Garantie gilt nur dafür. Schon ein Paarbonus lässt Greedy bei manchen Plänen unter die Garantie fallen (Experiment 5). Nicht-monotone Funktionen brauchen andere Verfahren. **(Stück 12)** |
| **Eine Matroidschranke** | Der Schnitt zweier Nebenbedingungen ist kein Matroid mehr; die Garantie wird schlechter. Auf diesen Plänen wirkt der Wald neben den Farben nicht, ein Vergleich ist daher nicht aussagekräftig. **(nicht in dieser Reihe)** |
| **Kleine Grundmengen (höchstens 14 Leitungen)** | Das Optimum und die Zuwachs-Prüfung werden aus allen Mengen berechnet. Bei großen Instanzen gibt es kein Optimum zum Vergleichen; dort hilft nur die Schranke nach dem Lauf, und sie ist nicht immer besser als die Worst-Case-Garantie (Experiment 4). **(Stück 12)** |
| **Greedy ohne Beschleunigung** | Jede Runde wertet alle Leitungen aus. Lazy Greedy und CELF sparen Auswertungen bei gleicher Wahl. **(Stück 12; Einflussmaximierung in der Netzwerkanalyse)** |
| **Das Beispiel ist klein und zufällig** | Die Anteile gelten für die gezeigten Pläne (Seeds 0 bis 99), 40 Haushalte und die gewählte Reichweite, nicht allgemein. **(nicht allgemein)** |
| **Log-Determinante** | log det(L_S) allein ist submodular, aber nicht allgemein monoton (ein Element mit Eigenwert unter 1 senkt sie); mit dem „+ I“ ist die Monotonie und damit die Garantie gegeben. Bewiesen über das Schur-Komplement (📐) und an 30 Zufallsmatrizen nachgemessen. **(nicht in dieser Reihe)** |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben** eine endliche Menge $E$ und $f : 2^E \to \mathbb{R}$. Der **Zuwachs** ist $\Delta(e \mid S) = f(S \cup \{e\}) - f(S)$.

| Begriff | Definition |
|---|---|
| monoton | $f(A) \le f(B)$ für $A \subseteq B$ |
| submodular | $\Delta(e \mid A) \ge \Delta(e \mid B)$ für $A \subseteq B$, $e \notin B$ |
| Abdeckung | $f(S) = \lvert \bigcup_{e \in S} U_e \rvert$ (monoton und submodular) |

**Greedy.** $S_0 = \emptyset$; $S_{i+1} = S_i \cup \{e\}$ mit $e \in \arg\max \{\Delta(e \mid S_i) : S_i \cup \{e\} \text{ zulässig}\}$. Bei submodularem $f$ und einer Matroidschranke nehmen die Zuwächse $\Delta(e_i \mid S_{i-1})$ nie zu: $e_{i+1}$ war schon eine Runde früher zulässig (Teilmengen zulässiger Mengen sind zulässig), und sein Zuwachs ist seither nicht gestiegen.

**Garantien.** Für monotones submodulares $f$ mit $f(\emptyset) = 0$: Greedy mit höchstens $k$ Elementen erreicht mindestens $\big(1 - (1 - 1/k)^k\big)\, \mathrm{OPT}$ (für $k \to \infty$ gegen $1 - 1/e$), unter einer Matroidschranke mindestens $\tfrac12\, \mathrm{OPT}$. Die Familie mit $k$ optimalen Mengen aus je $k^k$ Haushalten erreicht die erste Zahl genau, die mit der Partition $\{a, b\}, \{c\}$ die zweite für $\varepsilon \to 0$.

**Schranke nach dem Lauf.** Für das Greedy-Ergebnis $S$ und eine zulässige Menge $O$: $f(O) \le f(S \cup O) \le f(S) + \sum_{e \in O \setminus S} \Delta(e \mid S)$. Also gilt $\mathrm{OPT} \le f(S) + \max \{ \sum_{e \in I} \Delta(e \mid S) : I \text{ zulässig} \}$; bei einer Matroidschranke berechnet Greedy mit den Gewichten $\Delta(e \mid S)$ das Maximum.

**Vielfalt.** $f(S) = \log\det(I + L_S)$ mit $L_{ij} = q_i q_j \exp(-d_{ij}^2 / 2\sigma^2)$ ist monoton und submodular. Mit $M = I + L$ ist der Zuwachs $\Delta(e \mid S) = \log c(e \mid S)$ mit dem Schur-Komplement $c(e \mid S) = M_{ee} - M_{eS} M_{SS}^{-1} M_{Se}$, der bedingten Varianz von $e$ gegeben $S$ bei Kovarianz $M$. Sie wächst nicht, wenn $S$ wächst (submodular), und ist wegen des $+ I$ mindestens $1$ (monoton). Der Mindestabstand ist kein Ziel von $f$: Über 40 Punktwolken ($k = 4$, $\sigma = 0{,}2$) ist er bei Greedy 15-mal größer als bei „nur Qualität“ und 25-mal gleich groß.

**Literatur.** Die Garantien $1 - (1 - 1/k)^k$ und $1/2$ für Greedy, Feiges Härteschranke $1 - 1/e$ und die spätere Verbesserung der $1/2$ bei Matroiden stehen in Auszügen zur Maximierung monotoner submodularer Funktionen unter einer Matroidschranke (IBM Research, Isabelle-Formalisierung `Submodular_Greedy`); instanzabhängige Schranken in arXiv 2008.05391; Vielfalt unter Matroidschranken in arXiv 1607.01551 (Quelle: Websuche, Auszüge, nicht gegen die Primärtexte geprüft; Nemhauser, Wolsey, Fisher 1978 und Schrijver nicht eingesehen). Die Schranke nach dem Lauf, die scharfen Familien und die Aussagen zur Log-Determinante sind hier hergeleitet beziehungsweise gemessen.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Matroide: vom Spannbaum zur Verfahrenswahl](https://sebastianhanisch.net/konzepte-matroide.html)."
)
