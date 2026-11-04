"""PDF-Export des aktuellen Beispiels (fpdf2). Kernschriften sind latin-1: Umlaute gehen, Sonderzeichen werden ersetzt."""

from __future__ import annotations

from fpdf import FPDF

import smg_constants as C
from smg_evaluation import Settings, num, round_text, run_view, verdict_bound, verdict_run

_REPLACE = {"→": "->", "–": "-", "—": "-", "−": "-", "≤": "<=", "≥": ">=", "·": "*", "€": "EUR", "„": '"', "“": '"', "×": "x", "≈": "~", "∖": "\\", "∩": "n", "∪": "u", "∨": "v", "∅": "{}", "½": "1/2",
            "₁": "1", "₂": "2", "²": "2", "Σ": "Summe", "ε": "eps", "∈": "in", "⊆": "<=", "Δ": "Delta"}


def _s(text) -> str:
    out = str(text).replace("**", "")
    for old, new in _REPLACE.items():
        out = out.replace(old, new)
    return out.encode("latin-1", "replace").decode("latin-1")


def build_pdf(s: Settings) -> bytes:
    v = run_view(s)
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, _s("Submodularität: Greedy auf dem Leitungsnetz"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, _s(f"Plan mit {s.n} Standorten, Seed {s.seed}, {C.HOUSEHOLDS} Haushalte, Reichweite 0,{s.reach:02d}. Nebenbedingung: {C.CONSTRAINT_NAMES[s.cons]}, k = {s.k}. "
                            f"Greedy {num(v['greedy'])}, Optimum {num(v['opt'])}."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 6, _s("Lauf von Greedy"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    for i in range(len(v["steps"])):
        pdf.multi_cell(0, 5, _s(round_text(s, v, i)[1]), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    pdf.multi_cell(0, 5, _s(verdict_run(s, v)[1]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.multi_cell(0, 5, _s(verdict_bound(s, v)[1]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, _s("Quelle: submodularitaet-demo, Sebastian Hanisch."), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
