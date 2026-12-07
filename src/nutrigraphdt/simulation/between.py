"""Comparación entre escenarios nutricionales (A85, #419).

`compare_scenario` (A93) compara un escenario con su basal. Aquí se comparan escenarios entre sí,
con la corrida sintética congelada que responde el catálogo: cada predicción lleva su intervalo
predictivo (MC-dropout, calibrado si la corrida tiene calibración, #391) y su estado de soporte
(D-06 §7, #245). Una comparación con un lado `no_estimable` no lleva ningún número.

No hay umbral de «diferencia relevante» (decisión de Investigación,
`docs/research/decision_platform_open_questions.md` §1): se informa la diferencia de las
predicciones puntuales y si los intervalos de los dos escenarios se superponen.

**Datos sintéticos.** Los targets de la cohorte no dependen de la dieta ni del aditivo (DS-01):
una diferencia entre escenarios describe al modelo, no un efecto biológico.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Final

from nutrigraphdt.api.contract import ESTIMABLE, SCFA_COMPONENTS, ScenarioResponse

BETWEEN_VERSION: Final[str] = "1.0.0"

QUANTITIES: Final[tuple[str, ...]] = (*SCFA_COMPONENTS, "log_total")

PAIRS: Final[tuple[tuple[str, str], ...]] = (
    ("crude-protein-195", "crude-protein-270"),
    ("crude-protein-195", "basal"),
    ("crude-protein-270", "basal"),
    ("additive-dose-control", "additive-dose-null"),
    ("crude-protein-null", "basal"),
    ("additive-dose-null", "basal"),
)
"""Pares que se comparan: `(a, b)`, diferencia `a − b`."""


def summarize(response: ScenarioResponse) -> dict[str, Any]:
    """Valor puntual e intervalo de cada cantidad, o solo el estado si no es estimable."""
    row: dict[str, Any] = {
        "status": response.status,
        "reasons": list(response.reasons),
        "warnings": list(response.warnings),
    }
    if response.status != ESTIMABLE:
        return row
    assert response.fractions is not None and response.log_total is not None
    values = {name: float(getattr(response.fractions, name)) for name in SCFA_COMPONENTS}
    values["log_total"] = float(response.log_total)
    row["values"] = values
    if response.interval is not None:
        bounds: dict[str, list[float]] = {
            name: [b.lower, b.upper] for name, b in response.interval.fractions.items()
        }
        if response.interval.log_total is not None:
            bounds["log_total"] = [
                response.interval.log_total.lower,
                response.interval.log_total.upper,
            ]
        row["interval"] = {
            "method": response.interval.method,
            "level": response.interval.level,
            "bounds": bounds,
        }
    return row


def compare_pair(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Diferencia `a − b` y superposición de intervalos; sin números si un lado no es estimable."""
    if a["status"] != ESTIMABLE or b["status"] != ESTIMABLE:
        return {"status": "no_estimable", "differences": {}, "overlap": {}}
    differences = {q: a["values"][q] - b["values"][q] for q in QUANTITIES}
    overlap: dict[str, bool] = {}
    if "interval" in a and "interval" in b:
        for q in QUANTITIES:
            lo_a, hi_a = a["interval"]["bounds"][q]
            lo_b, hi_b = b["interval"]["bounds"][q]
            overlap[q] = lo_a <= hi_b and lo_b <= hi_a
    return {"status": ESTIMABLE, "differences": differences, "overlap": overlap}


def run_between(pairs: Sequence[tuple[str, str]] = PAIRS) -> dict[str, Any]:
    """Predice cada escenario del catálogo con intervalo y compara los pares."""
    from nutrigraphdt.api import DEMO_RUNS
    from nutrigraphdt.simulation import load_catalog

    engine = DEMO_RUNS["synthetic"].engine()
    catalog = load_catalog()
    scenarios: dict[str, dict[str, Any]] = {}
    for scenario in catalog:
        response = engine.predict(scenario.request(), with_interval=True)
        scenarios[scenario.id] = {
            "label": scenario.label,
            "intervention": [[i.variable, i.value] for i in scenario.intervention],
            **summarize(response),
        }
    comparisons = [{"a": a, "b": b, **compare_pair(scenarios[a], scenarios[b])} for a, b in pairs]
    return {
        "between_version": BETWEEN_VERSION,
        "run": "synthetic",
        "run_id": engine.model_ref.run_id,
        "is_synthetic": True,
        "calibration_note": getattr(engine, "calibration_note", None),
        "scenarios": scenarios,
        "comparisons": comparisons,
    }


__all__ = [
    "BETWEEN_VERSION",
    "PAIRS",
    "QUANTITIES",
    "compare_pair",
    "run_between",
    "summarize",
]
