"""Página Modelo y datos (#412): qué corrida usa el Gemelo, cómo se entrenó y qué no afirma."""

from __future__ import annotations

import math

import streamlit as st

from nutrigraphdt.data.synthetic.response import (
    BASE_FRACTIONS,
    BASE_TOTAL,
    NOISE_SD,
    RESPONSE_EFFECTS,
    RESPONSE_INPUTS,
)
from nutrigraphdt.demo import cache, results, twin, ui

RUN_NOTE = (
    "Datos sintéticos. Las entradas de los 120 animales varían y sus AGCC siguen una regla "
    "sintética declarada (abajo). El modelo aprende esa regla a partir del grafo de cada animal: "
    "lo que muestra el Gemelo es lo que aprendió el modelo, no un efecto biológico."
)


_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _number(value: float) -> str:
    """Cifra legible: las dosis en UFC/kg se escriben como «2 × 10⁹» y no como «2e+09»."""
    if value and abs(value) >= 1e5:
        exponent = math.floor(math.log10(abs(value)))
        return f"{value / 10**exponent:g} × 10{str(exponent).translate(_SUPERSCRIPT)}"
    return f"{value:g}"


def _rule_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for spec in RESPONSE_INPUTS:
        effect = RESPONSE_EFFECTS.get(spec.variable)
        rows.append(
            {
                "entrada": spec.label,
                "rango de entrenamiento": f"{_number(spec.low)} a {_number(spec.high)} "
                f"{twin.UNIT_LABELS.get(spec.unit, spec.unit)}",
                "efecto en el total": f"{effect.log_total:+.2f}" if effect else "ninguno",
                "efecto en propionato": f"{effect.propionate:+.2f}" if effect else "ninguno",
                "efecto en butirato": f"{effect.butyrate:+.2f}" if effect else "ninguno",
            }
        )
    return rows


def _format(value: object) -> object:
    """Cifra con tres decimales; «—» donde la métrica no aplica (por ejemplo, R² de ln T por
    fracción)."""
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.3f}"
    return value


def render() -> None:
    ui.hero(
        "Modelo y datos",
        "Qué aprendió el modelo y qué no se puede afirmar.",
        "NutriGraphDT representa cada animal como un grafo heterogéneo (dieta, aditivo, "
        "sustratos, taxones, funciones, metabolitos y huésped) y una red neuronal de grafos "
        "predice la composición de AGCC del ciego.",
        badges=[("Datos sintéticos", "synthetic")],
    )
    metadata = cache.run_metadata(twin.TWIN_RUN)
    split = metadata["n_animals"]
    ui.metric_cards(
        [
            ("Modelo", str(metadata["variant"]), str(metadata["edges_arm"])),
            ("Cohorte", "sintética con respuesta", str(metadata["dataset_id"])),
            (
                "Animales",
                str(sum(split.values())),
                " · ".join(f"{k} {v}" for k, v in split.items()),
            ),
        ]
    )
    st.caption(RUN_NOTE)

    st.subheader("Qué tan bien predice")
    run_dir = cache.engine(twin.TWIN_RUN).run_dir
    rows = [
        r for r in results.metric_rows(run_dir) if r["clave"] in ("fraction_r2", "log_total_r2")
    ]
    st.dataframe(
        [{k: _format(v) for k, v in r.items() if k not in ("clave", "fuente")} for r in rows],
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "R² en los animales de test, que el modelo no vio al entrenar: 1 es perfecto, 0 es "
        "predecir siempre el promedio."
    )

    st.subheader("La regla sintética que el modelo aprende")
    st.markdown(
        f"Con todas las entradas en el centro de su rango, el total es {BASE_TOTAL:g} mmol/kg y "
        f"la composición {BASE_FRACTIONS[0]:.0%} acetato, {BASE_FRACTIONS[1]:.0%} propionato y "
        f"{BASE_FRACTIONS[2]:.0%} butirato. Cada entrada mueve el total y la composición en "
        f"escala logarítmica según su coeficiente (por unidad de rango, de −1 a 1), más un ruido "
        f"de desviación {NOISE_SD:g}."
    )
    st.dataframe(_rule_rows(), hide_index=True, width="stretch")
    st.caption(
        "Los coeficientes no son valores científicos: son una convención para demostrar la "
        "plataforma. Grasa, calcio y fósforo varían sin efecto, para comprobar que el modelo "
        "aprende a ignorarlos. Detalle: docs/synthetic-dataset/response-cohort.md."
    )

    st.subheader("Qué no se puede afirmar")
    st.markdown(
        "- Ningún efecto biológico de una dieta o un aditivo: la regla es sintética.\n"
        "- Que las métricas estimen el desempeño en animales reales.\n"
        "- Que la plataforma recomiende una dieta o un aditivo.\n"
        "- Fuera del rango de entrenamiento el modelo extrapola; si la predicción cae fuera del "
        "soporte empírico de la corrida, se informa como **no estimable** y sin cifras."
    )


__all__ = ["render"]
