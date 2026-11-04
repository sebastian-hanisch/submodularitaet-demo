"""Orakel (anderer Rechenweg als die Demo): Zuwachs-Abnahme über alle Paare A ⊆ B, Greedy und Optimum mit itertools und Mengenarithmetik, scharfe Familie mit set und Brüchen,
Schranke durch Aufzählung aller zulässigen Mengen, Log-Determinante mit numpy.linalg.det."""

import itertools
import random
from fractions import Fraction

import numpy as np
import pytest

import smg_algorithm as A
import smg_constants as C
import smg_evaluation as ev

SEED = 20261119


def _subsets(n):
    return [frozenset(c) for r in range(n + 1) for c in itertools.combinations(range(n), r)]


def _cover_value(sets, chosen):
    return len(set().union(*[sets[e] for e in chosen])) if chosen else 0


def _global_submodular(f, n):
    """Brute Force über alle A ⊆ B und e ∉ B."""
    subs = _subsets(n)
    for b in subs:
        for e in range(n):
            if e in b:
                continue
            gb = f(b | {e}) - f(b)
            for a in subs:
                if a <= b and f(a | {e}) - f(a) < gb - 1e-9:
                    return False
    return True


def _mask(s):
    return sum(1 << e for e in s)


def test_local_check_agrees_with_the_global_definition_on_random_instances():
    rng = random.Random(SEED)
    for i in range(30):
        n = 5
        sets = [set(h for h in range(10) if rng.random() < 0.3) for _ in range(n)]
        masks = [sum(1 << h for h in s) for s in sets]
        table = A.cover_table(masks)
        bonus = rng.choice([0, 0, 3, 6])
        pair = rng.sample(range(n), 2)
        vals = np.array([int(table[m]) + (bonus if all(m >> p & 1 for p in pair) else 0) for m in range(1 << n)], dtype=float)
        f = lambda s: vals[_mask(s)]
        assert (A.violations(vals, n)["diminishing"] == 0) == _global_submodular(f, n), (i, bonus, pair)


def test_cover_table_against_set_union():
    rng = random.Random(SEED + 1)
    for _ in range(20):
        n = 6
        sets = [set(h for h in range(30) if rng.random() < 0.2) for _ in range(n)]
        table = A.cover_table([sum(1 << h for h in s) for s in sets])
        for chosen in _subsets(n):
            assert int(table[_mask(chosen)]) == _cover_value(sets, chosen)


def _simple_greedy(f, feasible, n):
    cur = frozenset()
    while True:
        best, arg = 0, None
        for e in range(n):
            if e in cur or not feasible(cur | {e}):
                continue
            gain = f(cur | {e}) - f(cur)
            if gain > best:
                best, arg = gain, e
        if arg is None:
            return cur
        cur = cur | {arg}


def test_greedy_optimum_and_bound_against_enumeration_on_plans():
    for n, seed, cons, k in [(6, 4, "farbe", 4), (7, 25, "farbe", 4), (7, 25, "wald", 3), (6, 1, "card", 3), (7, 8, "card", 2)]:
        s = ev.Settings(n, seed, 12, cons, k)
        ins = ev.instance(s)
        m = ins["inst"].m
        ok = A.constraint_table(cons, m, n, ins["edges"], k, seed)
        masks = list(ins["masks"])
        sets = [set(h for h in range(C.HOUSEHOLDS) if mk >> h & 1) for mk in masks]
        feasible = lambda sub: bool(ok[_mask(sub)])
        f = lambda sub: _cover_value(sets, sub)
        simple = _simple_greedy(f, feasible, m)
        v = ev.run_view(s)
        assert v["mask"] == _mask(simple) and v["greedy"] == f(simple), (n, seed, cons)
        opt = max(f(sub) for sub in _subsets(m) if feasible(sub))
        assert v["opt"] == opt
        gains = {e: (f(simple | {e}) - f(simple)) if e not in simple else 0 for e in range(m)}
        bound = f(simple) + max(sum(gains[e] for e in sub) for sub in _subsets(m) if feasible(sub))
        assert v["bound"]["bound"] == bound and bound >= opt


def test_tight_family_against_set_arithmetic_and_fractions():
    for k in (2, 3, 4):
        n = k ** k
        universe = {(i, x) for i in range(k) for x in range(n)}
        remaining = [list(range(n)) for _ in range(k)]
        greedy_sets = []
        for _ in range(k):
            s = set()
            for i in range(k):
                take = len(remaining[i]) // k
                s |= {(i, x) for x in remaining[i][:take]}
                remaining[i] = remaining[i][take:]
            greedy_sets.append(s)
        opt_sets = [{(i, x) for x in range(n)} for i in range(k)]
        sets = greedy_sets + opt_sets
        covered, picked = set(), []
        for _ in range(k):
            gains = [(len(s - covered), -idx) for idx, s in enumerate(sets) if idx not in picked]
            idx = -max(gains)[1]                                                 # größter Zuwachs, bei Gleichstand kleinster Index
            picked.append(idx)
            covered |= sets[idx]
        t = A.tight_family(k)
        assert t["picked"] == picked and t["greedy"] == len(covered) and t["opt"] == len(universe)
        assert Fraction(len(covered), len(universe)) == 1 - (1 - Fraction(1, k)) ** k == t["ratio"], k


def test_logdet_against_numpy_det():
    rng = np.random.default_rng(SEED)
    X = rng.normal(size=(6, 4))
    L = X @ X.T
    vals = A.logdet_table(L)
    for mask in range(1, 1 << 6):
        idx = [e for e in range(6) if mask >> e & 1]
        assert vals[mask] == pytest.approx(np.log(np.linalg.det(np.eye(len(idx)) + L[np.ix_(idx, idx)])))
    chol = np.linalg.cholesky(np.eye(3) + L[:3, :3])
    assert vals[0b111] == pytest.approx(2 * np.sum(np.log(np.diag(chol))))


def test_submodularity_of_logdet_and_non_monotonicity_without_shift_on_random_kernels():
    rng = np.random.default_rng(SEED + 1)
    for _ in range(10):
        X = rng.normal(size=(5, 5))
        L = X @ X.T + 0.01 * np.eye(5)
        for shift in (1.0, 0.0):
            v = A.violations(A.logdet_table(L, shift), 5)
            assert v["diminishing"] == 0
            if shift == 1.0:
                assert v["monotone"] == 0
    assert A.violations(A.logdet_table(0.5 * np.eye(3), 0.0), 3)["monotone"] > 0


def test_greedy_is_optimal_for_a_modular_function_under_a_matroid():
    """Lineare Gewichte (modular) unter einer Matroidschranke: Greedy ist optimal (Stück 5)."""
    rng = random.Random(SEED + 2)
    for _ in range(20):
        n = 6
        w = [rng.randint(1, 9) for _ in range(n)]
        f = np.array([sum(w[e] for e in range(n) if m >> e & 1) for m in range(1 << n)], dtype=float)
        ok = A.constraint_table("farbe", n, 4, [], 3, rng.randint(0, 9))
        steps = A.greedy_run(f, ok, n)
        assert (steps[-1]["value"] if steps else 0.0) == A.best_set(f, ok)[0]
