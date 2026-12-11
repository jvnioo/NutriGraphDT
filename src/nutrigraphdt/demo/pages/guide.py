"""Página Guía de uso: qué es la plataforma, cómo se usa, cómo leer sus cifras y el manual.

No calcula nada: resume para quien abre la plataforma por primera vez lo que el manual de usuario
(`docs/manual/`) explica con capturas, y ofrece el manual en PDF cuando está en el repositorio.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

import streamlit as st

from nutrigraphdt.demo import layout, ui

MANUAL_PDF: Final[Path] = (
    Path(__file__).resolve().parents[4] / "docs" / "manual" / "manual-de-usuario.pdf"
)
MANUAL_URL: Final[str] = f"{layout.REPOSITORY_URL}/blob/main/docs/manual/manual-de-usuario.pdf"

PAGES: Final[tuple[tuple[str, str, str], ...]] = (
    (
        "Gemelo",
        "Elija un animal, mueva su dieta, aditivo o huésped y compare la predicción con el "
        "mismo animal sin cambios. Tres vistas: grafo, curva de respuesta y peso de cada entrada.",
        ui.TEAL,
    ),
    (
        "Modelo y datos",
        "Qué corrida usa el Gemelo, qué tan bien predice en animales que no vio, la regla "
        "sintética que aprende y lo que no se puede afirmar.",
        ui.BLUE,
    ),
    (
        "Guía de uso",
        "Esta página: primeros pasos, cómo leer las cifras, preguntas frecuentes y el manual "
        "de usuario en PDF.",
        ui.AMBER,
    ),
)

STEPS: Final[tuple[tuple[str, str], ...]] = (
    ("Abra Gemelo", "Desde el menú de la izquierda (en el teléfono, con el botón »)."),
    ("Elija un animal base", "Todos son del test: el modelo no los vio al entrenar."),
    ("Mueva una entrada", "Con los deslizadores de Dieta, Aditivo o Huésped."),
    ("Compare y explore", "Lea el cambio frente al basal y cambie de vista para entenderlo."),
)

GLOSSARY: Final[tuple[tuple[str, str], ...]] = (
    (
        "AGCC",
        "Ácidos grasos de cadena corta: acetato, propionato y butirato. La plataforma predice su "
        "total en el ciego (mmol/kg) y la fracción de cada uno.",
    ),
    ("Basal", "La predicción del animal base tal como es, sin ninguna entrada modificada."),
    (
        "Escenario",
        "La predicción del mismo animal con las entradas que usted cambió. La diferencia con el "
        "basal es lo que cambia el modelo, no un efecto causal.",
    ),
    ("pp", "Puntos porcentuales: el cambio de una fracción (de 24 % a 26 % son +2 pp)."),
    (
        "Intervalo",
        "Rango del total que el modelo considera plausible (MC-dropout). Si dice «sin calibrar», "
        "su cobertura no se midió en esta cohorte.",
    ),
    (
        "No estimable",
        "La combinación de entradas cae fuera de lo que la corrida vio al entrenar: la plataforma "
        "no muestra cifras e indica el motivo.",
    ),
    (
        "Grafo del animal",
        "Cada animal es un grafo con nodos de dieta, aditivo, sustratos, taxones, funciones, "
        "metabolitos, huésped y fenotipo. Solo se editan dieta, aditivo y huésped.",
    ),
)

FAQ: Final[tuple[tuple[str, str], ...]] = (
    (
        "¿Los resultados describen animales reales?",
        "No. La plataforma usa una cohorte sintética: las cifras muestran lo que aprendió el "
        "modelo de una regla declarada, no un efecto biológico. Por eso todas las páginas llevan "
        "el rótulo «Datos sintéticos».",
    ),
    (
        "Moví una entrada y la predicción casi no cambió.",
        "Es esperable: en la regla sintética algunas entradas (grasa, calcio y fósforo) no tienen "
        "efecto. La vista «¿Qué entrada pesa más?» muestra cuánto mueve cada una.",
    ),
    (
        "Aparece «No estimable» y no veo cifras.",
        "La combinación quedó fuera del soporte de entrenamiento. Acerque la entrada a su valor "
        "original o pulse «Restablecer las entradas del animal».",
    ),
    (
        "La página tarda en abrir.",
        "La primera carga prepara el modelo y toma unos segundos. En la versión publicada, si "
        "nadie la abrió en días, aparece «Yes, get this app back up!»: púlselo y espere cerca de "
        "un minuto.",
    ),
    (
        "¿Cómo vuelvo a empezar?",
        "«Restablecer las entradas del animal» vuelve al animal base; «Reiniciar el escenario», "
        "en la barra lateral, borra lo guardado en la sesión.",
    ),
)


def _manual() -> None:
    st.subheader("Manual de usuario")
    st.markdown(
        "El manual recorre la plataforma paso a paso, con capturas de cada pantalla y una tabla "
        "de problemas comunes."
    )
    if MANUAL_PDF.is_file():
        st.download_button(
            "Descargar el manual (PDF)",
            data=MANUAL_PDF.read_bytes(),
            file_name="NutriGraphDT-manual-de-usuario.pdf",
            mime="application/pdf",
            icon=":material/download:",
            type="primary",
        )
    else:
        st.link_button(
            "Abrir el manual en el repositorio", MANUAL_URL, icon=":material/open_in_new:"
        )


def render() -> None:
    ui.hero(
        "Guía de uso",
        "Todo lo que necesita para usar el gemelo digital.",
        "NutriGraphDT representa a cada animal como un grafo de su dieta, su microbioma y su "
        "huésped, y una red neuronal de grafos predice los ácidos grasos de cadena corta del "
        "ciego. Esta guía resume cómo usar la plataforma y cómo leer lo que muestra.",
        badges=[("Primeros pasos", "neutral"), ("Datos sintéticos", "synthetic")],
    )

    st.subheader("Las páginas de la plataforma")
    ui.tiles(PAGES)

    st.subheader("Primeros pasos")
    ui.steps(STEPS)

    st.subheader("Cómo leer los resultados")
    left, right = st.columns(2, gap="large")
    half = (len(GLOSSARY) + 1) // 2
    for column, items in ((left, GLOSSARY[:half]), (right, GLOSSARY[half:])):
        with column:
            for term, definition in items:
                st.markdown(f"**{term}.** {definition}")

    st.subheader("Preguntas frecuentes")
    for question, answer in FAQ:
        with st.expander(question, icon=":material/help:"):
            st.markdown(answer)

    _manual()


__all__ = ["render"]
