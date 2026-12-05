"""Robustez del motor de escenarios ante entradas incompletas y extremas (A129, #425).

Cada prueba es un caso `ROB-NN` de `docs/process/e2e-cases.md` (sección «Robustez»). Usa la
corrida congelada `synthetic_response`, la de la página Gemelo, y un animal de su test. La
propiedad que se comprueba en todos los casos: una entrada inválida se rechaza con
`ScenarioContractError` y un mensaje que nombra la variable; una entrada válida da una respuesta
del contrato, y si es `no_estimable` no lleva números. Nunca otra excepción ni un número fuera del
soporte.

Sin red ni `data/raw/`. Requiere los extras `graph` y `baselines`.
"""

from __future__ import annotations

import dataclasses
import math
import socket
from collections.abc import Iterator
from typing import Any

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")

from nutrigraphdt.api import (  # noqa: E402
    API_CONTRACT_VERSION,
    DEMO_RUNS,
    MODEL_FLOAT_MAX,
    NON_FINITE_REASON,
    ScenarioContractError,
    ScenarioEngine,
    ScenarioResponse,
)
from nutrigraphdt.demo import twin  # noqa: E402

ANIMAL = "synthetic:sample:0101"
"""Primer animal del test de `synthetic_response` (el que abre la página Gemelo)."""
NUMERIC = (
    "additive.dose",
    "diet.composition.calcium",
    "diet.composition.crude_fat",
    "diet.composition.crude_fiber",
    "diet.composition.crude_protein",
    "diet.composition.metabolizable_energy",
    "diet.composition.total_phosphorus",
    "host.covariates.age_days",
    "host.covariates.body_weight_g",
)
"""Vocabulario de la corrida: todas sus variables son numéricas."""


@pytest.fixture(autouse=True)
def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("las pruebas de la plataforma no usan red")

    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture(scope="module")
def engine() -> Iterator[ScenarioEngine]:
    yield DEMO_RUNS["synthetic_response"].engine()


def _request(*changes: tuple[str, Any], base: str = ANIMAL) -> dict[str, Any]:
    return {
        "contract_version": API_CONTRACT_VERSION,
        "base_instance": base,
        "intervention": [{"variable": v, "value": x} for v, x in changes],
    }


def _assert_sound(engine: ScenarioEngine, response: ScenarioResponse) -> None:
    """Una respuesta válida: sin números si no es estimable; dentro del soporte si lo es."""
    assert response.status in {"estimable", "no_estimable"}
    if response.status == "no_estimable":
        assert response.fractions is None
        assert response.log_total is None
        assert response.interval is None
        assert response.reasons
        return
    assert response.fractions is not None and response.log_total is not None
    assert math.isfinite(response.log_total)
    for name, bounds in engine.support_ref.interval.items():
        assert bounds.lower <= getattr(response.fractions, name) <= bounds.upper


def test_rob_00_vocabulary_is_the_expected_one(engine: ScenarioEngine) -> None:
    assert tuple(sorted(engine.base.variables)) == NUMERIC
    assert twin.test_animals(engine)[0] == ANIMAL


# -- entradas incompletas --------------------------------------------------------


@pytest.mark.parametrize(
    ("request_data", "match"),
    [
        ({"base_instance": ANIMAL, "intervention": []}, "contract_version"),
        ({"contract_version": API_CONTRACT_VERSION}, "base_instance"),
        (_request(base=""), "base_instance"),
        (_request() | {"intervention": None}, "intervention"),
        (_request() | {"intervention": [{"value": 1.0}]}, "variable"),
        (_request() | {"intervention": [{"variable": "additive.dose"}]}, "value"),
        (_request(("additive.dose", None)), "value"),
        (None, "petición"),
        ("synthetic:sample:0101", "petición"),
    ],
    ids=[
        "sin-version",
        "sin-animal",
        "animal-vacio",
        "intervencion-nula",
        "item-sin-variable",
        "item-sin-valor",
        "valor-nulo",
        "peticion-nula",
        "peticion-texto",
    ],
)
def test_rob_01_incomplete_requests_are_rejected_with_the_missing_field(
    engine: ScenarioEngine, request_data: Any, match: str
) -> None:
    with pytest.raises(ScenarioContractError, match=match):
        engine.predict(request_data)


def test_rob_02_missing_intervention_is_the_basal_scenario(engine: ScenarioEngine) -> None:
    implicit = engine.predict({"contract_version": API_CONTRACT_VERSION, "base_instance": ANIMAL})

    assert implicit == engine.predict(_request())
    _assert_sound(engine, implicit)


@pytest.mark.parametrize("base", ["synthetic:sample:9999", "   ", "SAMEA112904810"])
def test_rob_03_unknown_base_animal_is_rejected(engine: ScenarioEngine, base: str) -> None:
    with pytest.raises(ScenarioContractError, match="no existe"):
        engine.predict(_request(base=base))


@pytest.mark.parametrize("variable", ["host.covariates.sex", "taxon.abundance", "diet.name"])
def test_rob_04_variables_outside_the_run_vocabulary_are_rejected(
    engine: ScenarioEngine, variable: str
) -> None:
    with pytest.raises(ScenarioContractError, match="no es una variable declarada"):
        engine.predict(_request((variable, 1.0)))


# -- tipos y valores inválidos ---------------------------------------------------


@pytest.mark.parametrize("value", [True, "1e9", "alto"], ids=["bool", "texto-numerico", "texto"])
def test_rob_05_non_numeric_values_are_rejected(engine: ScenarioEngine, value: Any) -> None:
    with pytest.raises(ScenarioContractError, match="se esperaba un número"):
        engine.predict(_request(("additive.dose", value)))


@pytest.mark.parametrize("value", [[1.0], {"x": 1.0}], ids=["lista", "objeto"])
def test_rob_05b_non_scalar_values_are_rejected(engine: ScenarioEngine, value: Any) -> None:
    with pytest.raises(ScenarioContractError, match="value"):
        engine.predict(_request(("additive.dose", value)))


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
def test_rob_06_non_finite_values_are_rejected(engine: ScenarioEngine, value: float) -> None:
    with pytest.raises(ScenarioContractError, match="finito"):
        engine.predict(_request(("diet.composition.crude_fiber", value)))


@pytest.mark.parametrize("variable", NUMERIC)
def test_rob_07_negative_values_are_rejected(engine: ScenarioEngine, variable: str) -> None:
    with pytest.raises(ScenarioContractError, match=f"{variable}: .* no puede ser negativo"):
        engine.predict(_request((variable, -1.0)))


@pytest.mark.parametrize(
    "variable", [v for v in NUMERIC if v.startswith("diet.") and "energy" not in v]
)
def test_rob_08_mass_fractions_above_one_kilogram_are_rejected(
    engine: ScenarioEngine, variable: str
) -> None:
    with pytest.raises(ScenarioContractError, match="supera 1000 g/kg"):
        engine.predict(_request((variable, 1000.5)))


@pytest.mark.parametrize("variable", NUMERIC)
@pytest.mark.parametrize("value", [1e39, 1.7e308, 10**400], ids=["1e39", "1.7e308", "10^400"])
def test_rob_09_values_the_model_cannot_represent_are_rejected(
    engine: ScenarioEngine, variable: str, value: float
) -> None:
    """Regresión de A129 (#425): antes salía un `RuntimeError` u `OverflowError` de PyTorch."""
    with pytest.raises(ScenarioContractError, match=f"{variable}: .*rango numérico"):
        engine.predict(_request((variable, value)))


def test_rob_09b_the_float32_bound_itself_is_accepted(engine: ScenarioEngine) -> None:
    response = engine.predict(_request(("additive.dose", MODEL_FLOAT_MAX)))

    _assert_sound(engine, response)


# -- extremos representables -----------------------------------------------------


def test_rob_10_a_non_finite_model_output_is_not_estimable(engine: ScenarioEngine) -> None:
    """Regresión de A129 (#425): energía de 3e38 MJ/kg: log-razones NaN y un `ValueError`."""
    response = engine.predict(
        _request(("diet.composition.metabolizable_energy", 3.0e38)), with_interval=True
    )

    assert response.status == "no_estimable"
    assert response.reasons == (NON_FINITE_REASON,)
    _assert_sound(engine, response)


EXTREMES = (0.0, 1e-9, 1000.0, 1e6, 1e12, 1e30, 3.0e38)


@pytest.mark.parametrize("variable", NUMERIC)
def test_rob_11_every_extreme_value_gets_a_sound_answer(
    engine: ScenarioEngine, variable: str
) -> None:
    """Barrido: cada valor extremo se rechaza con un error claro o da una respuesta válida."""
    for value in EXTREMES:
        try:
            response = engine.predict(_request((variable, value)), with_interval=True)
        except ScenarioContractError as error:
            assert all(p.startswith(variable) for p in error.problems), error.problems
            continue
        _assert_sound(engine, response)
        low, high = engine.train_coverage[variable]
        if response.status == "estimable" and not low <= value <= high:
            assert any("no se observó en el train" in w for w in response.warnings)
        if response.status == "estimable":
            assert response.interval is not None


@pytest.mark.parametrize("corner", ["zero", "low", "high"])
def test_rob_12_all_inputs_at_once_at_an_extreme_get_a_sound_answer(
    engine: ScenarioEngine, corner: str
) -> None:
    controls = twin.controls(engine)
    values = {c.variable: {"zero": 0.0, "low": c.low, "high": c.high}[corner] for c in controls}

    response = engine.predict(_request(*values.items()), with_interval=True)

    _assert_sound(engine, response)


def test_rob_13_inputs_inside_the_slider_ranges_can_be_not_estimable(
    engine: ScenarioEngine,
) -> None:
    """Todas las entradas en su máximo de entrenamiento salen del soporte: la app lo muestra."""
    controls = twin.controls(engine)

    response = engine.predict(_request(*((c.variable, c.high) for c in controls)))

    assert response.status == "no_estimable"
    assert any("fuera de" in r for r in response.reasons)


# -- lógica de la página Gemelo --------------------------------------------------


def test_rob_14_twin_logic_handles_not_estimable_points(engine: ScenarioEngine) -> None:
    controls = twin.controls(engine)
    base = twin.base_values(engine, ANIMAL, controls)
    fiber = next(c for c in controls if c.variable == "diet.composition.crude_fiber")
    wide = dataclasses.replace(fiber, low=0.0, high=1000.0)

    curve = twin.response_curve(engine, ANIMAL, base, base, wide, points=3)
    high = {c.variable: c.high for c in controls}
    pair = twin.predict_pair(engine, twin.build_request(ANIMAL, high, base), with_interval=False)
    ranking = twin.sensitivity(engine, ANIMAL, base, base, [wide])

    assert [row["status"] for row in curve][-1] == "no_estimable"
    assert all("total" not in row for row in curve if row["status"] == "no_estimable")
    assert not pair.estimable
    assert twin.summary_rows(pair) == []
    assert ranking[0]["estimable"] is False and "total_low" not in ranking[0]


def test_rob_15_twin_request_ignores_inputs_the_animal_does_not_have() -> None:
    request = twin.build_request(ANIMAL, {"diet.composition.crude_fiber": 30.0, "x.y": 1.0}, {})

    assert request.intervention == ()


def test_rob_16_control_clamp_keeps_values_in_the_training_range(engine: ScenarioEngine) -> None:
    for control in twin.controls(engine):
        assert control.clamp(-1e300) == control.low
        assert control.clamp(1e300) == control.high
