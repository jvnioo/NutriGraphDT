"""Comprobación de las salidas del simulador en los escenarios de referencia (A83, #417).

Recorre el catálogo de `configs/scenarios/` con la corrida sintética congelada y contrasta cada
comparación basal / intervenido con los criterios de A93 (`docs/models/scenario-comparison.md`):

- `C1` el estado es el que declara el escenario (`expected_status`);
- `C2` las dos predicciones salen del mismo checkpoint (corrida y SHA-256);
- `C3` una comparación `no_estimable` no lleva ningún número y dice por qué;
- `C4` una comparación estimable lleva una diferencia por cantidad, con las unidades de A93, y es
  coherente: las fracciones suman 1, sus diferencias suman 0 y cada diferencia es
  `intervenido − basal`;
- `C5` una intervención nula da diferencia cero exacta;
- `C6` toda comparación lleva las advertencias de efecto no causal y de datos sintéticos;
- `C7` una entrada que el train no observó lleva la advertencia de extrapolación, y una observada
  no.

**Datos sintéticos.** Los targets sintéticos son independientes de la dieta y del aditivo (DS-01):
las diferencias describen al modelo, no un efecto biológico.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Final

from pydantic import BaseModel, ConfigDict

from nutrigraphdt.api.contract import CAUSAL_WARNING, NOT_ESTIMABLE, SYNTHETIC_WARNING
from nutrigraphdt.simulation.catalog import CatalogScenario
from nutrigraphdt.simulation.compare import (
    DIFFERENCE_WARNING,
    LOG_TOTAL,
    QUANTITIES,
    UNITS,
    ScenarioComparison,
    checkpoint_sha256,
    compare_scenario,
)

if TYPE_CHECKING:
    from nutrigraphdt.api.engine import ScenarioEngine

REFERENCE_CHECK_VERSION: Final[str] = "1.0.0"
"""Versión del formato del registro de comprobaciones."""

TOLERANCE: Final[float] = 1e-6
"""Tolerancia numérica de las sumas (fracciones en `float32`)."""

EXTRAPOLATION_MARK: Final[str] = "no se observó en el train"
"""Texto de `COVERAGE_WARNING` que marca una entrada fuera de lo observado."""

CRITERIA: Final[dict[str, str]] = {
    "C1": "Estado igual al esperado del escenario.",
    "C2": "Basal e intervenido con el mismo checkpoint (corrida y SHA-256).",
    "C3": "Si no es estimable: sin números y con motivo.",
    "C4": "Si es estimable: una diferencia por cantidad, unidades de A93, fracciones que suman 1 "
    "y diferencias que suman 0.",
    "C5": "Intervención nula: diferencia cero exacta.",
    "C6": "Advertencias de efecto no causal, de diferencia del modelo y de datos sintéticos.",
    "C7": "Advertencia de extrapolación si y solo si la entrada no se observó en el train.",
}
"""Criterios de A93 que se comprueban, con su texto para el registro."""


class CriterionResult(BaseModel):
    """Resultado de un criterio en un escenario."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    criterion: str
    passed: bool
    applies: bool = True
    """`False` si el criterio no aplica al escenario (por ejemplo, C5 sin intervención nula)."""
    detail: str = ""


class ReferenceCheck(BaseModel):
    """Salidas de un escenario de referencia y el resultado de cada criterio."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    scenario: str
    version: int
    intervention: tuple[tuple[str, float | str], ...]
    expected_status: str
    status: str
    differences: dict[str, float]
    """`intervenido − basal` por cantidad; vacío si no es estimable."""
    reasons: tuple[str, ...]
    warnings: tuple[str, ...]
    criteria: tuple[CriterionResult, ...]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.criteria)


def observed_in_train(engine: ScenarioEngine, variable: str, value: Any) -> bool:
    """`True` si `value` está dentro de lo que el train de la corrida vio para `variable`.

    Se calcula con `engine.train_coverage` (mínimo y máximo, o categorías), no con la advertencia
    que se quiere comprobar.
    """
    seen = engine.train_coverage.get(variable)
    if seen is None:
        return True
    if engine.base.variables[variable].kind == "numeric":
        lower, upper = seen
        return bool(lower <= float(value) <= upper)
    return str(value) in seen


def evaluate(
    scenario: CatalogScenario,
    comparison: ScenarioComparison,
    *,
    checkpoint: str,
    observed: dict[str, bool],
) -> tuple[CriterionResult, ...]:
    """Criterios de A93 sobre una comparación ya calculada.

    `observed` dice, por variable intervenida, si el train de la corrida la observó con ese valor.
    """
    results: list[CriterionResult] = []

    status = comparison.status
    results.append(
        CriterionResult(
            criterion="C1",
            passed=status == scenario.expected_status
            and comparison.intervened.status == scenario.expected_status,
            detail=f"esperado {scenario.expected_status}, obtenido {status}",
        )
    )

    same_model = comparison.basal.model == comparison.intervened.model == comparison.model
    results.append(
        CriterionResult(
            criterion="C2",
            passed=same_model and comparison.checkpoint_sha256 == checkpoint,
            detail=f"{comparison.model.run_id}, sha256 {comparison.checkpoint_sha256[:12]}",
        )
    )

    not_estimable = status == NOT_ESTIMABLE
    no_numbers = (
        not comparison.differences
        and comparison.intervened.fractions is None
        and comparison.intervened.log_total is None
        and comparison.intervened.interval is None
        and bool(comparison.reasons)
    )
    results.append(
        CriterionResult(
            criterion="C3",
            applies=not_estimable,
            passed=no_numbers if not_estimable else True,
            detail="; ".join(comparison.reasons) if not_estimable else "",
        )
    )

    if not_estimable:
        results.append(CriterionResult(criterion="C4", applies=False, passed=True))
    else:
        problems: list[str] = []
        if [d.quantity for d in comparison.differences] != list(QUANTITIES):
            problems.append("cantidades distintas de las de A93")
        for d in comparison.differences:
            if (d.unit, d.difference_unit) != UNITS[d.quantity]:
                problems.append(f"unidad de {d.quantity}")
            if not math.isclose(d.difference, d.intervened - d.basal, abs_tol=TOLERANCE):
                problems.append(f"diferencia de {d.quantity}")
        fractions = [d for d in comparison.differences if d.quantity != LOG_TOTAL]
        for side in ("basal", "intervened"):
            total = sum(getattr(d, side) for d in fractions)
            if not math.isclose(total, 1.0, abs_tol=TOLERANCE):
                problems.append(f"fracciones {side} suman {total:.8f}")
        if not math.isclose(sum(d.difference for d in fractions), 0.0, abs_tol=TOLERANCE):
            problems.append("las diferencias de las fracciones no suman 0")
        results.append(
            CriterionResult(criterion="C4", passed=not problems, detail="; ".join(problems))
        )

    if scenario.null_intervention:
        nonzero = [d.quantity for d in comparison.differences if d.difference != 0.0]
        results.append(
            CriterionResult(
                criterion="C5",
                passed=not not_estimable and not nonzero,
                detail=", ".join(nonzero),
            )
        )
    else:
        results.append(CriterionResult(criterion="C5", applies=False, passed=True))

    required = (CAUSAL_WARNING, DIFFERENCE_WARNING, SYNTHETIC_WARNING)
    missing = [w for w in required if w not in comparison.warnings]
    results.append(
        CriterionResult(
            criterion="C6",
            passed=not missing and comparison.is_synthetic,
            detail=f"faltan {len(missing)}" if missing else "",
        )
    )

    wrong: list[str] = []
    for item in scenario.intervention:
        warned = any(
            EXTRAPOLATION_MARK in w and w.startswith(f"{item.variable} = ")
            for w in comparison.warnings
        )
        if warned == observed[item.variable]:
            wrong.append(item.variable)
    results.append(
        CriterionResult(
            criterion="C7",
            applies=bool(scenario.intervention),
            passed=not wrong,
            detail=", ".join(wrong),
        )
    )
    return tuple(results)


def check_scenario(engine: ScenarioEngine, scenario: CatalogScenario) -> ReferenceCheck:
    """Corre `scenario` con `engine` y contrasta su comparación con los criterios de A93."""
    comparison = compare_scenario(engine, scenario.request())
    observed = {
        item.variable: observed_in_train(engine, item.variable, item.value)
        for item in scenario.intervention
    }
    criteria = evaluate(
        scenario, comparison, checkpoint=checkpoint_sha256(engine.run_dir), observed=observed
    )
    return ReferenceCheck(
        scenario=scenario.id,
        version=scenario.version,
        intervention=tuple((i.variable, i.value) for i in scenario.intervention),
        expected_status=scenario.expected_status,
        status=comparison.status,
        differences={d.quantity: d.difference for d in comparison.differences},
        reasons=comparison.reasons,
        warnings=comparison.warnings,
        criteria=criteria,
    )


def check_catalog(
    engine: ScenarioEngine, scenarios: Sequence[CatalogScenario]
) -> tuple[ReferenceCheck, ...]:
    """`check_scenario` sobre cada escenario, en orden."""
    return tuple(check_scenario(engine, scenario) for scenario in scenarios)


__all__ = [
    "CRITERIA",
    "EXTRAPOLATION_MARK",
    "REFERENCE_CHECK_VERSION",
    "TOLERANCE",
    "CriterionResult",
    "ReferenceCheck",
    "check_catalog",
    "check_scenario",
    "evaluate",
    "observed_in_train",
]
