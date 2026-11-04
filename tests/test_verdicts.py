"""Verdikte (reine Funktionen in smg_evaluation.py) an festen Eingaben: jeder Zweig, jede Zahl im Text (DEMO-PLAYBOOK §4). Alles ist deterministisch (keine Löser)."""

from fractions import Fraction

import smg_constants as C
import smg_evaluation as ev

DEFAULT = ev.Settings()
CARD = ev.Settings(8, 25, 12, "card", 3)


def test_run_verdict_with_a_gap_names_the_choice_the_optimum_and_the_guarantee():
    v = ev.run_view(DEFAULT)
    kind, text = ev.verdict_run(DEFAULT, v)
    assert kind == "info" and text == (
        "Greedy wählt **3 Leitungen** (B–G, E–G, F–G) und deckt **14** von 40 Haushalten ab; das Optimum aus allen 108 zulässigen Mengen ist **20**. "
        "Greedy erreicht **70,0 %** des Optimums; die Garantie verlangt mindestens 1/2 = 50,0 % (Matroidschranke).")


def test_run_verdict_when_greedy_finds_the_optimum_and_the_error_branches():
    s = ev.Settings(7, 8, 12, "wald", 3)
    v = ev.run_view(ev.Settings(7, 8, 12, "card", 3))
    kind, text = ev.verdict_run(ev.Settings(7, 8, 12, "card", 3), v)
    assert kind == "success" and "Greedy findet hier das **Optimum**" in text and "1 − (1 − 1/3)^3 = 70,4 %" in text
    assert ev.verdict_run(s, ev.run_view(s))[0] in ("success", "info")
    d = ev.run_view(DEFAULT)
    assert ev.verdict_run(DEFAULT, {**d, "greedy": d["opt"] + 1})[0] == "error"
    assert ev.verdict_run(DEFAULT, {**d, "greedy": 5.0})[0] == "error"                       # unter der Garantie


def test_guarantee_text_for_card_and_matroid():
    assert ev.guarantee_text(CARD) == "1 − (1 − 1/3)^3 = 70,4 %" and ev.guarantee_text(DEFAULT) == "1/2 = 50,0 % (Matroidschranke)"


def test_round_text_rows_and_household_rounds():
    v = ev.run_view(DEFAULT)
    assert ev.round_text(DEFAULT, v, 2) == ("info", "Runde 3: Greedy nimmt **E–G**; sie deckt **2** weitere Haushalte ab, zusammen sind es **14** (vorher 12).")
    rows = ev.round_rows(DEFAULT, v, 2)
    assert [(r["Runde"], r["Leitung"], r["neu abgedeckt (Zuwachs)"], r["insgesamt"]) for r in rows] == [(1, "B–G", 8, 8), (2, "F–G", 4, 12), (3, "E–G", 2, 14)]
    first = ev.household_rounds(DEFAULT, v, 2)
    assert sum(1 for x in first if x >= 0) == 14 and sum(1 for x in first if x == 0) == 8
    assert sum(1 for x in ev.household_rounds(DEFAULT, v, 0) if x >= 0) == 8


def test_bound_verdict_and_the_error_branch():
    v = ev.run_view(DEFAULT)
    kind, text = ev.verdict_bound(DEFAULT, v)
    assert kind == "info" and "= **14** + **6** = **20**" in text and "Das Optimum ist 20: die Schranke liegt 0,0 % darüber" in text and "**mindestens 70,0 %**" in text
    assert ev.verdict_bound(DEFAULT, {**v, "bound": {**v["bound"], "bound": 19.0}})[0] == "error"
    kind, text = ev.verdict_bound(CARD, ev.run_view(CARD))
    assert "= **17** + **5** = **22**" in text and "die Schranke liegt 15,8 % darüber" in text


def test_card_series_verdict_table_and_error():
    rows = tuple({"k": k, "guarantee": g, "median": 1.0, "min": mn, "optimal": o, "below": 0, "plans": 100}
                 for k, g, mn, o in ((2, 0.75, 0.833, 83), (3, 0.7037, 0.85, 79)))
    kind, text = ev.verdict_card(rows)
    assert kind == "success" and text.startswith("Bei **200** Läufen (Pläne mit 8 Standorten, k = 2 bis 3) liegt Greedy **nie** unter der Garantie") and "**0,833** (k = 2, Garantie 75,0 %)" in text
    assert ev.card_table(rows)[0] == {"k": 2, "Garantie": "75,0 %", "Median": "1,000", "Minimum": "0,833", "Greedy optimal bei": "83 von 100", "unter der Garantie bei": 0}
    assert ev.verdict_card((dict(rows[0], below=1), rows[1]))[0] == "error"


def test_tight_verdict_and_rows():
    kind, text = ev.verdict_tight(3)
    assert kind == "success" and "Greedy deckt **57** von **81** Haushalten ab, das sind genau **70,37 %**, also **19/27** = 1 − (1 − 1/3)^3" in text
    rows = ev.tight_rows(3)
    assert [r["Anteil"] for r in rows] == ["1", "3/4", "19/27"] and rows[1]["Greedy"] == "6" and rows[1]["Optimum"] == "8"


def test_matroid_verdicts_and_the_half_family():
    rows = (dict(label="Farben (4 Farben)", median=1.0, min=0.714, optimal=51, below_half=0, plans=100), dict(label="Farben (6 Farben)", median=1.0, min=0.682, optimal=66, below_half=0, plans=100),
            dict(label="Wald", median=1.0, min=0.952, optimal=96, below_half=0, plans=100))
    kind, text = ev.verdict_matroid(rows)
    assert kind == "info" and "Farben im Minimum **0,714**, Wald **0,952** (Greedy optimal bei 96 von 100)" in text
    assert ev.verdict_matroid((dict(rows[0], below_half=1),) + rows[1:])[0] == "error"
    assert ev.matroid_table(rows)[2]["Greedy optimal bei"] == "96 von 100"
    kind, text = ev.verdict_half(0.1)
    assert kind == "success" and "Mit ε = 0,1: Greedy nimmt **a** (Wert 1,1), das Optimum ist **b, c** (Wert 2,1); Verhältnis **0,524**" in text
    assert ev.half_view(0.5)["ratio"] == Fraction(3, 5)


def test_bound_series_verdict_names_the_instance_where_the_bound_is_worse_than_the_guarantee():
    rows = (dict(label="Kardinalität 3", valid=100, plans=100, gap_mean=0.172, gap_max=0.533, share_median=0.846, share_min=0.586, guarantee=0.7037),
            dict(label="Wald", valid=100, plans=100, gap_mean=0.001, gap_max=0.045, share_median=1.0, share_min=0.913, guarantee=0.5))
    kind, text = ev.verdict_bound_series(rows)
    assert kind == "info" and "bei **allen 200** Läufen gültig" in text and "(0,1 % bis 17,2 % über dem Optimum)" in text and "bei Kardinalität 3 im Minimum 0,586 gegen 0,704" in text
    assert ev.bound_table(rows)[0]["Schranke ≥ Optimum"] == "100 von 100"
    assert ev.verdict_bound_series((dict(rows[0], valid=99),) + rows[1:])[0] == "error"


def test_synergy_verdicts():
    sv = ev.synergy_view(DEFAULT, 8)
    kind, text = ev.verdict_synergy(DEFAULT, sv)
    assert kind == "warning" and "verletzt die Zuwachs-Abnahme **0**-mal; mit Bonus 8 für das Paar der Leitungen 0 und 1 sind es **2 048** (Monotonie: 0 Verletzungen)" in text
    assert "Greedy erreicht **50,0 %** des Optimums (14 von 28)" in text and "wird hier zufällig noch eingehalten" in text
    kind, text = ev.verdict_synergy(CARD, ev.synergy_view(CARD, 8))
    assert "Greedy erreicht **70,8 %** des Optimums (17 von 24)" in text and "wird hier zufällig noch eingehalten" in text
    kind, text = ev.verdict_synergy(DEFAULT, ev.synergy_view(DEFAULT, 0))
    assert kind == "success" and "Ohne Bonus ist die Funktion submodular" in text
    assert ev.verdict_synergy(DEFAULT, {**sv, "viol_plain": {"diminishing": 1, "monotone": 0}})[0] == "error"
    s = {"median": 0.883, "min": 0.5625, "below": 12, "optimal": 39, "plans": 100, "guarantee": 0.7037}
    assert ev.verdict_synergy_series(s, 8)[1] == "Mit Bonus 8 liegt das Verhältnis im Median bei **0,883**, im Minimum bei **0,562**; **12** von 100 Plänen liegen **unter der Garantie** (70,4 %), Greedy ist bei 39 optimal."


def test_play_verdict_all_branches():
    labels = ev.instance(DEFAULT)["labels"]
    assert ev.verdict_play(DEFAULT, ev.play_view(DEFAULT, (), (), None))[0] == "info"
    pv = ev.play_view(DEFAULT, (0, 1), (0,), 2)
    assert pv["valid"] and pv["ga"] >= pv["gb"]
    kind, text = ev.verdict_play(DEFAULT, pv)
    assert kind == "success" and f"Zuwachs von **{labels[2]}** zu A:" in text and "nimmt mit der Menge **ab**" in text
    assert ev.verdict_play(DEFAULT, {**pv, "ga": 0.0, "gb": 3.0})[0] == "error"
    assert not ev.play_view(DEFAULT, (0, 1), (0,), 1)["valid"]                                # e liegt in B
    assert ev.play_view(DEFAULT, (0, 1), (5,), 2)["fa"] == 0.0                                 # A wird auf B eingeschränkt


def test_dpp_verdicts_and_table():
    v = ev.dpp_view(C.DPP_SEED_DEFAULT, 4, 0.2, 2)
    kind, text = ev.verdict_dpp(v)
    assert kind == "success" and "erreicht **100,0 %** des Optimums (Garantie 68,4 %)" in text and "Die Log-Determinante belohnt Unterschiedlichkeit." in text
    assert ev.verdict_dpp({**v, "greedy_value": v["opt_value"] + 1})[0] == "error"
    kind, text = ev.verdict_quota(v)
    assert kind == "info" and text.startswith("Mit höchstens 2 Punkten je Seite") and "wählt Greedy 4 Punkte (2 links, 2 rechts) und erreicht **100,0 %** des Optimums unter der Quote" in text
    assert ev.verdict_quota({**v, "quota_greedy_value": v["quota_opt_value"] + 1})[0] == "error"
    rows = ev.dpp_rows(v)
    assert [r["Auswahl"] for r in rows] == ["Log-Det-Greedy", "Optimum", "nur Qualität", "Zufall", "Greedy mit Quote", "Optimum mit Quote"]
    r = {"count": 40, "median_ratio": 1.0, "min_ratio": 0.997, "below": 0, "guarantee": 0.6836, "dist": {"Log-Det-Greedy": 0.277, "nur Qualität": 0.227, "Zufall": 0.212}}
    kind, text = ev.verdict_dpp_series(r)
    assert kind == "success" and text.startswith("Bei **40** Punktwolken erreicht Greedy im Median **100,0 %**") and "Log-Det-Greedy **0,277**, nur Qualität **0,227**, Zufall **0,212**" in text
    assert ev.verdict_dpp_series({**r, "below": 1})[0] == "error"
