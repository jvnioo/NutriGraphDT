"""Validación final del modelo de entrega (A121, #424).

Junta en un registro, rotulado por fuente de datos:

1. **Modelo de entrega, datos sintéticos.** La corrida congelada `synthetic_response`, la de la
   página Gemelo (#411):

   - *Reproducción:* el motor vuelve a predecir los animales de test y se compara con las
     predicciones congeladas de la corrida (`predictions.csv`).
   - *Ajuste fuera de muestra:* las métricas de test de la corrida (`metrics.csv`).
   - *Recuperación de la regla:* para cada animal de test y cada entrada, la predicción con la
     entrada en el mínimo y en el máximo de su rango, con el resto fijo. La diferencia de `ln T` y
     de los logits `ln(propionato/acetato)` y `ln(butirato/acetato)` se compara con la de la regla
     declarada (`2·β`, porque la entrada estandarizada va de −1 a 1).

2. **Escenarios del catálogo, datos sintéticos.** Los escenarios de `configs/scenarios/` con la
   corrida `synthetic` (la del catálogo), con `compare_scenario`: estado obtenido frente al
   esperado y diferencias.

3. **D1 (HoloFood), exploratorio.** Las métricas de validación cruzada por corral (#139) de los
   reportes versionados de #142 (GNN) y de los baselines composicionales. No se reentrena: D1 no
   es fuente de la entrega (#296) y su corrida tarda horas.

**Datos sintéticos.** La regla de `synthetic_response` es una convención para demostrar la
plataforma; recuperar sus coeficientes muestra que el modelo aprende lo que hay en los datos, no
un efecto biológico. Los targets de la cohorte del catálogo no dependen de la dieta (DS-01).
"""

from __future__ import annotations

import csv
import math
import platform
import statistics
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Final

from nutrigraphdt.api.contract import API_CONTRACT_VERSION, ESTIMABLE, ScenarioResponse

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
FINAL_VALIDATION_VERSION: Final[str] = "1.0.0"

DELIVERY_RUN: Final[str] = "synthetic_response"
"""Corrida de la página Gemelo: el modelo de entrega."""
CATALOG_RUN: Final[str] = "synthetic"
"""Corrida que responde el catálogo de escenarios de referencia."""

D1_GNN_METRICS: Final[Path] = REPO_ROOT / "reports" / "gnn" / "d1_composition" / "metrics.csv"
D1_BASELINE_METRICS: Final[Path] = (
    REPO_ROOT / "reports" / "baselines" / "d1_composition" / "metrics.csv"
)
D1_METRICS: Final[tuple[str, ...]] = ("fraction_r2", "fraction_mae_pp", "log_total_r2")
"""Métricas de D1 que se informan (media y desviación entre folds de la CV por corral)."""

REPRODUCTION_TOLERANCE: Final[float] = 1e-4
"""Diferencia máxima admitida entre la predicción del motor y la congelada (`float32`)."""
RULE_SIGN_THRESHOLD: Final[float] = 0.12
"""Solo se exige la dirección de los efectos de la regla con `|β| ≥` este valor, como en
`tests/integration/test_response_run.py`."""

PREVIOUS: Final[dict[str, float]] = {
    "response_fraction_r2": 0.92,
    "response_log_total_r2": 0.92,
    "response_reconstructed_r2": 0.88,
}
"""Cifras publicadas en `docs/synthetic-dataset/response-cohort.md` (#411), redondeadas."""


def _logits(response: ScenarioResponse) -> tuple[float, float, float]:
    assert response.fractions is not None and response.log_total is not None
    f = response.fractions
    return (
        float(response.log_total),
        math.log(f.propionate / f.acetate),
        math.log(f.butyrate / f.acetate),
    )


def _request(sample_id: str, intervention: Sequence[tuple[str, float]] = ()) -> dict[str, Any]:
    return {
        "contract_version": API_CONTRACT_VERSION,
        "base_instance": sample_id,
        "intervention": [{"variable": v, "value": x} for v, x in intervention],
    }


def reproduction(engine: Any) -> dict[str, Any]:
    """Predicción basal del motor en cada animal de test frente a `predictions.csv`."""
    frozen: dict[str, tuple[float, float, float]] = {}
    with (engine.run_dir / "predictions.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            frozen[row["sample_id"]] = (
                float(row["log_total"]),
                float(row["z1"]),
                float(row["z2"]),
            )
    test_ids = sorted(engine.loaded.info["sample_ids"]["test"])
    worst = 0.0
    for sample_id in test_ids:
        response = engine.predict(_request(sample_id))
        if response.status != ESTIMABLE:
            raise AssertionError(f"el basal de {sample_id} no es estimable")
        worst = max(
            worst,
            *(abs(a - b) for a, b in zip(_logits(response), frozen[sample_id], strict=True)),
        )
    return {
        "animals": len(test_ids),
        "max_abs_difference": worst,
        "tolerance": REPRODUCTION_TOLERANCE,
        "passed": worst <= REPRODUCTION_TOLERANCE,
    }


def recorded_fit(run_dir: Path) -> dict[str, float]:
    """Métricas de test (`group == "all"`) de la corrida congelada, promedio de los AGCC."""
    fit: dict[str, float] = {}
    with (run_dir / "metrics.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["split"] == "test" and row["group"] == "all":
                fit[row["metric"]] = float(row["average"])
    return fit


def rule_recovery(engine: Any) -> list[dict[str, Any]]:
    """Efecto recuperado de cada entrada frente al declarado en la regla.

    Para cada animal de test, la entrada va al mínimo y al máximo de su rango de muestreo con el
    resto fijo. Se promedian las diferencias de los pares estimables.
    """
    from nutrigraphdt.data.synthetic.response import RESPONSE_EFFECTS, RESPONSE_INPUTS, ScfaEffect

    test_ids = sorted(engine.loaded.info["sample_ids"]["test"])
    rows: list[dict[str, Any]] = []
    for spec in RESPONSE_INPUTS:
        effect = RESPONSE_EFFECTS.get(spec.variable, ScfaEffect())
        declared = (2 * effect.log_total, 2 * effect.propionate, 2 * effect.butyrate)
        deltas: list[tuple[float, float, float]] = []
        for sample_id in test_ids:
            low = engine.predict(_request(sample_id, [(spec.variable, spec.low)]))
            high = engine.predict(_request(sample_id, [(spec.variable, spec.high)]))
            if low.status != ESTIMABLE or high.status != ESTIMABLE:
                continue
            deltas.append(
                tuple(h - lo for h, lo in zip(_logits(high), _logits(low), strict=True))  # type: ignore[arg-type]
            )
        recovered = (
            tuple(statistics.fmean(d[i] for d in deltas) for i in range(3)) if deltas else None
        )
        signs_ok = recovered is not None and all(
            abs(beta) < RULE_SIGN_THRESHOLD or math.copysign(1, rec) == math.copysign(1, beta)
            for beta, rec in zip(
                (effect.log_total, effect.propionate, effect.butyrate), recovered, strict=True
            )
        )
        rows.append(
            {
                "variable": spec.variable,
                "label": spec.label,
                "estimable_pairs": len(deltas),
                "animals": len(test_ids),
                "declared": dict(
                    zip(("log_total", "logit_propionate", "logit_butyrate"), declared, strict=True)
                ),
                "recovered": (
                    dict(
                        zip(
                            ("log_total", "logit_propionate", "logit_butyrate"),
                            recovered,
                            strict=True,
                        )
                    )
                    if recovered is not None
                    else None
                ),
                "direction_ok": signs_ok,
            }
        )
    return rows


def catalog_scenarios(engine: Any) -> list[dict[str, Any]]:
    """Escenarios del catálogo con la corrida `synthetic`: estado y diferencias."""
    from nutrigraphdt.simulation import compare_scenario, load_catalog

    rows: list[dict[str, Any]] = []
    for scenario in load_catalog():
        comparison = compare_scenario(engine, scenario.request())
        rows.append(
            {
                "scenario": scenario.id,
                "expected_status": scenario.expected_status,
                "status": comparison.status,
                "passed": comparison.status == scenario.expected_status,
                "differences": {d.quantity: d.difference for d in comparison.differences},
            }
        )
    return rows


def d1_exploratory(paths: Mapping[str, Path] | None = None) -> list[dict[str, Any]]:
    """Métricas de CV por corral de D1 (media y desviación entre folds), por modelo."""
    sources = paths or {"gnn": D1_GNN_METRICS, "baseline": D1_BASELINE_METRICS}
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for family, path in sources.items():
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row["split"] != "cv" or row["group"] != "all":
                    continue
                for metric in D1_METRICS:
                    for stat in ("mean", "std"):
                        if row["metric"] == f"{metric}_{stat}":
                            entry = rows.setdefault(
                                (family, row["model"]), {"family": family, "model": row["model"]}
                            )
                            entry[f"{metric}_{stat}"] = float(row["average"])
    return sorted(rows.values(), key=lambda r: (r["family"], -r.get("fraction_r2_mean", -math.inf)))


def environment() -> dict[str, str]:
    found = {"python": platform.python_version()}
    for name in ("torch", "torch_geometric", "pydantic"):
        try:
            module = __import__(name)
            found[name] = str(getattr(module, "__version__", "?"))
        except ImportError:
            found[name] = "no instalado"
    return found


def run_final_validation() -> dict[str, Any]:
    """Corre las tres evaluaciones y devuelve el registro (sin escribirlo)."""
    from nutrigraphdt.api import DEMO_RUNS

    delivery = DEMO_RUNS[DELIVERY_RUN].engine()
    catalog = DEMO_RUNS[CATALOG_RUN].engine()
    reproduced = reproduction(delivery)
    recovery = rule_recovery(delivery)
    scenarios = catalog_scenarios(catalog)
    return {
        "final_validation_version": FINAL_VALIDATION_VERSION,
        "environment": environment(),
        "synthetic": {
            "is_synthetic": True,
            "delivery_run": DELIVERY_RUN,
            "delivery_run_id": delivery.model_ref.run_id,
            "reproduction": reproduced,
            "fit": recorded_fit(delivery.run_dir),
            "rule_recovery": recovery,
            "catalog_run": CATALOG_RUN,
            "catalog_run_id": catalog.model_ref.run_id,
            "scenarios": scenarios,
        },
        "d1": {"is_exploratory": True, "models": d1_exploratory()},
        "previous": PREVIOUS,
        "passed": reproduced["passed"]
        and all(r["direction_ok"] for r in recovery)
        and all(s["passed"] for s in scenarios),
    }


__all__ = [
    "CATALOG_RUN",
    "D1_BASELINE_METRICS",
    "D1_GNN_METRICS",
    "DELIVERY_RUN",
    "FINAL_VALIDATION_VERSION",
    "PREVIOUS",
    "REPRODUCTION_TOLERANCE",
    "RULE_SIGN_THRESHOLD",
    "catalog_scenarios",
    "d1_exploratory",
    "recorded_fit",
    "reproduction",
    "rule_recovery",
    "run_final_validation",
]
