"""Elementos visuales compartidos por las páginas de la Web App.

La paleta y la tipografía son las del proyecto (turquesas, azules y arena; títulos con serifa). El
tema base está en `.streamlit/config.toml`; aquí solo se agrega lo que el tema no cubre: el
encabezado de página, las tarjetas, los pasos numerados y el ajuste a pantallas pequeñas.
"""

from __future__ import annotations

from collections.abc import Sequence
from html import escape
from typing import Final

import streamlit as st

# Identidad cromática del proyecto (docs/research/Esquema_General…): turquesas y azules.
TEAL: Final[str] = "#0E9987"
TEAL_LIGHT: Final[str] = "#25A3A8"
CYAN: Final[str] = "#087F9E"
BLUE: Final[str] = "#0767A0"
NAVY: Final[str] = "#032E54"
SAND: Final[str] = "#F6F4EE"
INK: Final[str] = "#14232E"
MUTED: Final[str] = "#5D6B75"
AMBER: Final[str] = "#D9973B"
CORAL: Final[str] = "#C8553D"
LINE: Final[str] = "#DDE3DF"

NODE_COLORS: Final[dict[str, str]] = {
    "diet": AMBER,
    "additive": CORAL,
    "substrate": "#8FA15B",
    "taxon": TEAL,
    "function": "#4FB7C9",
    "metabolite": BLUE,
    "host": NAVY,
    "phenotype": "#8E6C8A",
}

SERIF: Final[str] = "'Source Serif', Georgia, 'Times New Roman', serif"
"""Serifa de los títulos: Source Serif viene con Streamlit, así que no depende del sistema."""

_CSS: Final[str] = f"""
<style>
:root {{ --ng-teal: {TEAL}; --ng-navy: {NAVY}; --ng-muted: {MUTED}; --ng-line: {LINE}; }}

/* Lienzo */
.block-container {{ padding-top: 2.6rem; padding-bottom: 3rem; max-width: 1240px; }}
h1, h2, h3 {{ color: {NAVY}; letter-spacing: -.01em; }}
h2 {{ font-size: 1.55rem !important; }}
h3 {{ font-size: 1.2rem !important; }}

/* Barra lateral */
[data-testid="stSidebarNav"] a {{ border-radius: 8px; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: rgba(127,211,207,.16); }}
[data-testid="stSidebarNav"] a[aria-current="page"] span {{ color: #FFFFFF; font-weight: 600; }}
.ng-side-title {{ font-size: .68rem; letter-spacing: .16em; text-transform: uppercase;
  color: #7FD3CF; margin: .4rem 0 .35rem; }}
.ng-side-text {{ font-size: .84rem; line-height: 1.45; color: #C9DADF; margin-bottom: .6rem; }}
.ng-side-meta {{ font-size: .76rem; color: #9FB6C2; line-height: 1.6; }}
.ng-side-meta b {{ color: #E8F1F2; font-weight: 600; }}

/* Rótulo permanente de datos sintéticos */
.ng-banner {{ display: flex; gap: .6rem; align-items: flex-start; background: #E9F4F5;
  border: 1px solid #BFDDE2; border-left: 4px solid {CYAN}; color: {NAVY}; border-radius: 10px;
  padding: .55rem .9rem; margin-bottom: 1.4rem; font-size: .88rem; line-height: 1.45; }}
.ng-banner .ng-dot {{ flex: none; width: 1.25rem; height: 1.25rem; border-radius: 50%;
  background: {CYAN}; color: white; font: 700 .78rem/1.25rem {SERIF}; text-align: center;
  margin-top: .05rem; }}

/* Encabezado de página */
.ng-kicker {{ letter-spacing: .16em; text-transform: uppercase; font-size: .72rem;
  color: {TEAL}; font-weight: 600; margin-bottom: .35rem; }}
.ng-hero {{ font-family: {SERIF}; font-size: 2.25rem; line-height: 1.15; color: {NAVY};
  margin: 0 0 .65rem 0; max-width: 46rem; }}
.ng-badges {{ margin-bottom: .7rem; }}
.ng-lead {{ color: {MUTED}; font-size: 1.02rem; line-height: 1.55; max-width: 50rem;
  margin-bottom: 1.3rem; }}
.ng-badge {{ display: inline-block; border-radius: 999px; padding: .16rem .72rem;
  font-size: .7rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase;
  margin: 0 .4rem .3rem 0; border: 1px solid; }}
.ng-badge.synthetic {{ color: {CYAN}; border-color: #A9D3DC; background: #E7F4F6; }}
.ng-badge.real {{ color: {TEAL}; border-color: #A6DCCF; background: #E6F5F1; }}
.ng-badge.neutral {{ color: {MUTED}; border-color: {LINE}; background: white; }}

/* Pasos numerados */
.ng-steps {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: .75rem; margin: .2rem 0 1.4rem; }}
.ng-step {{ display: flex; gap: .7rem; background: white; border: 1px solid {LINE};
  border-radius: 12px; padding: .75rem .9rem; }}
.ng-step .n {{ flex: none; width: 1.75rem; height: 1.75rem; border-radius: 8px;
  background: {NAVY}; color: white; font: 700 .9rem/1.75rem {SERIF}; text-align: center; }}
.ng-step .t {{ font-weight: 600; color: {NAVY}; font-size: .92rem; line-height: 1.3; }}
.ng-step .d {{ color: {MUTED}; font-size: .82rem; line-height: 1.4; margin-top: .15rem; }}

/* Tarjetas de dato */
.ng-card {{ background: white; border: 1px solid {LINE}; border-radius: 12px;
  padding: .95rem 1.05rem; height: 100%; }}
.ng-card .label {{ font-size: .7rem; letter-spacing: .12em; text-transform: uppercase;
  color: {MUTED}; font-weight: 600; }}
.ng-card .value {{ font-family: {SERIF}; font-size: 1.65rem; line-height: 1.25; color: {NAVY};
  margin: .25rem 0 .2rem; }}
.ng-card .help {{ font-size: .8rem; color: {MUTED}; }}

/* Tarjetas de página (Guía) */
.ng-tile {{ background: white; border: 1px solid {LINE}; border-top: 4px solid var(--c);
  border-radius: 12px; padding: .9rem 1rem; height: 100%; }}
.ng-tile .t {{ font-weight: 600; color: {NAVY}; margin-bottom: .2rem; }}
.ng-tile .d {{ color: {MUTED}; font-size: .88rem; line-height: 1.45; }}

/* Subtítulos de página con la barra de color del proyecto */
.main h3, [data-testid="stMain"] h3 {{ display: flex; align-items: center; gap: .55rem;
  margin-top: 1.2rem; }}
[data-testid="stMain"] h3::before {{ content: ""; flex: none; width: 6px; height: 1.25rem;
  border-radius: 4px; background: {TEAL}; }}

/* Etiqueta de panel */
.ng-panel-title {{ font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
  color: {MUTED}; font-weight: 600; margin-bottom: .35rem; }}
.ng-chip {{ display: inline-block; background: #FBEDE9; color: {CORAL}; border-radius: 999px;
  padding: .05rem .55rem; margin-left: .35rem; font-size: .74rem; font-weight: 600;
  letter-spacing: .02em; text-transform: none; white-space: nowrap; }}
.ng-chip.ok {{ background: #E6F5F1; color: {TEAL}; }}

/* Métricas */
[data-testid="stMetric"] {{ background: white; }}
[data-testid="stMetricLabel"] p {{ font-size: .78rem; letter-spacing: .04em; color: {MUTED}; }}

/* Pie */
.ng-footer {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: .4rem 1.5rem;
  border-top: 1px solid {LINE}; margin-top: 2.2rem; padding-top: .9rem; font-size: .8rem;
  color: {MUTED}; }}
.ng-footer b {{ color: {NAVY}; font-weight: 600; }}

/* Pantallas pequeñas */
@media (max-width: 640px) {{
  .block-container {{ padding-top: 3.4rem; padding-left: 1rem; padding-right: 1rem; }}
  .ng-hero {{ font-size: 1.7rem; }}
  .ng-lead {{ font-size: .95rem; }}
  .ng-card .value {{ font-size: 1.35rem; }}
}}
</style>
"""


CHART_CONFIG: Final[dict[str, object]] = {"displayModeBar": False}
"""Configuración de Plotly: sin barra de herramientas, que tapa los títulos."""


def inject_css() -> None:
    """Estilos de la Web App (una vez por ejecución de la app)."""
    st.markdown(_CSS, unsafe_allow_html=True)


def hero(kicker: str, title: str, lead: str, badges: Sequence[tuple[str, str]] = ()) -> None:
    """Encabezado de página: rótulo, título, insignias y bajada."""
    badge_html = "".join(
        f'<span class="ng-badge {escape(kind)}">{escape(text)}</span>' for text, kind in badges
    )
    st.markdown(
        f'<div class="ng-kicker">{escape(kicker)}</div>'
        f'<div class="ng-hero">{escape(title)}</div>'
        f'<div class="ng-badges">{badge_html}</div>'
        f'<div class="ng-lead">{escape(lead)}</div>',
        unsafe_allow_html=True,
    )


def steps(items: Sequence[tuple[str, str]]) -> None:
    """Pasos numerados: `(título, detalle)` por paso."""
    html = "".join(
        f'<div class="ng-step"><div class="n">{number}</div><div>'
        f'<div class="t">{escape(title)}</div><div class="d">{escape(detail)}</div></div></div>'
        for number, (title, detail) in enumerate(items, start=1)
    )
    st.markdown(f'<div class="ng-steps">{html}</div>', unsafe_allow_html=True)


def panel_title(text: str, chip: str | None = None, *, chip_ok: bool = False) -> None:
    """Rótulo pequeño de un panel, con una etiqueta opcional a la derecha."""
    chip_html = (
        f' <span class="ng-chip{" ok" if chip_ok else ""}">{escape(chip)}</span>' if chip else ""
    )
    st.markdown(
        f'<div class="ng-panel-title">{escape(text)}{chip_html}</div>', unsafe_allow_html=True
    )


def tiles(items: Sequence[tuple[str, str, str]]) -> None:
    """Tarjetas con borde de color: `(título, detalle, color)` por tarjeta."""
    columns = st.columns(len(items))
    for column, (title, detail, color) in zip(columns, items, strict=True):
        column.markdown(
            f'<div class="ng-tile" style="--c:{escape(color)}"><div class="t">{escape(title)}'
            f'</div><div class="d">{escape(detail)}</div></div>',
            unsafe_allow_html=True,
        )


def metric_cards(items: Sequence[tuple[str, str, str]]) -> None:
    """Tarjetas de métricas: `(rótulo, valor, ayuda)` por tarjeta."""
    columns = st.columns(len(items))
    for column, (label, value, help_text) in zip(columns, items, strict=True):
        column.markdown(
            f'<div class="ng-card"><div class="label">{escape(label)}</div>'
            f'<div class="value">{escape(value)}</div>'
            f'<div class="help">{escape(help_text)}</div></div>',
            unsafe_allow_html=True,
        )


def badge(text: str, kind: str) -> str:
    """HTML de una insignia (`synthetic`, `real` o `neutral`)."""
    return f'<span class="ng-badge {escape(kind)}">{escape(text)}</span>'


__all__ = [
    "AMBER",
    "BLUE",
    "CHART_CONFIG",
    "CORAL",
    "CYAN",
    "LINE",
    "MUTED",
    "NAVY",
    "NODE_COLORS",
    "SERIF",
    "TEAL",
    "TEAL_LIGHT",
    "badge",
    "hero",
    "inject_css",
    "metric_cards",
    "panel_title",
    "steps",
    "tiles",
]
