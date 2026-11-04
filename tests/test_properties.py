"""Eigenschaftstests (Schicht „Eigenschaften“): Invarianten auf Zufallsinstanzen und Plänen mit festem Seed."""

import random

import numpy as np
import pytest

import smg_algorithm as A
import smg_evaluation as ev

SEED = 20261120
PLANS = [(n, seed) for n in (6, 7, 8) for seed in (0, 5, 12, 25)]


def _random_cover(rng, n=8, households=30):
    masks = [sum(1 << h for h in range(households) if rng.random() < 0.2) for _ in range(n)]
    return masks, A.cover_table(masks)


def test_cover_is_monotone_and_submodular_for_any_sets():
    rng = random.Random(SEED)
    for _ in range(15):
        masks, f = _random_cover(rng, 7)
        assert A.violations(f, 7) == {"diminishing": 0, "monotone": 0}


def test_submodular_inequality_for_unions_and_intersections():
    rng = random.Random(SEED + 1)
    masks, f = _random_cover(rng, 8)
    for _ in range(300):
        s, t = rng.randrange(256), rng.randrange(256)
        assert f[s | t] + f[s & t] <= f[s] + f[t]


def test_greedy_reaches_the_cardinality_guarantee_on_plans():
    for n, seed in PLANS:
        for k in (2, 3, 4, 5, 6):
            s = ev.Settings(n, seed, 12, "card", k)
            v = ev.run_view(s)
            assert v["greedy"] >= v["guarantee"] * v["opt"] - 1e-9 and v["greedy"] <= v["opt"], (n, seed, k)


def test_greedy_reaches_one_half_under_matroid_constraints_on_plans():
    for n, seed in PLANS:
        for cons, k in (("farbe", 3), ("farbe", 4), ("farbe", 6), ("wald", 0)):
            v = ev.run_view(ev.Settings(n, seed, 12, cons, k))
            assert v["greedy"] >= 0.5 * v["opt"] - 1e-9, (n, seed, cons, k)


def test_greedy_gains_never_increase_and_values_sum_up():
    for n, seed in PLANS:
        for cons, k in (("card", 4), ("farbe", 4), ("wald", 0)):
            v = ev.run_view(ev.Settings(n, seed, 12, cons, k))
            gains = [st["gain"] for st in v["steps"]]
            assert all(a >= b for a, b in zip(gains, gains[1:])), (n, seed, cons)
            assert sum(gains) == v["greedy"] and all(g > 0 for g in gains)


def test_the_posteriori_bound_is_valid_and_at_least_the_greedy_value():
    for n, seed in PLANS:
        for cons, k in (("card", 3), ("farbe", 4), ("wald", 0)):
            v = ev.run_view(ev.Settings(n, seed, 12, cons, k))
            assert v["opt"] - 1e-9 <= v["bound"]["bound"] and v["bound"]["bound"] >= v["greedy"] - 1e-9


def test_optimum_does_not_change_when_elements_are_renamed():
    rng = random.Random(SEED + 2)
    for _ in range(10):
        masks, f = _random_cover(rng, 7)
        perm = list(range(7))
        rng.shuffle(perm)
        moved = [masks[perm[e]] for e in range(7)]
        f2 = A.cover_table(moved)
        ok = A.constraint_table("card", 7, 4, [], 3, 0)
        assert A.best_set(f, ok)[0] == A.best_set(f2, ok)[0]


def test_more_households_never_lower_the_value_of_a_fixed_set():
    rng = random.Random(SEED + 3)
    masks, f = _random_cover(rng, 7, 20)
    extra = [m | (1 << 20 if rng.random() < 0.4 else 0) for m in masks]
    f2 = A.cover_table(extra)
    assert np.all(f2 >= f)


def test_a_larger_reach_never_lowers_the_value_of_a_fixed_set():
    s_small, s_big = ev.Settings(7, 25, 8, "card", 3), ev.Settings(7, 25, 20, "card", 3)
    assert np.all(ev.instance(s_big)["f"] >= ev.instance(s_small)["f"])


def test_modular_functions_are_greedy_optimal_under_the_color_rule_on_plans():
    for n, seed in PLANS[:6]:
        s = ev.Settings(n, seed, 12, "farbe", 4)
        ins = ev.instance(s)
        m = ins["inst"].m
        w = [(e * 7 + seed) % 9 + 1 for e in range(m)]
        f = np.array([sum(w[e] for e in range(m) if mask >> e & 1) for mask in range(1 << m)], dtype=float)
        ok = ev.run_view(s)["ok"]
        steps = A.greedy_run(f, ok, m)
        assert steps[-1]["value"] == A.best_set(f, ok)[0], (n, seed)


def test_synergy_makes_the_function_not_submodular_and_bonus_zero_restores_it():
    s = ev.Settings(7, 25, 12, "card", 3)
    assert ev.synergy_view(s, 0)["viol"] == {"diminishing": 0, "monotone": 0}
    assert ev.synergy_view(s, 6)["viol"]["diminishing"] > 0 and ev.synergy_view(s, 6)["viol"]["monotone"] == 0


def test_dpp_greedy_meets_the_guarantee_for_many_point_clouds():
    for seed in range(8):
        v = ev.dpp_view(seed, 4, 0.2, 2)
        assert v["greedy_value"] >= A.guarantee("card", 4) * v["opt_value"] - 1e-9
        assert v["quota_greedy_value"] >= 0.5 * v["quota_opt_value"] - 1e-9
