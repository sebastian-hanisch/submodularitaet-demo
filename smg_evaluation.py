"""Kennzahlen, Experimente und Verdikte. Alle sichtbaren Zahlen kommen aus diesen Funktionen."""

import random
import statistics
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import numpy as np

import smg_algorithm as A
import smg_constants as C
from smg_scenario import make_instance


def de(x: float, digits: int = 1) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{digits}f}".replace(".", ",")


def num(x: float) -> str:
    """Ganze Zahl ohne, sonst mit bis zu drei Nachkommastellen (Dezimalkomma)."""
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")


def prozent(x: float, digits: int = 1) -> str:
    return de(100.0 * x, digits)


def zahl(n: int) -> str:
    """Ganze Zahl mit Leerzeichen als Tausendertrenner."""
    return f"{n:,}".replace(",", " ")


def leitungen(k: int) -> str:
    return "1 Leitung" if k == 1 else f"{k} Leitungen"


@dataclass(frozen=True)
class Settings:
    n: int = C.DEFAULT_N
    seed: int = C.DEFAULT_SEED
    reach: int = C.DEFAULT_REACH          # in Hundertstel
    cons: str = "farbe"
    k: int = C.DEFAULT_K


# --- Instanz und Greedy-Lauf -------------------------------------------------------------------------------------------------------------------------


@lru_cache(maxsize=64)
def _instance(n: int, seed: int, reach: int) -> dict:
    inst = make_instance(n, seed)
    edges = tuple((u, v) for u, v, _ in inst.edges)
    homes = A.households(n, seed, C.HOUSEHOLDS)
    masks = A.cover_masks(inst.points, edges, homes, reach / 100)
    return {"inst": inst, "edges": edges, "labels": tuple(inst.label(e) for e in range(inst.m)), "homes": tuple(homes), "masks": tuple(masks), "f": A.cover_table(masks)}


def instance(s: Settings) -> dict:
    return _instance(s.n, s.seed, s.reach)


@lru_cache(maxsize=128)
def _run(s: Settings) -> dict:
    ins = instance(s)
    m = ins["inst"].m
    ok = A.constraint_table(s.cons, m, s.n, ins["edges"], s.k, s.seed)
    steps = A.greedy_run(ins["f"], ok, m)
    final = steps[-1]["mask"] if steps else 0
    opt, opt_mask = A.best_set(ins["f"], ok)
    bound = A.bound_posteriori(ins["f"], ok, m, final)
    reachable = int(ins["f"][(1 << m) - 1])
    return {"ok": ok, "steps": steps, "greedy": float(ins["f"][final]), "mask": final, "opt": opt, "opt_mask": opt_mask, "bound": bound, "reachable": reachable,
            "guarantee": A.guarantee(s.cons, s.k), "feasible_count": int(ok.sum())}


def run_view(s: Settings) -> dict:
    return _run(s)


def names(s: Settings, mask: int) -> str:
    labels = instance(s)["labels"]
    return ", ".join(labels[e] for e in A.elements(mask, len(labels))) or "∅"


def guarantee_text(s: Settings) -> str:
    g = A.guarantee(s.cons, s.k)
    if s.cons == "card":
        return f"1 − (1 − 1/{s.k})^{s.k} = {prozent(g)} %"
    return "1/2 = 50,0 % (Matroidschranke)"


def household_rounds(s: Settings, v: dict, index: int) -> list[int]:
    """Je Haushalt die Runde (0-basiert), in der er zuerst abgedeckt wird (bis einschließlich `index`), sonst −1."""
    masks = instance(s)["masks"]
    first = [-1] * C.HOUSEHOLDS
    for r, step in enumerate(v["steps"][: index + 1]):
        for h in range(C.HOUSEHOLDS):
            if first[h] < 0 and masks[step["e"]] >> h & 1:
                first[h] = r
    return first


def round_rows(s: Settings, v: dict, index: int) -> list[dict]:
    labels = instance(s)["labels"]
    return [{"Runde": i + 1, "Leitung": labels[st["e"]], "neu abgedeckt (Zuwachs)": int(st["gain"]), "insgesamt": int(st["value"])} for i, st in enumerate(v["steps"][: index + 1])]


def round_text(s: Settings, v: dict, index: int) -> tuple[str, str]:
    labels = instance(s)["labels"]
    st = v["steps"][index]
    prev = v["steps"][index - 1]["value"] if index else 0
    return "info", f"Runde {index + 1}: Greedy nimmt **{labels[st['e']]}**; sie deckt **{int(st['gain'])}** weitere Haushalte ab, zusammen sind es **{int(st['value'])}** (vorher {int(prev)})."


def verdict_run(s: Settings, v: dict) -> tuple[str, str]:
    ratio = v["greedy"] / v["opt"] if v["opt"] else 1.0
    if v["greedy"] > v["opt"] + 1e-9 or ratio < v["guarantee"] - 1e-9:
        return "error", "Greedy liegt über dem Optimum oder unter der Garantie. Das darf nicht sein: Rechenfehler."
    head = (f"Greedy wählt **{leitungen(len(v['steps']))}** ({names(s, v['mask'])}) und deckt **{int(v['greedy'])}** von {C.HOUSEHOLDS} Haushalten ab; "
            f"das Optimum aus allen {zahl(v['feasible_count'])} zulässigen Mengen ist **{int(v['opt'])}**. ")
    if ratio > 1 - 1e-9:
        return "success", head + f"Greedy findet hier das **Optimum**; die Garantie ({guarantee_text(s)}) wäre schon bei {prozent(v['guarantee'], 0)} % erfüllt."
    return "info", head + f"Greedy erreicht **{prozent(ratio)} %** des Optimums; die Garantie verlangt mindestens {guarantee_text(s)}."


# --- Experiment 1: Garantie gegen Wirklichkeit (Kardinalität) -----------------------------------------------------------------------------------


def ratio_of(n: int, seed: int, reach: int, cons: str, k: int) -> dict:
    s = Settings(n, seed, reach, cons, k)
    v = _run(s)
    return {"ratio": v["greedy"] / v["opt"] if v["opt"] else 1.0, "greedy": v["greedy"], "opt": v["opt"], "bound": v["bound"]["bound"], "guarantee": v["guarantee"]}


@lru_cache(maxsize=32)
def card_series(reach: int, ks: tuple = (2, 3, 4, 5, 6)) -> tuple:
    rows = []
    for k in ks:
        res = [ratio_of(C.SERIES_N, seed, reach, "card", k) for seed in range(C.SERIES_SEEDS)]
        ratios = [r["ratio"] for r in res]
        g = A.guarantee("card", k)
        rows.append({"k": k, "guarantee": g, "median": statistics.median(ratios), "min": min(ratios), "optimal": sum(1 for x in ratios if x > 1 - 1e-9),
                     "below": sum(1 for x in ratios if x < g - 1e-9), "plans": len(ratios)})
    return tuple(rows)


def card_table(rows) -> list[dict]:
    return [{"k": r["k"], "Garantie": f"{prozent(r['guarantee'])} %", "Median": de(r["median"], 3), "Minimum": de(r["min"], 3), "Greedy optimal bei": f"{r['optimal']} von {r['plans']}", "unter der Garantie bei": r["below"]} for r in rows]


def verdict_card(rows) -> tuple[str, str]:
    if any(r["below"] for r in rows):
        return "error", "Greedy liegt bei einem Plan unter der Garantie. Das darf nicht sein: Rechenfehler."
    worst = min(rows, key=lambda r: r["min"])
    total = sum(r["plans"] for r in rows)
    return "success", (
        f"Bei **{total}** Läufen (Pläne mit {C.SERIES_N} Standorten, k = {rows[0]['k']} bis {rows[-1]['k']}) liegt Greedy **nie** unter der Garantie; im Median erreicht es das **Optimum**, "
        f"das schlechteste Verhältnis ist **{de(worst['min'], 3)}** (k = {worst['k']}, Garantie {prozent(worst['guarantee'])} %)."
    )


# --- Experiment 2: scharfe Familie -------------------------------------------------------------------------------------------------------------------


@lru_cache(maxsize=8)
def tight_view(k: int) -> dict:
    return A.tight_family(k)


def tight_rows(k_max: int = C.TIGHT_K_MAX) -> list[dict]:
    rows = []
    for k in range(1, k_max + 1):
        t = tight_view(k)
        rows.append({"k": k, "Haushalte je optimaler Menge": zahl(t["per_set"]), "Greedy": zahl(t["greedy"]), "Optimum": zahl(t["opt"]), "Anteil": f"{t['ratio']}", "1 − (1 − 1/k)^k": f"{t['guarantee']}"})
    return rows


def verdict_tight(k: int) -> tuple[str, str]:
    t = tight_view(k)
    if t["ratio"] != t["guarantee"] or t["greedy"] > t["opt"]:
        return "error", "Das Verhältnis der Familie ist nicht gleich der Garantie. Das darf nicht sein: Rechenfehler."
    return "success", (
        f"Für k = {k}: Greedy deckt **{zahl(t['greedy'])}** von **{zahl(t['opt'])}** Haushalten ab, das sind genau **{prozent(float(t['ratio']), 2)} %**, "
        f"also **{t['ratio']}** = 1 − (1 − 1/{k})^{k} (bei Gleichstand zugunsten der Greedy-Mengen). Die Garantie ist **scharf**: Es gibt Instanzen, bei denen Greedy sie erreicht."
    )


# --- Experiment 3: Matroidschranke ---------------------------------------------------------------------------------------------------------------------


@lru_cache(maxsize=32)
def matroid_series(reach: int) -> tuple:
    rows = []
    for cons, k, label in (("farbe", 4, "Farben (4 Farben)"), ("farbe", 6, "Farben (6 Farben)"), ("wald", 0, "Wald")):
        res = [ratio_of(C.SERIES_N, seed, reach, cons, k) for seed in range(C.SERIES_SEEDS)]
        ratios = [r["ratio"] for r in res]
        rows.append({"label": label, "median": statistics.median(ratios), "min": min(ratios), "optimal": sum(1 for x in ratios if x > 1 - 1e-9),
                     "below_half": sum(1 for x in ratios if x < 0.5), "plans": len(ratios)})
    return tuple(rows)


def matroid_table(rows) -> list[dict]:
    return [{"Nebenbedingung": r["label"], "Median": de(r["median"], 3), "Minimum": de(r["min"], 3), "Greedy optimal bei": f"{r['optimal']} von {r['plans']}", "unter 1/2 bei": r["below_half"]} for r in rows]


def verdict_matroid(rows) -> tuple[str, str]:
    if any(r["below_half"] for r in rows):
        return "error", "Greedy liegt bei einem Plan unter 1/2. Das darf nicht sein: Rechenfehler."
    farbe, wald = rows[0], rows[2]
    return "info", (
        f"Auf den Plänen bleibt Greedy auch unter Matroidschranken weit über der Garantie 1/2: Farben im Minimum **{de(farbe['min'], 3)}**, Wald **{de(wald['min'], 3)}** "
        f"(Greedy optimal bei {wald['optimal']} von {wald['plans']}). Der 1/2 kommt Greedy auf diesen Plänen nicht nahe; die konstruierte Familie unten erreicht sie im Grenzwert."
    )


@lru_cache(maxsize=8)
def half_view(eps: float) -> dict:
    return A.half_family(Fraction(str(eps)))


def verdict_half(eps: float) -> tuple[str, str]:
    h = half_view(eps)
    if h["ratio"] < Fraction(1, 2) or h["ratio"] > 1:
        return "error", "Das Verhältnis der Familie liegt außerhalb von 1/2 bis 1. Das darf nicht sein: Rechenfehler."
    return "success", (
        f"Mit ε = {num(eps)}: Greedy nimmt **{', '.join(h['greedy'])}** (Wert {num(float(h['greedy_value']))}), das Optimum ist **{', '.join(h['opt'])}** (Wert {num(float(h['opt_value']))}); "
        f"Verhältnis **{de(float(h['ratio']), 3)}**. a und c sind gleich viel wert, Greedy nimmt a nur wegen des Gleichstands. Für ε → 0 geht das Verhältnis gegen 1/2: Die Matroid-Garantie ist scharf."
    )


# --- Experiment 4: Schranke nach dem Lauf --------------------------------------------------------------------------------------------------------------


def verdict_bound(s: Settings, v: dict) -> tuple[str, str]:
    b = v["bound"]["bound"]
    if b < v["opt"] - 1e-9:
        return "error", "Die Schranke liegt unter dem Optimum. Das darf nicht sein: Rechenfehler."
    share = v["greedy"] / b if b else 1.0
    gap = (b - v["opt"]) / v["opt"] if v["opt"] else 0.0
    return "info", (
        f"Nach dem Lauf gilt: Optimum ≤ f(S) + größtes Gewicht einer zulässigen Menge unter den Zuwächsen = **{num(v['greedy'])}** + **{num(b - v['greedy'])}** = **{num(b)}**. "
        f"Das Optimum ist {int(v['opt'])}: die Schranke liegt {prozent(gap)} % darüber. Greedy hat damit **mindestens {prozent(share)} %** des Optimums (Worst-Case-Garantie: {prozent(v['guarantee'])} %)."
    )


@lru_cache(maxsize=32)
def bound_series(reach: int) -> tuple:
    rows = []
    for cons, k, label in (("card", 3, "Kardinalität 3"), ("card", 5, "Kardinalität 5"), ("farbe", 4, "Farben (4 Farben)"), ("wald", 0, "Wald")):
        res = [ratio_of(C.SERIES_N, seed, reach, cons, k) for seed in range(C.SERIES_SEEDS)]
        gaps = [(r["bound"] - r["opt"]) / r["opt"] for r in res]
        shares = [r["greedy"] / r["bound"] for r in res]
        rows.append({"label": label, "valid": sum(1 for r in res if r["bound"] >= r["opt"] - 1e-9), "plans": len(res), "gap_mean": statistics.mean(gaps), "gap_max": max(gaps),
                     "share_median": statistics.median(shares), "share_min": min(shares), "guarantee": res[0]["guarantee"]})
    return tuple(rows)


def bound_table(rows) -> list[dict]:
    return [{"Nebenbedingung": r["label"], "Schranke ≥ Optimum": f"{r['valid']} von {r['plans']}", "Abstand zum Optimum (Mittel)": f"{prozent(r['gap_mean'])} %", "(Maximum)": f"{prozent(r['gap_max'])} %",
             "garantierter Anteil (Median)": de(r["share_median"], 3), "(Minimum)": de(r["share_min"], 3), "Worst-Case-Garantie": de(r["guarantee"], 3)} for r in rows]


def verdict_bound_series(rows) -> tuple[str, str]:
    if any(r["valid"] != r["plans"] for r in rows):
        return "error", "Die Schranke liegt bei einem Plan unter dem Optimum. Das darf nicht sein: Rechenfehler."
    worse = [r for r in rows if r["share_min"] < r["guarantee"] - 1e-9]
    text = f"Die Schranke ist bei **allen {sum(r['plans'] for r in rows)}** Läufen gültig und im Mittel eng ({prozent(min(r['gap_mean'] for r in rows))} % bis {prozent(max(r['gap_mean'] for r in rows))} % über dem Optimum). "
    if worse:
        text += f"Sie ist aber **nicht immer besser** als die Worst-Case-Garantie: bei {worse[0]['label']} im Minimum {de(worse[0]['share_min'], 3)} gegen {de(worse[0]['guarantee'], 3)}."
    return "info", text


# --- Experiment 5: ohne Submodularität -----------------------------------------------------------------------------------------------------------------


def synergy_table(f, m: int, bonus: int) -> np.ndarray:
    """Abdeckung plus Bonus, wenn Leitung 0 und Leitung 1 beide gewählt sind: monoton, aber nicht mehr submodular."""
    idx = np.arange(1 << m)
    return np.asarray(f, dtype=float) + bonus * ((idx & 3) == 3)


@lru_cache(maxsize=64)
def _synergy(s: Settings, bonus: int) -> dict:
    ins = instance(s)
    m = ins["inst"].m
    ok = _run(s)["ok"]
    f2 = synergy_table(ins["f"], m, bonus)
    steps = A.greedy_run(f2, ok, m)
    final = steps[-1]["mask"] if steps else 0
    opt, opt_mask = A.best_set(f2, ok)
    return {"f": f2, "steps": steps, "greedy": float(f2[final]), "mask": final, "opt": opt, "opt_mask": opt_mask, "viol": A.violations(f2, m), "viol_plain": A.violations(ins["f"], m), "bonus": bonus}


def synergy_view(s: Settings, bonus: int) -> dict:
    return _synergy(s, bonus)


def verdict_synergy(s: Settings, v: dict) -> tuple[str, str]:
    g = A.guarantee(s.cons, s.k)
    ratio = v["greedy"] / v["opt"] if v["opt"] else 1.0
    vp, vb = v["viol_plain"], v["viol"]
    if vp["diminishing"] or vp["monotone"]:
        return "error", "Die Abdeckung verletzt die Zuwachs-Abnahme oder die Monotonie. Das darf nicht sein: Rechenfehler."
    head = f"Die Abdeckung verletzt die Zuwachs-Abnahme **{vp['diminishing']}**-mal; mit Bonus {v['bonus']} für das Paar der Leitungen 0 und 1 sind es **{zahl(vb['diminishing'])}** (Monotonie: {vb['monotone']} Verletzungen). "
    if v["bonus"] == 0:
        return "success", head + "Ohne Bonus ist die Funktion submodular, und die Garantie gilt."
    tail = f"Greedy erreicht **{prozent(ratio)} %** des Optimums ({num(v['greedy'])} von {num(v['opt'])}); die Garantie {guarantee_text(s)} " + ("**gilt nicht mehr** (unterschritten)." if ratio < g - 1e-9 else "wird hier zufällig noch eingehalten.")
    return "warning", head + tail


@lru_cache(maxsize=32)
def synergy_series(reach: int, cons: str, k: int, bonus: int) -> dict:
    res = []
    for seed in range(C.SERIES_SEEDS):
        v = _synergy(Settings(C.SERIES_N, seed, reach, cons, k), bonus)
        res.append(v["greedy"] / v["opt"] if v["opt"] else 1.0)
    g = A.guarantee(cons, k)
    return {"median": statistics.median(res), "min": min(res), "below": sum(1 for x in res if x < g - 1e-9), "optimal": sum(1 for x in res if x > 1 - 1e-9), "plans": len(res), "guarantee": g}


def verdict_synergy_series(r: dict, bonus: int) -> tuple[str, str]:
    return "info", (
        f"Mit Bonus {bonus} liegt das Verhältnis im Median bei **{de(r['median'], 3)}**, im Minimum bei **{de(r['min'], 3)}**; **{r['below']}** von {r['plans']} Plänen liegen **unter der Garantie** ({prozent(r['guarantee'])} %), "
        f"Greedy ist bei {r['optimal']} optimal."
    )


# --- Spielwiese -------------------------------------------------------------------------------------------------------------------------------------


def play_view(s: Settings, b_set: tuple, a_set: tuple, e) -> dict:
    """Zwei Mengen A ⊆ B und eine Leitung e ∉ B: Zuwächse Δ(e | A) und Δ(e | B). Bei der Abdeckung gilt immer Δ(e | A) ≥ Δ(e | B)."""
    f = instance(s)["f"]
    mb = sum(1 << x for x in b_set)
    ma = sum(1 << x for x in a_set if x in b_set)
    if e is None or e in b_set:
        return {"valid": False, "fb": float(f[mb]), "fa": float(f[ma])}
    ga = float(f[ma | 1 << e]) - float(f[ma])
    gb = float(f[mb | 1 << e]) - float(f[mb])
    return {"valid": True, "fa": float(f[ma]), "fb": float(f[mb]), "ga": ga, "gb": gb, "e": e}


def verdict_play(s: Settings, v: dict) -> tuple[str, str]:
    labels = instance(s)["labels"]
    if not v["valid"]:
        return "info", f"f(B) = {num(v['fb'])}, f(A) = {num(v['fa'])}. Wählen Sie eine Leitung e, die nicht in B liegt, um die Zuwächse zu vergleichen."
    if v["ga"] < v["gb"] - 1e-9:
        return "error", "Der Zuwachs zur größeren Menge ist größer. Das darf bei der Abdeckung nicht sein: Rechenfehler."
    return "success", (
        f"Zuwachs von **{labels[v['e']]}** zu A: **{num(v['ga'])}**; zu der größeren Menge B: **{num(v['gb'])}**. Der Zuwachs nimmt mit der Menge **ab** (Δ(e | A) ≥ Δ(e | B)); das ist die Submodularität."
    )


# --- Tab Vielfalt (Log-Determinante) -------------------------------------------------------------------------------------------------------------


@lru_cache(maxsize=32)
def dpp_view(seed: int, k: int, sigma: float, quota: int) -> dict:
    pts, quality, groups = A.dpp_points(seed, C.DPP_N)
    L = A.dpp_kernel(pts, quality, sigma)
    vals = A.logdet_table(L)
    n = C.DPP_N
    card = A.pc_table()[: 1 << n] <= k
    part = A.partition_table(n, groups, {0: quota, 1: quota})
    out = {"pts": pts, "quality": quality, "groups": groups, "vals": vals, "k": k, "quota": quota}
    steps = A.greedy_run(vals, card, n)
    g = steps[-1]["mask"]
    opt, om = A.best_set(vals, card)
    top = sum(1 << e for e in np.argsort(-np.array(quality), kind="stable")[:k])
    rng = random.Random(seed * 17 + k)
    rnd = sum(1 << e for e in rng.sample(range(n), k))
    steps_q = A.greedy_run(vals, part, n)
    gq = steps_q[-1]["mask"] if steps_q else 0
    optq, omq = A.best_set(vals, part)
    out["sets"] = {"Log-Det-Greedy": g, "Optimum": om, "nur Qualität": top, "Zufall": rnd, "Greedy mit Quote": gq, "Optimum mit Quote": omq}
    out["greedy_value"], out["opt_value"], out["quota_greedy_value"], out["quota_opt_value"] = float(vals[g]), opt, float(vals[gq]), optq
    return out


def dpp_rows(v: dict) -> list[dict]:
    rows = []
    for name, mask in v["sets"].items():
        idx = A.elements(mask, C.DPP_N)
        md = A.min_distance(v["pts"], mask)
        left = sum(1 for e in idx if v["groups"][e] == 0)
        rows.append({"Auswahl": name, "log det(I + L_S)": de(float(v["vals"][mask]), 3), "Mindestabstand": "–" if md != md else de(md, 3), "mittlere Qualität": de(statistics.mean(v["quality"][e] for e in idx), 2) if idx else "–",
                     "links / rechts": f"{left} / {len(idx) - left}"})
    return rows


def verdict_dpp(v: dict) -> tuple[str, str]:
    g, o = v["greedy_value"], v["opt_value"]
    k = v["k"]
    guar = A.guarantee("card", k)
    if g > o + 1e-9 or g < guar * o - 1e-9:
        return "error", "Greedy liegt über dem Optimum oder unter der Garantie. Das darf nicht sein: Rechenfehler."
    md = {name: A.min_distance(v["pts"], mask) for name, mask in v["sets"].items()}
    tail = ": Die Log-Determinante belohnt Unterschiedlichkeit." if md["Log-Det-Greedy"] >= md["nur Qualität"] else " (bei dieser Punktwolke liegt „nur Qualität“ nicht näher beieinander)."
    return "success", (
        f"Greedy auf log det(I + L_S) erreicht **{prozent(g / o)} %** des Optimums (Garantie {prozent(guar)} %). Der **Mindestabstand** der gewählten Punkte ist **{de(md['Log-Det-Greedy'], 3)}**, bei „nur Qualität“ {de(md['nur Qualität'], 3)}, "
        f"bei Zufall {de(md['Zufall'], 3)}{tail}"
    )


@lru_cache(maxsize=8)
def dpp_series(k: int, sigma: float) -> dict:
    """Viele Punktwolken (Seeds 0 bis 39): Anteil von Greedy am Optimum und mittlerer Mindestabstand je Auswahlregel (Median)."""
    ratios, dist = [], {"Log-Det-Greedy": [], "nur Qualität": [], "Zufall": []}
    guar = A.guarantee("card", k)
    below = 0
    for seed in range(C.DPP_SERIES):
        v = dpp_view(seed, k, sigma, 2)
        ratios.append(v["greedy_value"] / v["opt_value"])
        below += ratios[-1] < guar - 1e-9
        for name in dist:
            dist[name].append(A.min_distance(v["pts"], v["sets"][name]))
    return {"count": C.DPP_SERIES, "median_ratio": statistics.median(ratios), "min_ratio": min(ratios), "below": below, "guarantee": guar, "dist": {n: statistics.median(d) for n, d in dist.items()}}


def verdict_dpp_series(r: dict) -> tuple[str, str]:
    if r["below"]:
        return "error", "Greedy liegt bei einer Punktwolke unter der Garantie. Das darf nicht sein: Rechenfehler."
    d = r["dist"]
    return "success", (
        f"Bei **{r['count']}** Punktwolken erreicht Greedy im Median **{prozent(r['median_ratio'])} %** des Optimums, im Minimum **{prozent(r['min_ratio'])} %** (Garantie {prozent(r['guarantee'])} %, nie unterschritten). "
        f"Mindestabstand der gewählten Punkte im Median: Log-Det-Greedy **{de(d['Log-Det-Greedy'], 3)}**, nur Qualität **{de(d['nur Qualität'], 3)}**, Zufall **{de(d['Zufall'], 3)}**."
    )


def verdict_quota(v: dict) -> tuple[str, str]:
    gq, oq = v["quota_greedy_value"], v["quota_opt_value"]
    if gq > oq + 1e-9 or gq < 0.5 * oq - 1e-9:
        return "error", "Greedy mit Quote liegt über dem Optimum oder unter 1/2. Das darf nicht sein: Rechenfehler."
    left = sum(1 for e in A.elements(v["sets"]["Greedy mit Quote"], C.DPP_N) if v["groups"][e] == 0)
    total = bin(v["sets"]["Greedy mit Quote"]).count("1")
    return "info", (
        f"Mit höchstens {v['quota']} Punkten je Seite (Partitionsmatroid, Fairness-Quote) wählt Greedy {total} Punkte ({left} links, {total - left} rechts) und erreicht **{prozent(gq / oq)} %** des Optimums unter der Quote; "
        f"die Garantie für Matroidschranken ist 50 %."
    )
