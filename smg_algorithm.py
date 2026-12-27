"""Kern: Abdeckung auf dem Leitungsnetz (monoton und submodular), Nebenbedingungen (Kardinalität, Farben, Wald), Greedy, Optimum durch Aufzählung, Schranke nach dem Lauf,
Prüfung der Zuwachs-Abnahme, scharfe Familien und die Log-Determinante für den Tab Vielfalt.

Mengen sind Bitmasken; Mengenfunktionen sind Tabellen f[mask] über alle 2^m Mengen, Nebenbedingungen Tabellen ok[mask] wie in den Stücken davor."""

import itertools
import math
import random
from fractions import Fraction

import numpy as np


def popcount(x: int) -> int:
    return bin(x).count("1")


def elements(mask: int, m: int) -> list[int]:
    return [e for e in range(m) if mask >> e & 1]


_PC = None


def pc_table() -> np.ndarray:
    """Elementzahl aller Masken bis 2^16."""
    global _PC
    if _PC is None:
        _PC = np.array([bin(i).count("1") for i in range(1 << 16)], dtype=np.int16)
    return _PC


def partition_table(m: int, classes, caps=None) -> np.ndarray:
    """Partitionsmatroid: je Klasse höchstens caps[klasse] Elemente (Standard 1)."""
    caps = caps or {}
    pc = pc_table()[: 1 << m]
    idx = np.arange(1 << m)
    ok = np.ones(1 << m, dtype=bool)
    for cls in set(classes):
        mask = sum(1 << e for e in range(m) if classes[e] == cls)
        ok &= pc[idx & mask] <= caps.get(cls, 1)
    return ok


def graphic_table(v: int, edges) -> np.ndarray:
    """Graphisches Matroid der Kantenliste auf v Knoten (Schleifen sind nie unabhängig)."""
    m = len(edges)
    ok = np.zeros(1 << m, dtype=bool)
    for mask in range(1 << m):
        parent = list(range(v))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        good = True
        for e in range(m):
            if mask >> e & 1:
                a, b = find(edges[e][0]), find(edges[e][1])
                if a == b:
                    good = False
                    break
                parent[a] = b
        ok[mask] = good
    return ok


# --- Abdeckung auf dem Leitungsnetz --------------------------------------------------------------------------------------------------------------


def seg_dist(p, a, b) -> float:
    """Abstand des Punktes p von der Strecke ab."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def households(n: int, seed: int, count: int) -> list[tuple[float, float]]:
    """Haushalte: zufällig im Einheitsquadrat, deterministisch aus (n, seed)."""
    rng = random.Random(seed * 7919 + n)
    return [(rng.random(), rng.random()) for _ in range(count)]


def cover_masks(points, edges, homes, reach: float) -> list[int]:
    """Je Leitung die Maske der Haushalte, die höchstens `reach` von ihr entfernt sind."""
    return [sum(1 << h for h, p in enumerate(homes) if seg_dist(p, points[u], points[v]) <= reach) for u, v in edges]


_POP8 = np.array([bin(i).count("1") for i in range(256)], dtype=np.int64)


def popcount64(arr: np.ndarray) -> np.ndarray:
    out = np.zeros(len(arr), dtype=np.int64)
    for s in range(0, 64, 8):
        out += _POP8[((arr >> np.uint64(s)) & np.uint64(255)).astype(np.int64)]
    return out


def cover_table(masks) -> np.ndarray:
    """f[S] = Zahl der Haushalte, die von mindestens einer Leitung in S abgedeckt werden, für alle 2^m Mengen S (Abdeckung: monoton und submodular)."""
    m = len(masks)
    cov = np.zeros(1 << m, dtype=np.uint64)
    for e in range(m):
        cov[1 << e: 1 << (e + 1)] = cov[0: 1 << e] | np.uint64(masks[e])
    return popcount64(cov)


def constraint_table(kind: str, m: int, nodes: int, edges, k: int, seed: int) -> np.ndarray:
    """Zulässige Mengen: „card“ höchstens k Leitungen, „farbe“ höchstens eine Leitung je Kabelfarbe (k Farben, zufällig aus dem Seed; Partitionsmatroid), „wald“ ein Wald (graphisches Matroid)."""
    if kind == "card":
        return pc_table()[: 1 << m] <= k
    if kind == "farbe":
        colors = max(1, k)
        rng = random.Random(seed * 31 + 7)
        classes = [rng.randrange(colors) for _ in range(m)]
        return partition_table(m, classes, {c: 1 for c in range(colors)})
    if kind == "wald":
        return graphic_table(nodes, list(edges))
    raise ValueError(f"unbekannte Nebenbedingung: {kind}")


def guarantee(kind: str, k: int) -> float:
    """Garantie von Greedy bei monotoner submodularer Funktion: 1 − (1 − 1/k)^k bei der Kardinalitätsschranke, 1/2 bei einer Matroidschranke."""
    if kind == "card":
        return 1.0 - (1.0 - 1.0 / max(1, k)) ** max(1, k)
    return 0.5


def greedy_run(f, ok, m: int) -> list[dict]:
    """Greedy: in jeder Runde die zulässige Leitung mit dem größten Zuwachs (Gleichstand: kleinere Nummer), solange der Zuwachs positiv ist.
    Rückgabe: Runden [{"e", "gain", "value", "mask"}] mit dem Wert und der Menge NACH der Runde."""
    cur, steps = 0, []
    while True:
        best, arg = 1e-12, None
        for e in range(m):
            if cur >> e & 1 or not ok[cur | 1 << e]:
                continue
            gain = float(f[cur | 1 << e]) - float(f[cur])
            if gain > best:
                best, arg = gain, e
        if arg is None:
            return steps
        cur |= 1 << arg
        steps.append({"e": arg, "gain": best, "value": float(f[cur]), "mask": cur})


def best_set(f, ok) -> tuple[float, int]:
    """Größter Wert über alle zulässigen Mengen und die kleinste Maske, die ihn annimmt."""
    vals = np.where(ok, f, -np.inf)
    mask = int(np.argmax(vals))
    return float(vals[mask]), mask


def bound_posteriori(f, ok, m: int, s: int) -> dict:
    """Schranke nach dem Lauf: OPT ≤ f(S) + (größtes Gewicht einer zulässigen Menge, wenn jedes Element mit seinem Zuwachs zu S gewichtet wird).
    Herleitung: f(OPT) ≤ f(S ∪ OPT) ≤ f(S) + Σ_{e ∈ OPT ∖ S} Δ(e | S). Das größte Gewicht liefert Greedy über der Matroidschranke (Stück 5).
    Rückgabe: {"bound", "gains", "set"} (set: die gewählte Menge der Gewichtsschranke)."""
    gains = [0.0 if s >> e & 1 else float(f[s | 1 << e]) - float(f[s]) for e in range(m)]
    best, cur = 0.0, 0
    for e in sorted(range(m), key=lambda e: (-gains[e], e)):
        if gains[e] > 1e-12 and ok[cur | 1 << e]:
            cur |= 1 << e
            best += gains[e]
    return {"bound": float(f[s]) + best, "gains": gains, "set": cur}


def violations(vals, n: int) -> dict:
    """Zählt, wie oft Zuwachs-Abnahme und Monotonie verletzt sind: (B, a ∈ B, e ∉ B) mit Δ(e | B) > Δ(e | B − a) (genügt für Submodularität) und (B, e ∉ B) mit f(B + e) < f(B)."""
    vals = np.asarray(vals, dtype=float)
    idx = np.arange(1 << n)
    dim = mono = 0
    for e in range(n):
        free = idx[(idx >> e & 1) == 0]
        mono += int(np.sum(vals[free | 1 << e] < vals[free] - 1e-9))
        for a in range(n):
            if a == e:
                continue
            b = free[(free >> a & 1) == 1]
            g1 = vals[b | 1 << e] - vals[b]
            g0 = vals[(b ^ 1 << a) | 1 << e] - vals[b ^ 1 << a]
            dim += int(np.sum(g1 > g0 + 1e-9))
    return {"diminishing": dim, "monotone": mono}


# --- konstruierte Familien -----------------------------------------------------------------------------------------------------------------------


def tight_family(k: int) -> dict:
    """Scharfe Familie für die Kardinalitätsschranke: k disjunkte optimale Mengen O_i mit je N = k^k Haushalten und k Greedy-Mengen G_j, von denen jede ein Kter vom Rest jeder O_i abdeckt.
    Die Greedy-Mengen stehen vorn (kleinere Nummer gewinnt den Gleichstand). Greedy erreicht N · k · (1 − (1 − 1/k)^k) von k · N Haushalten, genau den Anteil 1 − (1 − 1/k)^k."""
    n = k ** k
    remaining = [list(range(n)) for _ in range(k)]
    sets = []
    for _ in range(k):
        mask = 0
        for i in range(k):
            take = len(remaining[i]) // k
            chosen, remaining[i] = remaining[i][:take], remaining[i][take:]
            for x in chosen:
                mask |= 1 << (i * n + x)
        sets.append(mask)
    for i in range(k):
        sets.append(((1 << n) - 1) << (i * n))
    covered, picked, gains = 0, [], []
    for _ in range(k):
        best, arg = -1, None
        for idx, s in enumerate(sets):
            if idx in picked:
                continue
            gain = (s & ~covered).bit_count()
            if gain > best:
                best, arg = gain, idx
        picked.append(arg)
        gains.append(best)
        covered |= sets[arg]
    value = covered.bit_count()
    return {"k": k, "per_set": n, "picked": picked, "gains": gains, "greedy": value, "opt": k * n, "ratio": Fraction(value, k * n), "guarantee": 1 - (1 - Fraction(1, k)) ** k}


def half_family(eps: Fraction) -> dict:
    """Scharfe Familie für die Matroidschranke 1/2: Partitionsmatroid mit den Klassen {a, b} und {c} (je höchstens ein Element). a deckt Haushalt 1 (Gewicht 1 + ε), b Haushalt 2 (Gewicht 1), c Haushalt 1.
    Greedy nimmt a (Zuwachs 1 + ε, Gleichstand mit c, a kommt zuerst), danach bringt c nichts mehr; das Optimum ist b + c = 2 + ε."""
    weights = {1: 1 + eps, 2: Fraction(1)}
    cover = {"a": {1}, "b": {2}, "c": {1}}
    cls = {"a": 0, "b": 0, "c": 1}

    def value(s):
        return sum((weights[h] for h in set().union(*[cover[x] for x in s])), Fraction(0)) if s else Fraction(0)

    def feasible(s):
        return len({cls[x] for x in s}) == len(s)

    cur = []
    while True:
        best, arg = Fraction(0), None
        for x in "abc":
            if x in cur or not feasible(cur + [x]):
                continue
            gain = value(cur + [x]) - value(cur)
            if gain > best:
                best, arg = gain, x
        if arg is None:
            break
        cur.append(arg)
    opt_sets = [list(c) for r in range(4) for c in itertools.combinations("abc", r) if feasible(list(c))]
    opt = max(opt_sets, key=value)
    return {"eps": eps, "greedy": cur, "greedy_value": value(cur), "opt": opt, "opt_value": value(opt), "ratio": value(cur) / value(opt)}


# --- Vielfalt: Log-Determinante ---------------------------------------------------------------------------------------------------------------------


def dpp_points(seed: int, n: int = 12):
    """Punkte im Einheitsquadrat mit Qualität 0,5 bis 2, deterministisch aus dem Seed; Gruppe 0 links (x < 0,5), 1 rechts."""
    rng = random.Random(seed)
    pts = [(rng.random(), rng.random()) for _ in range(n)]
    quality = [0.5 + 1.5 * rng.random() for _ in range(n)]
    groups = [0 if p[0] < 0.5 else 1 for p in pts]
    return pts, quality, groups


def dpp_kernel(pts, quality, sigma: float) -> np.ndarray:
    p = np.array(pts)
    d2 = ((p[:, None, :] - p[None, :, :]) ** 2).sum(-1)
    q = np.array(quality)
    return q[:, None] * q[None, :] * np.exp(-d2 / (2 * sigma ** 2))


def logdet_table(L: np.ndarray, shift: float = 1.0) -> np.ndarray:
    """f[S] = log det(shift · I + L_S) für alle Teilmengen S (f[∅] = 0). Mit shift = 1: monoton und submodular; mit shift = 0 nur submodular."""
    n = len(L)
    vals = np.zeros(1 << n)
    for mask in range(1, 1 << n):
        idx = [e for e in range(n) if mask >> e & 1]
        sign, ld = np.linalg.slogdet(L[np.ix_(idx, idx)] + shift * np.eye(len(idx)))
        vals[mask] = ld if sign > 0 else -1e9
    return vals


def min_distance(pts, mask: int) -> float:
    idx = [e for e in range(len(pts)) if mask >> e & 1]
    if len(idx) < 2:
        return float("nan")
    return min(math.dist(pts[a], pts[b]) for a, b in itertools.combinations(idx, 2))
