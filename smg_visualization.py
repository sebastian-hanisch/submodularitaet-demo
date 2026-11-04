"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import smg_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def _frame(fig, lo=-0.05, hi=1.05):
    fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="markers", marker=dict(opacity=0), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False, scaleanchor="y", scaleratio=1)
    fig.update_yaxes(visible=False)


def _lines(inst, edge_ids):
    xs, ys = [], []
    for e in edge_ids:
        u, v, _ = inst.edges[e]
        xs += [inst.points[u][0], inst.points[v][0], None]
        ys += [inst.points[u][1], inst.points[v][1], None]
    return xs, ys


def build_cover_map(inst, homes, first_round, chosen=(), opt=(), height=430):
    """Das Netz mit den Haushalten. first_round[h]: Runde, in der der Haushalt zuerst abgedeckt wird (−1: nicht abgedeckt; Farbe je Runde).
    chosen: gewählte Leitungen (dick, blaugrün), opt: Leitungen des Optimums (orange unterlegt), übrige Leitungen dünn grau."""
    fig = go.Figure()
    shown = set(chosen)
    rest = [e for e in range(inst.m) if e not in shown]
    if rest:
        xs, ys = _lines(inst, rest)
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_OTHER, width=2), name="nicht gewählt", hoverinfo="skip"))
    if opt:
        xs, ys = _lines(inst, list(opt))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="rgba(217,95,2,0.45)", width=14), name="Optimum", hoverinfo="skip"))
    if chosen:
        xs, ys = _lines(inst, list(chosen))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C.COLOR_CHOSEN, width=6), name="Greedy", hoverinfo="skip"))
    covered = [h for h in range(len(homes)) if first_round[h] >= 0]
    open_ = [h for h in range(len(homes)) if first_round[h] < 0]
    if open_:
        fig.add_trace(go.Scatter(x=[homes[h][0] for h in open_], y=[homes[h][1] for h in open_], mode="markers", marker=dict(size=7, color=C.COLOR_UNCOVERED, symbol="circle-open"),
                                 name="nicht abgedeckt", hoverinfo="skip"))
    if covered:
        fig.add_trace(go.Scatter(x=[homes[h][0] for h in covered], y=[homes[h][1] for h in covered], mode="markers",
                                 marker=dict(size=9, color=[C.COLOR_ROUNDS[first_round[h] % len(C.COLOR_ROUNDS)] for h in covered], line=dict(color="white", width=1)),
                                 text=[f"Runde {first_round[h] + 1}" for h in covered], hovertemplate="%{text}<extra></extra>", name="abgedeckt"))
    fig.add_trace(go.Scatter(
        x=[p[0] for p in inst.points], y=[p[1] for p in inst.points], mode="markers+text", text=[inst.name(v) for v in range(inst.n)], textposition="top center", textfont=dict(size=13),
        marker=dict(size=14, symbol="square", color=[C.COLOR_DEPOT if v == 0 else C.COLOR_NODE for v in range(inst.n)], line=dict(color="white", width=1.5)),
        hovertemplate="%{text}<extra></extra>", showlegend=False))
    _frame(fig)
    return _base(fig, height)


def build_dpp(pts, quality, groups, chosen_mask, label, height=380):
    """Die Punkte des Tabs Vielfalt: Größe nach Qualität, gewählte Punkte rot, die Trennlinie x = 0,5 teilt die beiden Gruppen (Quote)."""
    fig = go.Figure()
    n = len(pts)
    fig.add_trace(go.Scatter(x=[0.5, 0.5], y=[-0.05, 1.05], mode="lines", line=dict(color=C.COLOR_OTHER, width=2, dash="dash"), hoverinfo="skip", showlegend=False))
    for chosen, name, color in ((False, "nicht gewählt", C.COLOR_UNCOVERED), (True, label, C.COLOR_GREEDY)):
        idx = [e for e in range(n) if bool(chosen_mask >> e & 1) == chosen]
        if idx:
            fig.add_trace(go.Scatter(
                x=[pts[e][0] for e in idx], y=[pts[e][1] for e in idx], mode="markers+text", text=[str(e + 1) for e in idx], textposition="top center",
                marker=dict(size=[10 + 10 * quality[e] for e in idx], color=color, opacity=0.85 if chosen else 0.6, line=dict(color="white", width=1)), name=name,
                hovertemplate="Punkt %{text}<extra></extra>"))
    _frame(fig)
    return _base(fig, height)


def build_bar_chart(categories, values, colors, x_title, y_title, hover, height=300):
    """Balken; hover ist eine Formatzeichenfolge mit %{x} und %{y}."""
    fig = go.Figure(go.Bar(x=list(categories), y=list(values), marker_color=list(colors), hovertemplate=hover + "<extra></extra>"))
    fig.update_xaxes(title_text=x_title, type="category")
    fig.update_yaxes(title_text=y_title)
    return _base(fig, height)
