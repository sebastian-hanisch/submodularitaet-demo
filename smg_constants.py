"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

N_MIN, N_MAX, DEFAULT_N = 6, 8, 7           # Standorte inklusive Depot (Knoten A); bis 8 (14 mögliche Leitungen: 2^14 Mengen je Tabelle)
SEED_MAX, DEFAULT_SEED = 999999, 25
HUB_FACTOR = 0.4                            # nur vom Plan-Erzeuger gebraucht (keine Nabe in dieser Demo)
COST_SCALE = 100                            # nur vom Plan-Erzeuger gebraucht
HOUSEHOLDS = 40                             # Haushalte im Einheitsquadrat
REACH_MIN, REACH_MAX, DEFAULT_REACH = 8, 20, 12     # Reichweite einer Leitung in Hundertstel
K_MIN, K_MAX, DEFAULT_K = 1, 6, 4           # Kardinalität (höchstens k Leitungen) oder Zahl der Kabelfarben
CONSTRAINTS = ("card", "farbe", "wald")
CONSTRAINT_NAMES = {
    "card": "Kardinalität: höchstens k Leitungen",
    "farbe": "Farben: höchstens eine Leitung je Kabelfarbe (k Farben)",
    "wald": "Wald: keine Kreise (graphisches Matroid)",
}
SERIES_SEEDS = 100                          # Messreihen: Pläne mit 8 Standorten, Seeds 0 bis 99
SERIES_N = 8
SYNERGY_MAX = 12                            # Bonus für das Paar der Leitungen 0 und 1 (Experiment „Ohne Submodularität“)
DEFAULT_SYNERGY = 8
TIGHT_K_MAX = 5                             # scharfe Familie bis k = 5 (15 625 Haushalte je optimaler Menge)
EPS_CHOICES = (0.5, 0.25, 0.1, 0.05, 0.01)
DPP_N = 12                                  # Punkte im Tab Vielfalt (4 096 Teilmengen)
DPP_SIGMA = 0.2
DPP_SEED_DEFAULT = 4
DPP_SERIES = 40                             # Punktwolken der Messreihe (Seeds 0 bis 39)
DPP_K_MIN, DPP_K_MAX, DPP_K_DEFAULT = 2, 6, 4
PLAY_SEED = 20261118

COLOR_NODE = "#4c78a8"
COLOR_DEPOT = "#f0a30a"
COLOR_CHOSEN = "#2F6B65"
COLOR_OPT = "#d95f02"
COLOR_OTHER = "rgba(150,150,150,0.55)"
COLOR_UNCOVERED = "rgba(150,150,150,0.8)"
COLOR_ROUNDS = ("#4c78a8", "#1b9e77", "#9467bd", "#d95f02", "#8c564b", "#e377c2", "#17becf")
COLOR_GREEDY = "#c0392b"
COLOR_QUALITY = "#bcbd22"
COLOR_RANDOM = "#7f7f7f"

PRESETS = {
    "Standardfall (Voreinstellung)": {"n": DEFAULT_N, "seed": DEFAULT_SEED, "reach": DEFAULT_REACH, "cons": "farbe", "k": DEFAULT_K},
    "Kardinalität": {"n": N_MAX, "seed": DEFAULT_SEED, "reach": DEFAULT_REACH, "cons": "card", "k": 3},
    "Wald": {"n": DEFAULT_N, "seed": DEFAULT_SEED, "reach": DEFAULT_REACH, "cons": "wald", "k": 3},
    "Große Reichweite": {"n": DEFAULT_N, "seed": DEFAULT_SEED, "reach": REACH_MAX, "cons": "farbe", "k": 5},
    "Kleiner Plan": {"n": N_MIN, "seed": 4, "reach": DEFAULT_REACH, "cons": "farbe", "k": DEFAULT_K},
}
PRESET_HELP = {
    "Standardfall (Voreinstellung)": "Der Plan mit 7 Standorten, 40 Haushalte, höchstens eine Leitung je Kabelfarbe (4 Farben): Greedy deckt 14 Haushalte ab, das Optimum ist 20.",
    "Kardinalität": "Ein Plan mit 8 Standorten, höchstens 3 Leitungen: Greedy deckt 17 Haushalte ab, das Optimum ist 19.",
    "Wald": "Dasselbe Netz wie im Standardfall mit der Waldschranke: Greedy deckt 21 von 22 Haushalten ab, fast das Optimum.",
    "Große Reichweite": "Reichweite 0,20 und 5 Farben: viele Leitungen überlappen, Greedy deckt 28 von 30 ab.",
    "Kleiner Plan": "Ein Plan mit 6 Standorten und 4 Farben: Greedy deckt 12 Haushalte ab, das Optimum ist 17.",
}
