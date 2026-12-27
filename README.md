# Submodularität – wann Greedy fast optimal ist – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-submodularitaet-demo.streamlit.app/)**

Elftes Stück der Reihe **Matroide und Submodularität** (Bereich Kombinatorik) in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Bisher war Greedy **optimal**, weil die Struktur ein Matroid ist. Die Demo fragt: Was bleibt, wenn die Zielfunktion nur **abnehmenden Zusatznutzen** hat (**submodular**, dazu monoton)? Greedy hat dann eine **Garantie**: mindestens 1 − (1 − 1/k)^k des Optimums bei höchstens k Elementen (gegen 1 − 1/e ≈ 63 %) und 1/2 unter einer **Matroidschranke**. Beide Zahlen sind **scharf** (konstruierte Familien), aber auf den Plänen der Reihe liegt Greedy im Median **beim Optimum** und meist nahe daran (bei 4 Farben exakt optimal in 51 von 100 Plänen). Nach dem Lauf gibt es eine **Schranke pro Instanz**; ohne Submodularität ist die Garantie nicht mehr abgesichert. Im Tab **Vielfalt (DPP)** wählt Greedy auf der Log-Determinante Punkte, die in 15 von 40 Punktwolken weiter auseinander liegen als bei „nur Qualität“ (in den übrigen 25 gleich weit, nie näher).

**Einordnung in die Reihe:** Nachfolger von [matroid-polytop-demo](../matroid-polytop-demo) (Stück 10), [greedy-optimalitaet-demo](../greedy-optimalitaet-demo) (Stück 5: Greedy genau bei Matroiden optimal), [matroid-schnitt-demo](../matroid-schnitt-demo) (Stück 7: Farben als Partitionsmatroid) und [matroid-demo](../matroid-demo) (Stück 3). Aus Stück 5 kommt der Matroid-Greedy für die Schranke nach dem Lauf; die Nebenbedingungen (Farben, Wald) sind die der Reihe. **Abgrenzung:** `einflussmaximierung-demo` (Netzwerkanalyse) zeigt Greedy und CELF auf der Ausbreitung im Netz; hier geht es um die **Struktur** (Abdeckung mit exaktem Optimum, scharfe Familien, Schranken). Lazy Greedy, nicht-monotone Funktionen und Streaming gehören zu Stück 12.

## Warum dieses Problem

Matroide sind eine glückliche Ausnahme: Greedy ist dort *für jede lineare Zielfunktion* optimal. Die meisten Wahlprobleme sind weder linear noch matroidal, haben aber **abnehmenden Zusatznutzen**: Die zweite Leitung bringt weniger neue Haushalte als die erste. Dann ist Greedy nicht mehr optimal, aber nachweislich nicht weit davon. Offen ist, wie weit **in der Praxis**: Die Garantie ist ein Worst-Case-Wert, und auf den 100 Plänen der Messreihe (Seeds 0 bis 99) kommt Greedy der Garantie nicht nahe.

## Befunde und Korrekturen gegenüber dem Plan

- **Die Garantie ist scharf, wird auf den Zufallsplänen aber nicht erreicht.** Auf diesen 100 Zufallsplänen liegt das schlechteste Verhältnis bei 0,833 (k = 2); nahe an der Garantie kommt Greedy hier nicht. Die Familie mit k optimalen Mengen aus je k^k Haushalten erreicht 1 − (1 − 1/k)^k bei Gleichstand zugunsten der Greedy-Mengen. Die Demo zeigt deshalb **beides**.
- **Auf den getesteten Plänen kommt Greedy der 1/2 bei Matroiden nicht nahe** (Minimum 0,68 bei Farben, 0,95 beim Wald); die Familie mit ε → 0 erreicht sie im Grenzwert (0,502 bei ε = 0,01).
- **Die Schranke nach dem Lauf ersetzt die Garantie nicht.** Sie ist immer gültig und im Mittel eng, kann aber schlechter sein als der Worst-Case-Anteil (Minimum 0,586 gegen 0,704 bei Kardinalität 3).
- **Die Log-Determinante ist mit dem „+ I“ monoton, ohne es nicht allgemein.** Ohne das „+ I“ ist log det(L_S) submodular, aber nicht allgemein monoton (ein Element mit Eigenwert unter 1 senkt sie; bei den 30 Testmatrizen nur 1 von 30 monoton, mit 10-fach größerem L schon 14 von 30).
- **Zwei Fehler der ersten Messung (korrigiert):** Die scharfe Familie ließ die letzte Greedy-Menge den ganzen Rest nehmen (Verhältnis 1 statt der Garantie), und log det(L) lief mit einer Matrix von Rang 3 bei 7 Elementen (alle größeren Untermatrizen singulär). Beides ist im Plan dokumentiert.
- **Der Schnitt zweier Nebenbedingungen (Farben und Wald) ist nicht aussagekräftig:** Auf diesen Plänen wirkt der Wald neben den Farben nie; er ist daher keine Auswahl der App.
- **Port 9351;** Repo `submodularitaet-demo`, Präfix `smg_`; nur numpy zur Laufzeit (kein scipy, kein networkx).

## Modell

**Abdeckung:** Das Leitungsnetz (Plan wie in den Stücken davor: n Standorte, Depot A in der Mitte, min(n(n − 1)/2, 2n − 2) mögliche Leitungen) und 40 zufällige Haushalte im Einheitsquadrat; eine Leitung deckt die Haushalte ab, die höchstens r von ihr entfernt sind (r = 0,08 bis 0,20). f(S) = Zahl der abgedeckten Haushalte (monoton und submodular). **Nebenbedingungen:** höchstens k Leitungen (Kardinalität), höchstens eine Leitung je Kabelfarbe (k Farben, Partitionsmatroid wie in Stück 7), ein Wald (graphisches Matroid). **Greedy:** die zulässige Leitung mit dem größten Zuwachs, Gleichstand: kleinere Nummer. **Optimum:** Aufzählung aller zulässigen Mengen (bis 2^14). **Tab Vielfalt:** 12 Punkte mit Qualität q_i und Ähnlichkeit L_ij = q_i q_j exp(−d²/(2σ²)); f(S) = log det(I + L_S). Formeln und Beweisskizzen: Expander „📐 Mathematische Formulierung“ in der App.

## Methodik

- **Greedy und Optimum:** `greedy_run`, `best_set` über Tabellen f[S] und ok[S] aller 2^m Mengen (`cover_table`, `constraint_table`).
- **Schranke nach dem Lauf:** `bound_posteriori`: f(S) + größtes Gewicht einer zulässigen Menge, wenn jede Leitung mit ihrem Zuwachs zu S gewichtet wird (hergeleitet aus f(OPT) ≤ f(S ∪ OPT) ≤ f(S) + Σ Zuwächse; das größte Gewicht liefert Greedy über der Matroidschranke).
- **Zuwachs-Abnahme:** `violations` zählt Tripel (B, a ∈ B, e ∉ B) mit Δ(e | B) > Δ(e | B − a); null Verletzungen genügt für Submodularität. Monotonie getrennt.
- **Scharfe Familien:** `tight_family(k)` (k optimale Mengen aus je k^k Haushalten, Greedy-Mengen vorn nummeriert) und `half_family(ε)` (Partition {a, b}, {c}); exakte Brüche.
- **Vielfalt:** `logdet_table` (numpy `slogdet` über alle 4 096 Teilmengen), Greedy, Optimum, „nur Qualität“, Zufall, Fairness-Quote als Partitionsmatroid.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen stehen in `tests/test_claims.py` und werden dort mit den Funktionen der App nachgerechnet. Alles ist deterministisch (kein Löser, keine Plattformabhängigkeit). Pläne mit Reichweite 0,12 und 40 Haushalten, wo nichts anderes steht.

| Beispiel | Leitungen | Haushalte in Reichweite | Greedy | Optimum | Schranke | Zuwächse |
|---|---|---|---|---|---|---|
| Standardfall (Plan 7/25, 4 Farben) | 12 | 22 | 14 | 20 | 20 | 8, 4, 2 |
| Kardinalität (Plan 8/25, höchstens 3) | 14 | 23 | 17 | 19 | 22 | 9, 4, 4 |
| Wald (Plan 7/25) | 12 | 22 | 21 | 22 | 22 | 8, 6, 4, 2, 1 |
| Große Reichweite (Plan 7/25, r = 0,20, 5 Farben) | 12 | 31 | 28 | 30 | 30 | 15, 6, 6, 1 |
| Kleiner Plan (Plan 6/4, 4 Farben) | 10 | 17 | 12 | 17 | 17 | 8, 3, 1 |

| Frage | Befund |
|---|---|
| **Submodular, monoton?** (je 30 Zufallsinstanzen mit 7 Elementen) | Abdeckung: monoton und submodular bei **30 von 30**; Abdeckung mit Paarbonus 8: **nicht** submodular bei **30 von 30**; log det(I + L): monoton und submodular **30 von 30**; log det(L) allein: submodular **30 von 30**, aber nur **1 von 30** monoton. |
| **Greedy gegen Optimum, Kardinalität** (Pläne mit 8 Standorten, Seeds 0 bis 99, k = 2 bis 6) | Verhältnis im Median **1,000**; Minimum **0,833, 0,850, 0,864, 0,913, 0,957**; Greedy optimal bei **83, 79, 83, 92, 97** von 100; **unter der Garantie** (75,0 %, 70,4 %, 68,4 %, 67,2 %, 66,5 %) bei **keinem** der 500 Läufe. |
| **Scharfe Familie** (k disjunkte optimale Mengen aus je k^k Haushalten) | Greedy deckt **6 von 8** (k = 2), **57 von 81** (3), **700 von 1 024** (4), **10 505 von 15 625** (5) ab, bei Gleichstand zugunsten der Greedy-Mengen: genau 3/4, 19/27, 175/256, 2101/3125 = 1 − (1 − 1/k)^k. Mit einem Haushalt Vorsprung für die optimalen Mengen käme Greedy zum Optimum; die Schranke wird dann nur beliebig genau angenähert. |
| **Matroidschranke auf Plänen** (Seeds 0 bis 99) | Farben (4 Farben): Minimum **0,714**, Greedy optimal bei **51**; 6 Farben: Minimum **0,682**, optimal bei **66**; Wald: Minimum **0,952**, optimal bei **96**; unter 1/2 bei **keinem**. |
| **Scharfe Familie für 1/2** (Partition {a, b}, {c}) | Verhältnis **0,600, 0,556, 0,524, 0,512, 0,502** für ε = 0,5, 0,25, 0,1, 0,05, 0,01: gegen 1/2. a und c haben dasselbe Gewicht 1 + ε; Greedy nimmt a nur wegen des Gleichstands (a vor c). Mit c zuerst käme es zum Optimum b + c = 2 + ε. |
| **Schranke nach dem Lauf** (Seeds 0 bis 99) | Gültig (≥ Optimum) bei **100 von 100** in jeder Art; Abstand zum Optimum im Mittel **17,2 %** (Kardinalität 3), **0,9 %** (5), **10,8 %** (Farben), **0,1 %** (Wald), im Maximum 53,3 %, 23,8 %, 35,7 %, 4,5 %; erreichter Anteil f(S)/Schranke im Median 0,846, 1,000, 0,865, 1,000, im Minimum **0,586**, 0,808, 0,667, 0,913. |
| **Ohne Submodularität** (Bonus 8 für das Paar der Leitungen 0 und 1, 100 Pläne) | Kardinalität 3: Verhältnis Median **0,883**, Minimum **0,562**, **12 von 100** unter der Garantie (70,4 %), Greedy optimal bei 39. Farben (4): Minimum 0,500, unter der Garantie (50,0 %) bei **0**, optimal bei 34. Im Standardfall: 2 048 Verletzungen der Zuwachs-Abnahme gegen 0 ohne Bonus. |
| **Zuwächse von Greedy** | Nehmen in allen Läufen der Pläne **nie zu** (getestet auf 12 Plänen und je drei Nebenbedingungen). |
| **Vielfalt** (12 Punkte, k = 4, σ = 0,2, Seed 4; 40 Punktwolken) | Standard: Greedy erreicht das Optimum; Mindestabstand **0,343** (Log-Det-Greedy), **0,089** (nur Qualität), **0,186** (Zufall). Über 40 Punktwolken: Anteil am Optimum im Median **100,0 %**, Garantie (68,4 %) nie unterschritten; Mindestabstand im Median **0,277** gegen 0,227 (nur Qualität) und 0,212 (Zufall); paarweise verglichen ist der Mindestabstand in 15 von 40 Punktwolken größer als bei „nur Qualität“, in 25 gleich groß (23-mal dieselbe Auswahl, 2-mal eine andere), nie kleiner. |
| **Handbeispiel** (Haushalte 1 bis 6; a = {1, 2, 3, 4}, b = {1, 2, 5}, c = {3, 4, 6}; höchstens 2) | Greedy nimmt a (4) und b (Zuwachs 1) = 5, das Optimum b + c = 6; Verhältnis 5/6 ≥ 3/4; Schranke f(S) + 1 = 6. |

## Ehrliche Grenzen

- **Monoton und submodular.** Die Garantie gilt nur dafür; schon mit einem Paarbonus ist sie nicht mehr abgesichert und bei Kardinalität 3 in 12 von 100 Plänen unterschritten (Experiment 5). Nicht-monotone Funktionen brauchen andere Verfahren (Stück 12).
- **Kleine Grundmengen.** Optimum und Zuwachs-Prüfung kommen aus allen Mengen (bis 14 Leitungen); bei großen Instanzen gibt es kein Optimum zum Vergleichen, dort hilft nur die Schranke nach dem Lauf, und die ist nicht immer besser als die Worst-Case-Garantie.
- **Eine Matroidschranke, ungewichtet.** Der Schnitt mehrerer Nebenbedingungen ist kein Matroid mehr; Knapsack-Schranken gibt es nicht.
- **Greedy ohne Beschleunigung.** Jede Runde wertet alle Leitungen aus; Lazy Greedy und CELF (Stück 12; Einflussmaximierung) sparen Auswertungen bei gleicher Wahl.
- **Beispiele auf wenigen Plänen.** Die Anteile gelten für die Seeds 0 bis 99, 40 Haushalte und die gewählte Reichweite, nicht allgemein; die Familien sind konstruiert.
- **Log-Determinante nur für 12 Punkte gerechnet.** Dass log det(I + L_S) monoton und submodular ist, folgt aus dem Schur-Komplement (Expander 📐) und ist an 30 Zufallsmatrizen nachgemessen; der Tab Vielfalt zählt alle 4 096 Teilmengen auf, größere Grundmengen sind nicht untersucht.
- **Quellen nur als Auszüge** (IBM-Veröffentlichung und Isabelle-Formalisierung zu Greedy unter Matroidschranken, arXiv 2008.05391 zu datenabhängigen Schranken, arXiv 1607.01551 zu Vielfalt unter Matroidschranken; Websuche): Die Schranke nach dem Lauf, die scharfen Familien und die Aussagen zur Log-Determinante sind hier hergeleitet beziehungsweise gemessen; Nemhauser, Wolsey, Fisher (1978) und Schrijver sind nicht eingesehen; arXiv 2008.05391 betrifft eine Knapsack-, keine Matroidschranke.

## Verifikation

- **Kern:** Abdeckung, Nebenbedingungen, Greedy, Optimum, Schranke, Zuwachs-Prüfung, scharfe Familien und Log-Determinante gegen Handrechnung (`tests/conftest.py`, `tests/test_algorithm.py`); Randfälle: ein Element, Gleichstände, k = 1, eine Farbe, Reichweite ohne Haushalte, Bonus 0 und Maximum, Quote, Reglergrenzen (`tests/test_edge_cases.py`).
- **Orakel** (`tests/test_oracle_submodularitaet.py`): die lokale Zuwachs-Prüfung gegen die globale Definition über alle A ⊆ B; Abdeckung gegen Mengenvereinigung; Greedy, Optimum und Schranke mit `set`, `itertools` und Aufzählung aller zulässigen Mengen; scharfe Familie mit `set` und Brüchen; Log-Determinante mit `numpy.linalg.det` und Cholesky; modulare Zielfunktion unter Matroidschranke (Greedy optimal, Stück 5).
- **Eigenschaften** (`tests/test_properties.py`): Abdeckung monoton und submodular, Ungleichung für Vereinigung und Schnitt; Garantie 1 − (1 − 1/k)^k und 1/2 auf allen Testplänen; Zuwächse nie zunehmend; Schranke gültig; Umbenennen ändert das Optimum nicht; mehr Haushalte und größere Reichweite erhöhen f; Bonus 0 stellt die Submodularität wieder her; Log-Det-Greedy erfüllt die Garantie.
- **Verdikte und Presets:** jeder Zweig und jede Zahl der Verdikte; jedes Preset zeigt den versprochenen Effekt; kein einzelner Reglerwechsel trifft ein anderes Preset.
- **Zahlen aus dieser README:** `tests/test_claims.py`.
- **Oberfläche:** AppTest-Rauchtest (jeder Button, jeder Regler an den Grenzen), Hauptansicht, Experimente, Spielwiese, Tab Vielfalt, Permalink, PDF; Layout (Kopf, Schnellstart, Hervorhebung) und Footer.
- **Umfang:** siehe `pytest --collect-only -q tests`.

## Dateistruktur

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-Oberfläche: Greedy-Lauf, Kernfrage, fünf Experimente, Spielwiese, Tab Vielfalt, Grenzen, Formeln |
| `smg_constants.py` | Reglergrenzen, Nebenbedingungen, Reihen, Farben, Presets |
| `smg_scenario.py` | Plan: Standorte, mögliche Leitungen (wie in den Stücken davor) |
| `smg_algorithm.py` | Kern: Abdeckung, Nebenbedingungen, Greedy, Optimum, Schranke, Zuwachs-Prüfung, scharfe Familien, Log-Determinante |
| `smg_evaluation.py` | Kennzahlen, Ansichten der Experimente, Verdikte |
| `smg_visualization.py` | Netz mit Haushalten, Punkte des Tabs Vielfalt, Balken |
| `smg_presets.py` | Permalink, Presets, Zufalls-Seed |
| `smg_layout.py` | fester Kopf |
| `smg_pdf_export.py` | PDF des aktuellen Beispiels |
| `tests/` | Kern, Orakel, Eigenschaften, Verdikte, Presets, Claims, Randfälle, Oberfläche, Layout, Footer, Importe |

## Bewusst nicht umgesetzt

- Lazy Greedy, CELF, lokale Suche, Streaming, nicht-monotone und Knapsack-Maximierung (Stück 12); Lovász-Erweiterung und submodulare Minimierung (Stück 15).
- Beweise der Garantien; Facility Location als eigenes Beispiel (nur als Submodularitätsprüfung in der Messung vor dem Bau).
- Erklärseite „verständlich erklärt“ und Website-Einbindung (erst mit der vollständigen Linie).

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py
```

Tests: `pip install -r requirements-dev.txt`, dann `python -m pytest tests -q`. Die CI läuft mit Python 3.12 (`.github/workflows/tests.yml`); die in Streamlit Cloud eingestellte Python-Version ist beim Deploy zu nennen.

Gebaut mit Streamlit, Plotly, numpy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Matroide: vom Spannbaum zur Verfahrenswahl](https://sebastianhanisch.net/konzepte-matroide.html).
