"""Cohorte sintética con respuesta declarada (#411): determinismo, rangos y la regla."""

from __future__ import annotations

import math

import pytest

from nutrigraphdt.data.synthetic.export import find_dataset_errors
from nutrigraphdt.data.synthetic.response import (
    BASE_FRACTIONS,
    BASE_TOTAL,
    RESPONSE_COHORT_ID,
    RESPONSE_EFFECTS,
    RESPONSE_INPUTS,
    SCFA_CHEMICAL_IDS,
    build_response_cohort,
    sample_inputs,
    scfa_response,
)


def _shares(values: tuple[float, float, float]) -> tuple[float, float, float]:
    total = sum(values)
    return values[0] / total, values[1] / total, values[2] / total


def test_center_of_every_range_gives_the_base_composition() -> None:
    values = scfa_response({})
    assert sum(values) == pytest.approx(BASE_TOTAL)
    assert _shares(values) == pytest.approx(BASE_FRACTIONS)


@pytest.mark.parametrize("variable", sorted(RESPONSE_EFFECTS))
def test_each_effect_moves_the_response_in_its_declared_direction(variable: str) -> None:
    spec = next(i for i in RESPONSE_INPUTS if i.variable == variable)
    effect = RESPONSE_EFFECTS[variable]
    low, high = scfa_response({variable: spec.low}), scfa_response({variable: spec.high})
    assert math.log(sum(high) / sum(low)) == pytest.approx(2 * effect.log_total)
    logit = [
        math.log(h[i] / h[0]) - math.log(lo[i] / lo[0]) for h, lo in [(high, low)] for i in (1, 2)
    ]
    assert logit == pytest.approx([2 * effect.propionate, 2 * effect.butyrate])


def test_inputs_without_effect_do_not_change_the_response() -> None:
    for spec in RESPONSE_INPUTS:
        if spec.variable not in RESPONSE_EFFECTS:
            assert scfa_response({spec.variable: spec.high}) == pytest.approx(scfa_response({}))


def test_sampled_inputs_are_deterministic_and_inside_their_range() -> None:
    assert sample_inputs(7) == sample_inputs(7)
    assert sample_inputs(7) != sample_inputs(8)
    for seed in range(1, 51):
        for spec in RESPONSE_INPUTS:
            assert spec.low <= sample_inputs(seed)[spec.variable] <= spec.high


def test_cohort_is_valid_deterministic_and_carries_the_sampled_inputs() -> None:
    cohort = build_response_cohort(6, first_seed=1)
    assert find_dataset_errors(cohort) == []
    assert cohort.metadata["dataset_id"] == RESPONSE_COHORT_ID
    assert cohort == build_response_cohort(6, first_seed=1)

    graph_id = sorted(i.graph_id for i in cohort.instances)[2]
    inputs = sample_inputs(3)
    nodes = [n for n in cohort.nodes if n.graph_id == graph_id]
    diet = next(n for n in nodes if n.node_type == "diet")
    fiber = next(c for c in diet.attributes["composition"] if c["component_id"] == "crude_fiber")
    assert fiber["value"] == inputs["diet.composition.crude_fiber"]
    additive = next(n for n in nodes if n.node_type == "additive")
    assert additive.attributes["dose"] == inputs["additive.dose"]
    host = next(n for n in nodes if n.node_type == "host")
    assert host.attributes["covariates"]["age_days"] == int(inputs["host.covariates.age_days"])

    metabolites = {n.attributes["chemical_id"]: n for n in nodes if n.node_type == "metabolite"}
    outputs = {o.target_id: o.value for o in cohort.outputs if o.graph_id == graph_id}
    for chemical_id in SCFA_CHEMICAL_IDS:
        node = metabolites[chemical_id]
        assert outputs[node.node_id] == node.attributes["concentration"]


def test_fiber_and_butyrate_share_move_together_in_the_cohort() -> None:
    cohort = build_response_cohort(40, first_seed=1)
    by_graph: dict[str, list[float]] = {}
    for output in sorted(cohort.outputs, key=lambda o: (o.graph_id, o.target_id)):
        by_graph.setdefault(output.graph_id, []).append(output.value)
    seeds = range(1, 41)
    fiber = [sample_inputs(s)["diet.composition.crude_fiber"] for s in seeds]
    butyrate = [v[2] / sum(v) for _, v in sorted(by_graph.items())]
    mean_f, mean_b = sum(fiber) / 40, sum(butyrate) / 40
    cov = sum((f - mean_f) * (b - mean_b) for f, b in zip(fiber, butyrate, strict=True))
    assert cov > 0
