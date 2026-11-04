"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12): kleinste Fälle, Gleichstände, Reglergrenzen, Spielwiese, Bonus 0 und Maximum."""

import numpy as np
import pytest

import smg_algorithm as A
import smg_constants as C
import smg_evaluation as ev


def test_one_element_and_empty_ground_set():
    f = A.cover_table([0b101])
    ok = np.ones(2, dtype=bool)
    steps = A.greedy_run(f, ok, 1)
    assert [(s["e"], s["gain"], s["mask"]) for s in steps] == [(0, 2.0, 1)] and A.best_set(f, ok) == (2.0, 1)
    f0 = A.cover_table([])
    assert f0.tolist() == [0] and A.greedy_run(f0, np.ones(1, dtype=bool), 0) == [] and A.violations(f0, 0) == {"diminishing": 0, "monotone": 0}


def test_ties_are_broken_by_the_smaller_index():
    f = A.cover_table([0b0011, 0b1100, 0b0011])                         # a und c decken dasselbe, b etwas anderes: alle drei Zuwächse 2
    steps = A.greedy_run(f, A.constraint_table("card", 3, 3, [], 3, 0), 3)
    assert [s["e"] for s in steps] == [0, 1]                            # c bringt nach a nichts mehr


def test_k_equal_one_and_k_larger_than_the_ground_set():
    s1 = ev.Settings(7, 25, 12, "card", 1)
    v1 = ev.run_view(s1)
    assert len(v1["steps"]) == 1 and v1["greedy"] == v1["opt"] and v1["guarantee"] == 1.0
    s6 = ev.Settings(6, 4, 12, "card", 6)
    v6 = ev.run_view(s6)
    assert v6["greedy"] <= v6["opt"] and v6["feasible_count"] == sum(1 for m in range(1 << 10) if bin(m).count("1") <= 6)


def test_one_color_allows_only_one_edge_and_greedy_picks_the_best_single_edge():
    s = ev.Settings(7, 25, 12, "farbe", 1)
    v = ev.run_view(s)
    ins = ev.instance(s)
    assert len(v["steps"]) == 1 and v["greedy"] == max(bin(m).count("1") for m in ins["masks"]) == v["opt"]


def test_every_regler_corner_gives_consistent_numbers():
    for n in (C.N_MIN, C.N_MAX):
        for reach in (C.REACH_MIN, C.REACH_MAX):
            for cons in C.CONSTRAINTS:
                for k in (C.K_MIN, C.K_MAX):
                    s = ev.Settings(n, 0, reach, cons, k)
                    v = ev.run_view(s)
                    assert 0 <= v["greedy"] <= v["opt"] <= v["reachable"] and v["bound"]["bound"] >= v["opt"] - 1e-9, (n, reach, cons, k)
                    assert ev.verdict_run(s, v)[0] != "error"


def test_zero_reach_cannot_happen_but_tiny_reach_may_cover_nothing():
    f = A.cover_table(A.cover_masks([(0.0, 0.0), (1.0, 0.0)], [(0, 1)], [(0.5, 0.9)], 0.05))
    assert f.tolist() == [0, 0] and A.greedy_run(f, np.ones(2, dtype=bool), 1) == []


def test_run_view_with_nothing_to_cover_has_no_steps_and_valid_verdicts():
    s = ev.Settings(6, 0, 8, "card", 3)
    v = ev.run_view(s)
    kind, text = ev.verdict_run(s, v)
    assert kind in ("success", "info")
    if not v["steps"]:
        assert v["greedy"] == 0.0 and v["opt"] == 0.0


def test_synergy_bonus_zero_and_maximum():
    s = ev.Settings(7, 25, 12, "card", 3)
    assert ev.synergy_view(s, 0)["greedy"] == ev.run_view(s)["greedy"] and ev.synergy_view(s, 0)["opt"] == ev.run_view(s)["opt"]
    big = ev.synergy_view(s, C.SYNERGY_MAX)
    assert big["viol"]["diminishing"] > 0 and big["greedy"] <= big["opt"]


def test_play_view_clamps_a_to_b_and_rejects_e_inside_b():
    s = ev.Settings()
    assert ev.play_view(s, (), (), 0)["valid"] and ev.play_view(s, (0,), (), 0)["valid"] is False
    pv = ev.play_view(s, (0, 1), (1, 7), 2)                           # 7 liegt nicht in B und wird ignoriert
    assert pv["fa"] == ev.play_view(s, (0, 1), (1,), 2)["fa"]


def test_tight_family_bounds_and_half_family_extremes():
    with pytest.raises(ZeroDivisionError):
        A.tight_family(0)
    assert ev.tight_view(C.TIGHT_K_MAX)["ratio"] == ev.tight_view(C.TIGHT_K_MAX)["guarantee"]
    for eps in C.EPS_CHOICES:
        assert 0.5 < float(ev.half_view(eps)["ratio"]) < 0.61


def test_dpp_extremes():
    for k in (C.DPP_K_MIN, C.DPP_K_MAX):
        for quota in (1, 5):
            v = ev.dpp_view(0, k, 0.1, quota)
            assert v["greedy_value"] <= v["opt_value"] + 1e-9 and v["quota_greedy_value"] <= v["quota_opt_value"] + 1e-9
            assert all(bin(m).count("1") <= k for name, m in v["sets"].items() if "Quote" not in name)        # die Quote begrenzt je Seite, nicht gesamt
            assert all(bin(m).count("1") <= 2 * quota for name, m in v["sets"].items() if "Quote" in name)
