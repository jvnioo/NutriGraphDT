"""Lógica de la página Gemelo (#412) sobre la corrida congelada `synthetic_response`.

Requiere los extras `graph`, `baselines` y `demo`. Datos sintéticos: la respuesta es la regla
declarada de #411, no un efecto biológico.
"""

from __future__ import annotations

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")
pytest.importorskip("plotly")

from nutrigraphdt.api import ESTIMABLE, ScenarioEngine  # noqa: E402
from nutrigraphdt.api.demo import DEMO_RUNS  # noqa: E402
from nutrigraphdt.data.synthetic.response import RESPONSE_INPUTS  # noqa: E402
from nutrigraphdt.demo import twin, twin_plots  # noqa: E402

FIBER = "diet.composition.crude_fiber"


@pytest.fixture(scope="module")
def engine() -> ScenarioEngine:
    return DEMO_RUNS[twin.TWIN_RUN].engine()


@pytest.fixture(scope="module")
def setup(engine: ScenarioEngine) -> tuple[list[twin.Control], str, dict[str, float]]:
    controls = twin.controls(engine)
    animal = twin.test_animals(engine)[0]
    return controls, animal, twin.base_values(engine, animal, controls)


def test_controls_cover_every_input_grouped_and_within_the_train_range(
    engine: ScenarioEngine, setup: tuple[list[twin.Control], str, dict[str, float]]
) -> None:
    controls, animal, base = setup
    assert {c.variable for c in controls} == {i.variable for i in RESPONSE_INPUTS}
    assert [c.group for c in controls] == sorted(
        (c.group for c in controls), key=list(twin.GROUPS).index
    )
    for control in controls:
        assert control.low < control.high
        assert control.low <= base[control.variable] <= control.high
    assert animal in engine.loaded.info["sample_ids"]["test"]


def test_request_declares_only_the_inputs_that_change(
    setup: tuple[list[twin.Control], str, dict[str, float]],
) -> None:
    _, animal, base = setup
    assert twin.build_request(animal, base, base).intervention == ()
    request = twin.build_request(animal, {**base, FIBER: 60.0}, base)
    assert [(i.variable, i.value) for i in request.intervention] == [(FIBER, 60.0)]
    assert twin.changed({**base, FIBER: 60.0}, base) == [FIBER]


def test_more_fiber_raises_the_predicted_total_and_butyrate(
    engine: ScenarioEngine, setup: tuple[list[twin.Control], str, dict[str, float]]
) -> None:
    _, animal, base = setup
    pair = twin.predict_pair(engine, twin.build_request(animal, {**base, FIBER: 64.0}, base))
    assert pair.estimable
    assert pair.scenario.interval is not None
    rows = {r["key"]: r for r in twin.summary_rows(pair)}
    assert rows["total"]["scenario"] > rows["total"]["basal"]
    assert rows["butyrate"]["share_scenario"] > rows["butyrate"]["share_basal"]
    assert twin_plots.comparison_figure(list(rows.values())).data


def test_basal_pair_has_no_difference(
    engine: ScenarioEngine, setup: tuple[list[twin.Control], str, dict[str, float]]
) -> None:
    _, animal, base = setup
    pair = twin.predict_pair(engine, twin.build_request(animal, base, base), with_interval=False)
    assert pair.basal.status == pair.scenario.status == ESTIMABLE
    for row in twin.summary_rows(pair):
        assert row["scenario"] == pytest.approx(row["basal"])


def test_response_curve_spans_the_range_and_rises_with_fiber(
    engine: ScenarioEngine, setup: tuple[list[twin.Control], str, dict[str, float]]
) -> None:
    controls, animal, base = setup
    fiber = next(c for c in controls if c.variable == FIBER)
    rows = twin.response_curve(engine, animal, base, base, fiber, points=5)
    assert [r["x"] for r in rows] == pytest.approx(
        [fiber.low + (fiber.high - fiber.low) * i / 4 for i in range(5)]
    )
    assert all(r["status"] == ESTIMABLE for r in rows)
    assert rows[-1]["total"] > rows[0]["total"]
    figure = twin_plots.curve_figure(rows, fiber, current=base[FIBER], basal=base[FIBER])
    assert len(figure.data) == 4


def test_sensitivity_ranks_inputs_with_an_effect_above_those_without(
    engine: ScenarioEngine, setup: tuple[list[twin.Control], str, dict[str, float]]
) -> None:
    controls, animal, base = setup
    rows = twin.sensitivity(engine, animal, base, base, controls)
    assert [r["effect"] for r in rows] == sorted((r["effect"] for r in rows), reverse=True)
    effect = {r["variable"]: r["effect"] for r in rows}
    assert effect[FIBER] > effect["diet.composition.crude_fat"]
    assert effect[FIBER] > effect["diet.composition.calcium"]
    assert twin_plots.sensitivity_figure(rows).data
