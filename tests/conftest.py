"""Gemeinsame Fixtures: kleine Beispiele, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import smg_algorithm as A  # noqa: E402


@pytest.fixture
def hand():
    """Haushalte 1 bis 6 (Bits 0 bis 5); Leitung a deckt {1, 2, 3, 4}, b {1, 2, 5}, c {3, 4, 6}. f(a) = 4, f(b) = f(c) = 3, f(ab) = 5, f(ac) = 5, f(bc) = 6, f(abc) = 6.
    Höchstens 2 Leitungen: Greedy nimmt a (4), dann b (Zuwachs 1, Gleichstand mit c, kleinere Nummer) = 5; das Optimum ist b + c = 6 (Verhältnis 5/6 ≥ 3/4)."""
    masks = [0b001111, 0b010011, 0b101100]
    f = A.cover_table(masks)
    ok = A.constraint_table("card", 3, 3, [], 2, 0)
    return masks, f, ok
