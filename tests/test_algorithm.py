"""Kern: Abdeckung, Nebenbedingungen, Greedy, Optimum, Schranke, Zuwachs-Prüfung, scharfe Familien, Log-Determinante; jeweils an Handbeispielen (conftest.py)."""

from fractions import Fraction

import numpy as np
import pytest

import smg_algorithm as A


def test_cover_table_values_by_hand(hand):
    masks, f, ok = hand
    assert [int(f[m]) for m in range(8)] == [0, 4, 3, 5, 3, 5, 6, 6]       # ∅, a, b, ab, c, ac, bc, abc


def test_greedy_optimum_and_ratio_by_hand(hand):
    masks, f, ok = hand
    steps = A.greedy_run(f, ok, 3)
    assert [(s["e"], int(s["gain"]), int(s["value"]), s["mask"]) for s in steps] == [(0, 4, 4, 0b001), (1, 1, 5, 0b011)]
    opt, mask = A.best_set(f, ok)
    assert (opt, mask) == (6.0, 0b110)
    assert 5 / 6 >= A.guarantee("card", 2) == 0.75


def test_posteriori_bound_by_hand(hand):
    masks, f, ok = hand
    b = A.bound_posteriori(f, ok, 3, 0b011)
    assert b["bound"] == 6.0 and b["gains"] == [0.0, 0.0, 1.0] and b["set"] == 0b100           # c bringt Zuwachs 1: f(S) + 1 = 6 = OPT
    b0 = A.bound_posteriori(f, ok, 3, 0)
    assert b0["bound"] == 7.0                                                                  # aus ∅: Zuwächse 4, 3, 3; die zwei größten (höchstens 2 Leitungen): 4 + 3 = 7


def test_diminishing_returns_by_hand(hand):
    masks, f, ok = hand
    assert int(f[0b010]) - int(f[0]) == 3 and int(f[0b011]) - int(f[0b001]) == 1             # Zuwachs von b zu ∅ gegen zu {a}
    assert A.violations(f, 3) == {"diminishing": 0, "monotone": 0}


def test_synergy_breaks_diminishing_returns():
    f = A.cover_table([0b001, 0b010, 0b100]) + 5 * ((np.arange(8) & 3) == 3)                 # drei einzelne Haushalte plus Bonus für das Paar a, b
    v = A.violations(f, 3)
    assert v["monotone"] == 0 and v["diminishing"] > 0                                       # Δ(b | {a}) = 6 > Δ(b | ∅) = 1


def test_constraints():
    assert A.constraint_table("card", 3, 3, [], 1, 0).tolist() == [True, True, True, False, True, False, False, False]
    tri = [(0, 1), (1, 2), (0, 2)]
    wald = A.constraint_table("wald", 3, 3, tri, 0, 0)
    assert wald.tolist() == [True, True, True, True, True, True, True, False]                  # nur das Dreieck als Ganzes ist ein Kreis
    one = A.constraint_table("farbe", 3, 3, tri, 1, 0)
    assert one.tolist() == [True, True, True, False, True, False, False, False]               # eine Farbe: höchstens eine Leitung
    with pytest.raises(ValueError):
        A.constraint_table("xyz", 3, 3, tri, 1, 0)


def test_guarantee_values():
    assert [round(A.guarantee("card", k), 4) for k in range(1, 7)] == [1.0, 0.75, 0.7037, 0.6836, 0.6723, 0.6651]
    assert A.guarantee("farbe", 3) == A.guarantee("wald", 0) == 0.5


def test_segment_distance_cases():
    assert A.seg_dist((0.5, 1.0), (0.0, 0.0), (1.0, 0.0)) == pytest.approx(1.0)               # Fußpunkt innerhalb
    assert A.seg_dist((2.0, 0.0), (0.0, 0.0), (1.0, 0.0)) == pytest.approx(1.0)               # jenseits des Endpunkts
    assert A.seg_dist((0.3, 0.4), (0.0, 0.0), (0.0, 0.0)) == pytest.approx(0.5)               # entartete Strecke


def test_tight_family_k2_and_k1():
    t = A.tight_family(2)
    assert (t["greedy"], t["opt"], t["picked"], t["gains"], t["ratio"], t["guarantee"]) == (6, 8, [0, 1], [4, 2], Fraction(3, 4), Fraction(3, 4))
    t1 = A.tight_family(1)
    assert (t1["greedy"], t1["opt"], t1["ratio"]) == (1, 1, 1)


def test_half_family_by_hand():
    h = A.half_family(Fraction(1, 2))
    assert (h["greedy"], h["opt"], h["greedy_value"], h["opt_value"], h["ratio"]) == (["a"], ["b", "c"], Fraction(3, 2), Fraction(5, 2), Fraction(3, 5))
    assert A.half_family(Fraction(1, 100))["ratio"] == Fraction(101, 201)                  # (1 + ε) / (2 + ε) für ε = 1/100


def test_logdet_by_hand():
    L = np.array([[2.0, 1.0], [1.0, 2.0]])
    v = A.logdet_table(L)
    assert v[0] == 0 and v[1] == pytest.approx(np.log(3)) and v[2] == pytest.approx(np.log(3)) and v[3] == pytest.approx(np.log(8))
    assert v[3] - v[1] == pytest.approx(np.log(8 / 3))
    assert v[3] - v[1] < v[2] - v[0]                                                       # der Zuwachs nimmt ab
    assert A.violations(v, 2) == {"diminishing": 0, "monotone": 0}


def test_logdet_without_shift_is_not_monotone():
    L = 0.5 * np.eye(2)
    v = A.logdet_table(L, shift=0.0)                                                       # log det(L_S) = |S| · log 0,5 < 0
    assert A.violations(v, 2)["monotone"] > 0 and A.violations(v, 2)["diminishing"] == 0


def test_min_distance_and_points_are_deterministic():
    assert A.min_distance([(0, 0), (3, 4), (6, 8)], 0b111) == pytest.approx(5.0) and A.min_distance([(0, 0), (1, 1)], 0b01) != A.min_distance([(0, 0), (1, 1)], 0b01)   # NaN bei einem Punkt
    assert A.dpp_points(4) == A.dpp_points(4) and A.dpp_points(4) != A.dpp_points(5)


def test_greedy_with_no_positive_gain_returns_no_steps():
    f = np.zeros(8)
    assert A.greedy_run(f, np.ones(8, dtype=bool), 3) == []
    assert A.best_set(f, np.ones(8, dtype=bool)) == (0.0, 0)
