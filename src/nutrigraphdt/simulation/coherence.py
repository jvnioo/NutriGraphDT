"""Coherencia bioquímica de las salidas del simulador en los escenarios (A84, #418).

Revisión de **Desarrollo**, no aprobación de Investigación. Reúne las predicciones estimables que
muestra la plataforma y les aplica las restricciones activas del catálogo
(`nutrigraphdt.constraints.constraint_catalog`): no negatividad de fracciones y concentraciones,
cierre simplex y la cota de propionato de D-06 v1 (`p_p ≤ 2/3`). Ver
`docs/models/constraints.md`.

Fuentes de predicciones:

- `catalog`: basal e intervenido de cada escenario de `configs/scenarios/` con la corrida
  `synthetic` (las salidas de A83, #417);
- `twin`: los animales de test de `synthetic_response` (página Gemelo) en su basal y con cada
  entrada en el mínimo y el máximo de su rango (el barrido de A121, #424).

Las predicciones `no_estimable` no se informan con cifras (D-06 §7) y no entran en la revisión.

**Datos sintéticos.** Una predicción coherente con las restricciones no es un resultado biológico.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Final

from nutrigraphdt.api.contract import API_CONTRACT_VERSION, ESTIMABLE, ScenarioResponse

COHERENCE_VERSION: Final[str] = "1.0.0"

COHERENT: Final[str] = "coherente"
TO_REVIEW: Final[str] = "a revisar"
NO_SOURCE: Final[str] = "sin fuente"


@dataclass(frozen=True)
class Prediction:
    """Una predicción estimable con su origen."""

    source: str
    label: str
    z1: float
    z2: float
    log_total: float


def prediction(source: str, label: str, response: ScenarioResponse) -> Prediction | None:
    """`Prediction` de una respuesta estimable; `None` si no lo es."""
    if response.status != ESTIMABLE:
        return None
    assert response.fractions is not None and response.log_total is not None
    f = response.fractions
    return Prediction(
        source=source,
        label=label,
        z1=math.log(f.propionate / f.acetate),
        z2=math.log(f.butyrate / f.acetate),
        log_total=float(response.log_total),
    )


def _request(sample_id: str, intervention: Sequence[tuple[str, float]] = ()) -> dict[str, Any]:
    return {
        "contract_version": API_CONTRACT_VERSION,
        "base_instance": sample_id,
        "intervention": [{"variable": v, "value": x} for v, x in intervention],
    }


def catalog_predictions(engine: Any) -> tuple[list[Prediction], int]:
    """Basal e intervenido de cada escenario del catálogo; devuelve también los no estimables."""
    from nutrigraphdt.simulation import compare_scenario, load_catalog

    found: list[Prediction] = []
    skipped = 0
    for scenario in load_catalog():
        comparison = compare_scenario(engine, scenario.request())
        for side, response in (("basal", comparison.basal), ("intervenido", comparison.intervened)):
            item = prediction("catalog", f"{scenario.id} ({side})", response)
            if item is None:
                skipped += 1
            else:
                found.append(item)
    return found, skipped


def twin_predictions(engine: Any) -> tuple[list[Prediction], int]:
    """Animales de test de `synthetic_response`: basal y cada entrada en sus extremos."""
    from nutrigraphdt.data.synthetic.response import RESPONSE_INPUTS

    found: list[Prediction] = []
    skipped = 0
    for sample_id in sorted(engine.loaded.info["sample_ids"]["test"]):
        requests = [("basal", _request(sample_id))]
        for spec in RESPONSE_INPUTS:
            for end, value in (("mín", spec.low), ("máx", spec.high)):
                requests.append(
                    (f"{spec.variable} {end}", _request(sample_id, [(spec.variable, value)]))
                )
        for label, request in requests:
            item = prediction("twin", f"{sample_id} {label}", engine.predict(request))
            if item is None:
                skipped += 1
            else:
                found.append(item)
    return found, skipped


def evaluate(predictions: Sequence[Prediction]) -> tuple[list[dict[str, Any]], dict[str, float]]:
    """Restricciones activas del catálogo sobre `predictions`, una fila por restricción.

    Devuelve también el rango de cada fracción y de `ln T`, para el informe.
    """
    import torch

    from nutrigraphdt.constraints import constraint_catalog
    from nutrigraphdt.constraints.evaluation import (
        compositional_constraint_inputs,
        evaluate_constraints,
    )

    output = torch.tensor([[p.z1, p.z2, p.log_total] for p in predictions], dtype=torch.float64)
    inputs = compositional_constraint_inputs(output)
    result = evaluate_constraints(
        inputs,
        [f"{p.source}:{p.label}" for p in predictions],
        constraints=tuple(constraint_catalog().values()),
    )
    rows: list[dict[str, Any]] = []
    for summary in result.summary.constraints:
        rows.append(
            {
                "constraint": summary.metadata.name,
                "space": summary.metadata.space.value,
                "samples": summary.sample_count,
                "violations": summary.violation_count,
                "violation_rate_percent": summary.violation_rate_percent,
                "worst_case_magnitude": summary.worst_case_magnitude,
                "status": COHERENT if summary.violation_count == 0 else TO_REVIEW,
            }
        )
    fractions = inputs.fractions
    assert fractions is not None
    ranges = {
        f"{name}_{stat}": float(getattr(fractions[:, i], stat)().item())
        for i, name in enumerate(("acetate", "propionate", "butyrate"))
        for stat in ("min", "max")
    }
    ranges["log_total_min"] = float(output[:, 2].min().item())
    ranges["log_total_max"] = float(output[:, 2].max().item())
    return rows, ranges


def run_coherence() -> dict[str, Any]:
    """Recoge las predicciones de las dos fuentes y evalúa las restricciones por fuente."""
    from nutrigraphdt.api import DEMO_RUNS

    catalog, catalog_skipped = catalog_predictions(DEMO_RUNS["synthetic"].engine())
    twin, twin_skipped = twin_predictions(DEMO_RUNS["synthetic_response"].engine())
    sources: dict[str, dict[str, Any]] = {
        "catalog": {"run": "synthetic", "predictions": catalog, "not_estimable": catalog_skipped},
        "twin": {"run": "synthetic_response", "predictions": twin, "not_estimable": twin_skipped},
    }
    out: dict[str, Any] = {"coherence_version": COHERENCE_VERSION, "is_synthetic": True}
    for name, source in sources.items():
        rows, ranges = evaluate(source["predictions"])
        out[name] = {
            "run": source["run"],
            "estimable": len(source["predictions"]),
            "not_estimable": source["not_estimable"],
            "constraints": rows,
            "ranges": ranges,
        }
    out["passed"] = all(
        row["status"] == COHERENT for name in sources for row in out[name]["constraints"]
    )
    return out


__all__ = [
    "COHERENCE_VERSION",
    "COHERENT",
    "NO_SOURCE",
    "TO_REVIEW",
    "Prediction",
    "catalog_predictions",
    "evaluate",
    "prediction",
    "run_coherence",
    "twin_predictions",
]
