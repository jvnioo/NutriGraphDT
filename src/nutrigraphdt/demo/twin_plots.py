"""Figuras de la página Gemelo (#412): comparación, curva de respuesta, sensibilidad y grafo.

Funciones puras de Plotly; la página las dibuja con `st.plotly_chart`.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from typing import Any, Final

import plotly.graph_objects as go

from nutrigraphdt.demo.plots import _layout, graph_figure
from nutrigraphdt.demo.twin import COMPONENT_LABELS, Control
from nutrigraphdt.demo.ui import AMBER, CORAL, MUTED, NAVY, TEAL

COMPONENT_COLORS: Final[dict[str, str]] = {
    "total": NAVY,
    "acetate": TEAL,
    "propionate": "#0767A0",
    "butyrate": AMBER,
}
BASAL_COLOR: Final[str] = "#B8C0C5"


def comparison_figure(rows: Sequence[Mapping[str, Any]]) -> go.Figure:
    """Barras basal frente a escenario de cada AGCC, en mmol/kg."""
    components = [r for r in rows if r["key"] != "total"]
    labels = [r["label"] for r in components]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Basal",
            x=labels,
            y=[r["basal"] for r in components],
            marker_color=BASAL_COLOR,
            hovertemplate="%{x} basal: %{y:.1f} mmol/kg<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Escenario",
            x=labels,
            y=[r["scenario"] for r in components],
            marker_color=[COMPONENT_COLORS[r["key"]] for r in components],
            text=[f"{r['share_scenario']:.0%}" for r in components],
            textposition="outside",
            hovertemplate="%{x} escenario: %{y:.1f} mmol/kg<extra></extra>",
        )
    )
    fig.update_layout(barmode="group", yaxis_title="mmol/kg", bargap=0.3, bargroupgap=0.08)
    _layout(fig, height=300)
    fig.update_traces(marker_line_width=0, selector={"type": "bar"})
    fig.update_layout(legend={"orientation": "h", "y": 1.12, "x": 1, "xanchor": "right"})
    return fig


def curve_figure(
    rows: Sequence[Mapping[str, Any]],
    control: Control,
    *,
    current: float,
    basal: float,
    scale: float = 1.0,
) -> go.Figure:
    """Total y cada AGCC a lo largo del rango de `control`, con el valor actual y el basal."""
    estimable = [r for r in rows if "total" in r]
    xs = [r["x"] / scale for r in estimable]
    fig = go.Figure()
    for key in ("total", *COMPONENT_LABELS):
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=[r[key] for r in estimable],
                mode="lines+markers",
                name="AGCC totales" if key == "total" else COMPONENT_LABELS[key],
                line={"color": COMPONENT_COLORS[key], "width": 3 if key == "total" else 2},
                marker={"size": 5},
            )
        )
    if abs(current - basal) > 1e-9 * max(1.0, abs(basal)):
        fig.add_vline(
            x=basal / scale, line={"color": MUTED, "dash": "dot"}, annotation_text="basal"
        )
        fig.add_vline(x=current / scale, line={"color": CORAL}, annotation_text="actual")
    else:
        fig.add_vline(x=current / scale, line={"color": CORAL}, annotation_text="actual = basal")
    unit = "×10⁹ UFC/kg" if scale != 1.0 else control.unit
    fig.update_layout(xaxis_title=f"{control.label} ({unit})", yaxis_title="mmol/kg")
    _layout(fig, height=380)
    fig.update_layout(legend={"orientation": "h", "y": 1.14, "x": 0})
    return fig


def sensitivity_figure(rows: Sequence[Mapping[str, Any]]) -> go.Figure:
    """Cambio del total de AGCC al llevar cada entrada de su mínimo a su máximo."""
    shown = [r for r in rows if r["estimable"]][::-1]
    deltas = [r["total_high"] - r["total_low"] for r in shown]
    fig = go.Figure(
        go.Bar(
            x=deltas,
            y=[r["label"] for r in shown],
            orientation="h",
            marker_color=[TEAL if d >= 0 else CORAL for d in deltas],
            text=[f"{d:+.1f}" for d in deltas],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x:+.1f} mmol/kg del mínimo al máximo<extra></extra>",
        )
    )
    fig.add_vline(x=0, line={"color": MUTED, "width": 1})
    # Margen a cada lado para que la cifra de la barra más larga no se corte.
    low, high = min([0.0, *deltas]), max([0.0, *deltas])
    pad = 0.18 * max(high - low, 1.0)
    fig.update_xaxes(range=[low - (pad if low < 0 else 0.05 * pad), high + pad])
    fig.update_layout(xaxis_title="Cambio del total de AGCC (mmol/kg), del mínimo al máximo")
    return _layout(fig, height=60 + 34 * max(1, len(shown)))


def twin_graph_figure(view: Any, *, changed_types: Collection[str], focus: str | None) -> go.Figure:
    """Grafo del escenario con los nodos cuyas entradas cambiaron resaltados en coral."""
    fig = graph_figure(view, height=600, label_chars=11)
    ring = [n for n in view.nodes if n["node_type"] in changed_types]
    if ring:
        fig.add_trace(
            go.Scatter(
                x=[n["x"] for n in ring],
                y=[n["y"] for n in ring],
                mode="markers",
                marker={"size": 30, "color": "rgba(0,0,0,0)", "line": {"width": 3, "color": CORAL}},
                hoverinfo="skip",
                name="Entrada modificada",
            )
        )
    if focus:
        picked = [n for n in view.nodes if n["node_type"] == focus]
        fig.add_trace(
            go.Scatter(
                x=[n["x"] for n in picked],
                y=[n["y"] for n in picked],
                mode="markers",
                marker={"size": 38, "color": "rgba(0,0,0,0)", "line": {"width": 2, "color": NAVY}},
                hoverinfo="skip",
                name="Seleccionado",
            )
        )
    return fig


__all__ = ["comparison_figure", "curve_figure", "sensitivity_figure", "twin_graph_figure"]
