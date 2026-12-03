"""Corrida congelada `synthetic_response` (#411): el modelo recupera la dirección de la regla.

Usa `tests/fixtures/api/frozen_runs/synthetic_response/`; requiere los extras `graph` y
`baselines`. Datos sintéticos: la regla es una convención, no un efecto biológico.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")

from nutrigraphdt.api import ESTIMABLE, ScenarioEngine  # noqa: E402
from nutrigraphdt.api.demo import DEMO_RUNS  # noqa: E402
from nutrigraphdt.api.engine import RESPONSE_WARNING  # noqa: E402
from nutrigraphdt.data.synthetic.response import (  # noqa: E402
    RESPONSE_EFFECTS,
    RESPONSE_INPUTS_BY_VARIABLE,
)


@pytest.fixture(scope="module")
def engine() -> ScenarioEngine:
    return DEMO_RUNS["synthetic_response"].engine()


def _predict(engine: ScenarioEngine, variable: str | None = None, value: float = 0.0) -> Any:
    base = engine.loaded.info["sample_ids"]["test"][0]
    intervention = [] if variable is None else [{"variable": variable, "value": value}]
    return engine.predict(
        {"contract_version": "1.0.0", "base_instance": base, "intervention": intervention}
    )


def test_basal_of_a_test_animal_is_estimable_and_labelled(engine: ScenarioEngine) -> None:
    response = _predict(engine)
    assert response.status == ESTIMABLE
    assert response.is_synthetic
    assert RESPONSE_WARNING in response.warnings


@pytest.mark.parametrize("variable", sorted(RESPONSE_EFFECTS))
def test_prediction_moves_in_the_declared_direction(engine: ScenarioEngine, variable: str) -> None:
    spec = RESPONSE_INPUTS_BY_VARIABLE[variable]
    effect = RESPONSE_EFFECTS[variable]
    low, high = _predict(engine, variable, spec.low), _predict(engine, variable, spec.high)
    assert low.status == ESTIMABLE and high.status == ESTIMABLE
    # Solo se comprueban los efectos grandes: el modelo aprende la regla con ruido.
    if abs(effect.log_total) >= 0.12:
        delta = high.log_total - low.log_total
        assert math.copysign(1, delta) == math.copysign(1, effect.log_total)
    for name in ("propionate", "butyrate"):
        size = getattr(effect, name)
        if abs(size) >= 0.15:
            delta = getattr(high.fractions, name) - getattr(low.fractions, name)
            assert math.copysign(1, delta) == math.copysign(1, size)


def test_out_of_sample_fit_is_recorded(engine: ScenarioEngine) -> None:
    import csv

    rows = list(csv.DictReader((engine.run_dir / "metrics.csv").open(encoding="utf-8")))
    r2 = next(
        r
        for r in rows
        if r["split"] == "test" and r["group"] == "all" and r["metric"] == "log_total_r2"
    )
    assert float(r2["average"]) > 0.7
