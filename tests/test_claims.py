"""Jede Zahl der README („Befunde“) wird hier mit den Funktionen der App nachgerechnet (DEMO-PLAYBOOK §4)."""

import random
from fractions import Fraction
from pathlib import Path

import numpy as np

import smg_algorithm as A
import smg_constants as C
import smg_evaluation as ev

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")

EXAMPLES = {   # Zeile der README -> (Preset, Leitungen, in Reichweite, Greedy, Optimum, Schranke, Zuwächse)
    "Standardfall (Plan 7/25, 4 Farben)": ("Standardfall (Voreinstellung)", 12, 22, 14, 20, 20, (8, 4, 2)),
    "Kardinalität (Plan 8/25, höchstens 3)": ("Kardinalität", 14, 23, 17, 19, 22, (9, 4, 4)),
    "Wald (Plan 7/25)": ("Wald", 12, 22, 21, 22, 22, (8, 6, 4, 2, 1)),
    "Große Reichweite (Plan 7/25, r = 0,20, 5 Farben)": ("Große Reichweite", 12, 31, 28, 30, 30, (15, 6, 6, 1)),
    "Kleiner Plan (Plan 6/4, 4 Farben)": ("Kleiner Plan", 10, 17, 12, 17, 17, (8, 3, 1)),
}


def test_the_example_table():
    for name, (preset, m, reachable, greedy, opt, bound, gains) in EXAMPLES.items():
        s = ev.Settings(**C.PRESETS[preset])
        v = ev.run_view(s)
        assert (ev.instance(s)["inst"].m, v["reachable"], v["greedy"], v["opt"], v["bound"]["bound"], tuple(int(st["gain"]) for st in v["steps"])) == (m, reachable, greedy, opt, bound, gains), name
        row = f"| {name} | {m} | {reachable} | {greedy} | {opt} | {bound} | {', '.join(str(g) for g in gains)} |"
        assert row in README, row


def test_submodularity_and_monotonicity_counts():
    counts = dict(mono0=0, sub0=0, mono1=0, sub1=0, cov=0, syn=0)
    for i in range(30):
        x = np.random.default_rng(20261121 + i).normal(size=(7, 7))
        L = x @ x.T
        v0, v1 = A.violations(A.logdet_table(L, 0.0), 7), A.violations(A.logdet_table(L, 1.0), 7)
        counts["mono0"] += v0["monotone"] == 0
        counts["sub0"] += v0["diminishing"] == 0
        counts["mono1"] += v1["monotone"] == 0
        counts["sub1"] += v1["diminishing"] == 0
        r = random.Random(20261121 + i)
        f = A.cover_table([sum(1 << h for h in range(20) if r.random() < 0.25) for _ in range(7)])
        vc = A.violations(f, 7)
        counts["cov"] += vc["diminishing"] == 0 and vc["monotone"] == 0
        counts["syn"] += A.violations(f + 8 * ((np.arange(128) & 3) == 3), 7)["diminishing"] > 0
    assert counts == dict(mono0=1, sub0=30, mono1=30, sub1=30, cov=30, syn=30)
    for text in ("monoton und submodular bei **30 von 30**", "**nicht** submodular bei **30 von 30**", "log det(I + L): monoton und submodular **30 von 30**", "submodular **30 von 30**, aber nur **1 von 30** monoton"):
        assert text in README, text


def test_cardinality_series():
    rows = ev.card_series(12)
    assert [(r["k"], round(r["median"], 3), round(r["min"], 3), r["optimal"], r["below"]) for r in rows] == [(2, 1.0, 0.833, 83, 0), (3, 1.0, 0.85, 79, 0), (4, 1.0, 0.864, 83, 0), (5, 1.0, 0.913, 92, 0), (6, 1.0, 0.957, 97, 0)]
    assert [f"{ev.prozent(r['guarantee'])}" for r in rows] == ["75,0", "70,4", "68,4", "67,2", "66,5"]
    for text in ("Minimum **0,833, 0,850, 0,864, 0,913, 0,957**", "bei **83, 79, 83, 92, 97** von 100", "(75,0 %, 70,4 %, 68,4 %, 67,2 %, 66,5 %) bei **keinem** der 500 Läufe"):
        assert text in README, text


def test_tight_and_half_families():
    t = [ev.tight_view(k) for k in range(2, 6)]
    assert [(x["greedy"], x["opt"]) for x in t] == [(6, 8), (57, 81), (700, 1024), (10505, 15625)]
    assert [x["ratio"] for x in t] == [Fraction(3, 4), Fraction(19, 27), Fraction(175, 256), Fraction(2101, 3125)] and all(x["ratio"] == x["guarantee"] for x in t)
    assert [round(float(ev.half_view(e)["ratio"]), 3) for e in C.EPS_CHOICES] == [0.6, 0.556, 0.524, 0.512, 0.502]
    for text in ("**6 von 8** (k = 2), **57 von 81** (3), **700 von 1 024** (4), **10 505 von 15 625** (5)", "genau 3/4, 19/27, 175/256, 2101/3125", "**0,600, 0,556, 0,524, 0,512, 0,502** für ε = 0,5, 0,25, 0,1, 0,05, 0,01"):
        assert text in README, text


def test_matroid_series():
    rows = ev.matroid_series(12)
    assert [(r["label"], round(r["min"], 3), r["optimal"], r["below_half"]) for r in rows] == [("Farben (4 Farben)", 0.714, 51, 0), ("Farben (6 Farben)", 0.682, 66, 0), ("Wald", 0.952, 96, 0)]
    for text in ("Farben (4 Farben): Minimum **0,714**, Greedy optimal bei **51**; 6 Farben: Minimum **0,682**, optimal bei **66**; Wald: Minimum **0,952**, optimal bei **96**; unter 1/2 bei **keinem**",):
        assert text in README, text


def test_bound_series():
    rows = ev.bound_series(12)
    assert [r["valid"] for r in rows] == [100, 100, 100, 100]
    assert [round(100 * r["gap_mean"], 1) for r in rows] == [17.2, 0.9, 10.8, 0.1] and [round(100 * r["gap_max"], 1) for r in rows] == [53.3, 23.8, 35.7, 4.5]
    assert [round(r["share_median"], 3) for r in rows] == [0.846, 1.0, 0.865, 1.0] and [round(r["share_min"], 3) for r in rows] == [0.586, 0.808, 0.667, 0.913]
    for text in ("**17,2 %** (Kardinalität 3), **0,9 %** (5), **10,8 %** (Farben), **0,1 %** (Wald), im Maximum 53,3 %, 23,8 %, 35,7 %, 4,5 %", "im Median 0,846, 1,000, 0,865, 1,000, im Minimum **0,586**, 0,808, 0,667, 0,913"):
        assert text in README, text


def test_synergy():
    card = ev.synergy_series(12, "card", 3, 8)
    assert (round(card["median"], 3), round(card["min"], 3), card["below"], card["optimal"]) == (0.883, 0.562, 12, 39)
    farbe = ev.synergy_series(12, "farbe", 4, 8)
    assert (round(farbe["min"], 3), farbe["below"], farbe["optimal"]) == (0.5, 0, 34)
    sv = ev.synergy_view(ev.Settings(), 8)
    assert (sv["viol"]["diminishing"], sv["viol_plain"]["diminishing"]) == (2048, 0)
    for text in ("Verhältnis Median **0,883**, Minimum **0,562**, **12 von 100** unter der Garantie (70,4 %), Greedy optimal bei 39", "Farben (4): Minimum 0,500, unter der Garantie (50,0 %) bei **0**, optimal bei 34", "2 048 Verletzungen der Zuwachs-Abnahme gegen 0 ohne Bonus"):
        assert text in README, text


def test_dpp():
    v = ev.dpp_view(C.DPP_SEED_DEFAULT, 4, 0.2, 2)
    assert v["greedy_value"] == v["opt_value"]
    md = {name: A.min_distance(v["pts"], mask) for name, mask in v["sets"].items()}
    assert [round(md[n], 3) for n in ("Log-Det-Greedy", "nur Qualität", "Zufall")] == [0.343, 0.089, 0.186]
    r = ev.dpp_series(4, 0.2)
    assert r["count"] == 40 and round(r["median_ratio"], 3) == 1.0 and r["below"] == 0
    assert [round(r["dist"][n], 3) for n in ("Log-Det-Greedy", "nur Qualität", "Zufall")] == [0.277, 0.227, 0.212]
    pairs = []
    for seed in range(C.DPP_SERIES):
        w = ev.dpp_view(seed, 4, 0.2, 2)
        g, q = w["sets"]["Log-Det-Greedy"], w["sets"]["nur Qualität"]
        diff = A.min_distance(w["pts"], g) - A.min_distance(w["pts"], q)
        pairs.append((g == q, (diff > 1e-12) - (diff < -1e-12)))
    assert [pairs.count((True, 0)), pairs.count((False, 0)), pairs.count((False, 1)), sum(1 for _, s in pairs if s < 0)] == [23, 2, 15, 0]
    assert "in 25 gleich groß (23-mal dieselbe Auswahl, 2-mal eine andere), nie kleiner" in README
    for text in ("**0,343** (Log-Det-Greedy), **0,089** (nur Qualität), **0,186** (Zufall)", "im Median **100,0 %**, Garantie (68,4 %) nie unterschritten", "im Median **0,277** gegen 0,227 (nur Qualität) und 0,212 (Zufall)"):
        assert text in README, text


def test_gains_never_increase_statement_matches_the_property_test():
    assert "(getestet auf 12 Plänen und je drei Nebenbedingungen)" in README


def test_the_hand_example_in_the_readme():
    masks = [0b001111, 0b010011, 0b101100]
    f = A.cover_table(masks)
    ok = A.constraint_table("card", 3, 3, [], 2, 0)
    steps = A.greedy_run(f, ok, 3)
    assert [int(s["value"]) for s in steps] == [4, 5] and A.best_set(f, ok)[0] == 6 and A.bound_posteriori(f, ok, 3, steps[-1]["mask"])["bound"] == 6
    assert "Greedy nimmt a (4) und b (Zuwachs 1) = 5, das Optimum b + c = 6; Verhältnis 5/6 ≥ 3/4; Schranke f(S) + 1 = 6" in README
