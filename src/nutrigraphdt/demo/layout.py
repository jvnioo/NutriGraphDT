"""Layout común de la Web App (A88-P2, #299): rótulo de datos, pie y reinicio del estado.

Toda página se dibuja entre `header()` y `footer()` (lo hace `nutrigraphdt.demo.app`), así que el
rótulo permanente de datos sintéticos aparece en todas, sin que cada página lo repita.
"""

from __future__ import annotations

from html import escape
from typing import Any, Final

import streamlit as st

import nutrigraphdt
from nutrigraphdt.demo import cache, state

SYNTHETIC_LABEL: Final[str] = "Datos sintéticos: no describen animales reales"
"""Rótulo permanente de la interfaz (alcance final, #296, sección 6)."""
CAUSAL_NOTE: Final[str] = "Un escenario es una predicción del modelo, no un efecto causal."
RESET_LABEL: Final[str] = "Reiniciar el escenario"
REPOSITORY_URL: Final[str] = "https://github.com/jvnioo/NutriGraphDT"


def _metadata() -> dict[str, Any] | None:
    try:
        return cache.run_metadata(cache.active_run())
    except (OSError, KeyError, ValueError):
        return None


def header() -> None:
    """Rótulo de datos sintéticos y nota de causalidad, arriba de cada página."""
    st.markdown(
        f'<div class="ng-banner"><span class="ng-dot">i</span><span>'
        f"<strong>{escape(SYNTHETIC_LABEL)}.</strong> {escape(CAUSAL_NOTE)}</span></div>",
        unsafe_allow_html=True,
    )


def footer() -> None:
    """Versión del contrato, corrida activa y commit con que se entrenó."""
    metadata = _metadata()
    if metadata is None:
        st.caption("Corrida activa: no se pudo leer la configuración de la plataforma.")
        return
    commit = (metadata["commit"] or "sin registrar")[:12]
    st.markdown(
        f'<div class="ng-footer"><span><b>NutriGraphDT</b> v{escape(nutrigraphdt.__version__)}'
        " · Microbioma Digital (PIA 302) · UTEM</span>"
        "<span>Prototipo académico · datos sintéticos</span></div>",
        unsafe_allow_html=True,
    )
    st.caption(
        f"Contrato de la API v{metadata['contract_version']} · corrida `{metadata['run_id']}` "
        f"({metadata['label']}) · commit `{commit}`"
    )


def sidebar() -> None:
    """Barra lateral: qué es la plataforma, enlaces y acción para reiniciar la sesión."""
    with st.sidebar:
        st.markdown(
            '<div class="ng-side-title">Gemelo digital nutricional</div>'
            '<div class="ng-side-text">Simule cómo cambia la producción de ácidos grasos de '
            "cadena corta del ciego al modificar la dieta, el aditivo o el huésped.</div>",
            unsafe_allow_html=True,
        )
        if st.button(
            RESET_LABEL,
            key="reset_state",
            icon=":material/restart_alt:",
            help="Borra el escenario y el resultado guardados en la sesión.",
            width="stretch",
        ):
            state.reset()
            st.toast("Se borró el escenario y el resultado.", icon=":material/check_circle:")
        st.markdown(
            '<div class="ng-side-meta" style="margin-top:1rem">'
            "Proyecto Microbioma Digital · PIA-2, sección 302, UTEM<br>"
            "Prototipo académico de factibilidad computacional.<br>"
            f"<b>Versión</b> {escape(nutrigraphdt.__version__)} · "
            f'<a href="{REPOSITORY_URL}" target="_blank">Repositorio</a></div>',
            unsafe_allow_html=True,
        )


__all__ = [
    "CAUSAL_NOTE",
    "REPOSITORY_URL",
    "RESET_LABEL",
    "SYNTHETIC_LABEL",
    "footer",
    "header",
    "sidebar",
]
