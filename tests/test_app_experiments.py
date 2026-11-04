"""AppTest: Hauptansicht, Experimente, Spielwiese, Tab Vielfalt, Permalink und PDF (DEMO-PLAYBOOK §3, §5)."""

import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

import smg_constants as C
import smg_evaluation as ev
from smg_pdf_export import build_pdf

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
PLAY = "7_25_12_farbe_4"


def _app(params=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for key, value in (params or {}).items():
        at.query_params[key] = value
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texts(at):
    return [m.value for m in list(at.success) + list(at.info) + list(at.warning) + list(at.error)]


def _click_preset(at, name):
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]


def test_default_shows_the_gap_the_rounds_and_the_metrics():
    at = _app()
    assert [m.value for m in at.metric][:4] == ["14", "20", "70,0 %", "50,0 %"]
    texts = _texts(at)
    assert any("Greedy wählt **3 Leitungen** (B–G, E–G, F–G) und deckt **14** von 40 Haushalten ab" in t for t in texts)
    assert any(t.startswith("Runde 3: Greedy nimmt **E–G**") for t in texts)
    assert any("= **14** + **6** = **20**" in t for t in texts)


def test_round_slider_and_optimum_toggle():
    at = _app()
    at.slider(key=f"round_{PLAY}").set_value(1).run()
    assert not at.exception and any(t.startswith("Runde 1: Greedy nimmt **B–G**; sie deckt **8** weitere Haushalte ab, zusammen sind es **8** (vorher 0)") for t in _texts(at))
    at.toggle(key="show_opt").set_value(True).run()
    assert not at.exception


def test_main_verdict_matches_each_preset():
    expected = {
        "Standardfall (Voreinstellung)": "deckt **14** von 40 Haushalten ab; das Optimum aus allen 108 zulässigen Mengen ist **20**",
        "Kardinalität": "deckt **17** von 40 Haushalten ab; das Optimum aus allen 470 zulässigen Mengen ist **19**",
        "Wald": "deckt **21** von 40 Haushalten ab; das Optimum aus allen 1 448 zulässigen Mengen ist **22**",
        "Große Reichweite": "deckt **28** von 40 Haushalten ab; das Optimum aus allen 108 zulässigen Mengen ist **30**",
        "Kleiner Plan": "deckt **12** von 40 Haushalten ab; das Optimum aus allen 75 zulässigen Mengen ist **17**",
    }
    at = _app()
    for name, needle in expected.items():
        _click_preset(at, name)
        assert any(needle in t for t in _texts(at)), name


def test_constraint_selectbox_changes_the_guarantee():
    at = _app()
    at.sidebar.selectbox(key="cons_select").set_value("card").run()
    assert not at.exception and at.metric[3].value == "68,4 %"                     # Kardinalität mit k = 4
    at.sidebar.slider(key="k_slider").set_value(2).run()
    assert not at.exception and at.metric[3].value == "75,0 %"


def test_experiment_two_tight_family_follows_the_slider():
    at = _app()
    assert any("Für k = 3: Greedy deckt **57** von **81**" in t for t in _texts(at))
    at.slider(key="tight_k").set_value(4).run()
    assert not at.exception and any("Greedy deckt **700** von **1 024**" in t for t in _texts(at))


def test_experiment_three_half_family_follows_epsilon():
    at = _app()
    assert any("Mit ε = 0,1: Greedy nimmt **a**" in t and "Verhältnis **0,524**" in t for t in _texts(at))
    at.select_slider(key="eps_slider").set_value(0.01).run()
    assert not at.exception and any("Mit ε = 0,01:" in t and "Verhältnis **0,502**" in t for t in _texts(at))


def test_experiment_five_follows_the_bonus():
    at = _app()
    assert any("sind es **2 048** (Monotonie: 0 Verletzungen)" in t for t in _texts(at))
    at.slider(key="syn_bonus").set_value(0).run()
    assert not at.exception and any("Ohne Bonus ist die Funktion submodular" in t for t in _texts(at))


def test_on_demand_tables_appear_and_stay():
    at = _app()
    assert not any("500 Läufen" in t or "Bei **500** Läufen" in t for t in _texts(at))
    at.button(key="card_run").click().run()
    assert not at.exception and any("Bei **500** Läufen (Pläne mit 8 Standorten, k = 2 bis 6) liegt Greedy **nie** unter der Garantie" in t for t in _texts(at))
    at.button(key="matroid_run").click().run()
    assert not at.exception and any("Farben im Minimum **0,714**, Wald **0,952**" in t for t in _texts(at))
    at.button(key="bound_run").click().run()
    assert not at.exception and any("bei **allen 400** Läufen gültig" in t for t in _texts(at))
    at.button(key="syn_run").click().run()
    assert not at.exception and any("Mit Bonus 8 liegt das Verhältnis im Median bei" in t for t in _texts(at))
    _click_preset(at, "Wald")
    assert any("Bei **500** Läufen" in t for t in _texts(at))                         # die Ergebnisse bleiben nach anderen Änderungen


def test_dpp_tab_follows_its_widgets_and_the_series():
    at = _app()
    assert any("Greedy auf log det(I + L_S) erreicht **100,0 %**" in t for t in _texts(at))
    at.slider(key="dpp_k").set_value(3).run()
    assert not at.exception and any("Garantie 70,4 %" in t for t in _texts(at))
    at.slider(key="dpp_quota").set_value(1).run()
    assert not at.exception and any(t.startswith("Mit höchstens 1 Punkten je Seite") for t in _texts(at))
    at.selectbox(key="dpp_show").set_value("Zufall").run()
    assert not at.exception
    at.button(key="dpp_run").click().run()
    assert not at.exception and any(t.startswith("Bei **40** Punktwolken") for t in _texts(at))


def test_playground_branches():
    at = _app()
    assert any(t.startswith("f(B) = 0, f(A) = 0. Wählen Sie eine Leitung e") for t in _texts(at))
    at.multiselect(key=f"play_b_{PLAY}").set_value([0, 1]).run()
    at.selectbox(key=f"play_e_{PLAY}").set_value(2).run()
    assert not at.exception and any("nimmt mit der Menge **ab**" in t for t in _texts(at))


def test_every_constraint_and_reach_runs_without_exception_and_has_a_verdict():
    at = _app()
    for cons in C.CONSTRAINTS:
        for reach in (C.REACH_MIN, C.REACH_MAX):
            at.sidebar.selectbox(key="cons_select").set_value(cons).run()
            at.sidebar.slider(key="reach_slider").set_value(reach).run()
            assert not at.exception, (cons, reach, [str(e) for e in at.exception])
            texts = _texts(at)
            assert any("Greedy wählt" in t or "Greedy findet" in t or "deckt" in t for t in texts) and any("Nach dem Lauf gilt" in t for t in texts), (cons, reach)


def test_permalink_loads_valid_values_and_ignores_invalid_choices():
    at = _app(dict(n="8", seed="3", reach="16", cons="wald", k="2"))
    assert at.sidebar.slider(key="n_slider").value == 8 and at.sidebar.number_input(key="seed_input").value == 3
    assert at.sidebar.slider(key="reach_slider").value == 16 and at.sidebar.selectbox(key="cons_select").value == "wald" and at.sidebar.slider(key="k_slider").value == 2
    bad = _app(dict(n="99", seed="-4", reach="99", cons="nichts", k="99"))
    assert bad.sidebar.slider(key="n_slider").value == C.N_MAX and bad.sidebar.number_input(key="seed_input").value == 0
    assert bad.sidebar.slider(key="reach_slider").value == C.REACH_MAX and bad.sidebar.selectbox(key="cons_select").value == "farbe" and bad.sidebar.slider(key="k_slider").value == C.K_MAX


def test_address_line_mirrors_the_settings():
    at = _app(dict(cons="card"))
    assert str(at.query_params["cons"]) in ("card", "['card']")


def test_pdf_button_makes_a_download():
    at = _app()
    at.button(key="pdf_make").click().run()
    assert not at.exception and "pdf_made" in at.session_state and at.session_state["pdf_made"][1][:4] == b"%PDF"


def test_pdf_builds_for_every_constraint():
    for cons in C.CONSTRAINTS:
        assert build_pdf(ev.Settings(n=6, seed=2, reach=12, cons=cons, k=3))[:4] == b"%PDF", cons


def test_extreme_plan_sizes_do_not_raise():
    for n in (C.N_MIN, C.N_MAX):
        for cons in C.CONSTRAINTS:
            at = _app(dict(n=str(n), cons=cons))
            assert not at.exception, (n, cons)
