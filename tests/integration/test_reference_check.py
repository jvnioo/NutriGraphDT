"""Salidas del simulador en los escenarios de referencia (A83, #417).

Corre el catálogo de `configs/scenarios/` con la corrida sintética congelada, exige que cada
escenario cumpla los criterios de A93 y que el registro versionado de
`reports/scenarios/reference_check.json` coincida con la ejecución. También comprueba que
`evaluate` detecta un criterio que no se cumple. Requiere los extras `graph` y `baselines`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")

from nutrigraphdt import api  # noqa: E402
from nutrigraphdt.simulation import (  # noqa: E402
    checkpoint_sha256,
    compare_scenario,
    load_catalog,
    scenario_by_id,
)
from nutrigraphdt.simulation.reference_check import (  # noqa: E402
    CRITERIA,
    ReferenceCheck,
    check_catalog,
    evaluate,
    observed_in_train,
)

REPORT = Path(__file__).resolve().parents[2] / "reports" / "scenarios" / "reference_check.json"
CATALOG = load_catalog()


@pytest.fixture(scope="module")
def engine() -> Any:
    return api.DEMO_RUNS["synthetic"].engine()


@pytest.fixture(scope="module")
def checks(engine: Any) -> tuple[ReferenceCheck, ...]:
    return check_catalog(engine, CATALOG)


def _failed(results: tuple[Any, ...]) -> set[str]:
    return {r.criterion for r in results if not r.passed}


def test_every_reference_scenario_meets_every_criterion(checks: tuple[ReferenceCheck, ...]) -> None:
    assert [c.scenario for c in checks] == [s.id for s in CATALOG]
    for check in checks:
        assert [r.criterion for r in check.criteria] == list(CRITERIA)
        assert check.passed, (check.scenario, [r for r in check.criteria if not r.passed])


def test_versioned_report_matches_the_run(checks: tuple[ReferenceCheck, ...]) -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))

    assert report["passed"] is True
    assert report["is_synthetic"] is True
    assert report["checkpoint_sha256"] == checkpoint_sha256(api.DEMO_RUNS["synthetic"].run_dir)
    assert [s["scenario"] for s in report["scenarios"]] == [c.scenario for c in checks]
    for saved, check in zip(report["scenarios"], checks, strict=True):
        assert saved["status"] == check.status == saved["expected_status"]
        assert saved["passed"] is True
        assert set(saved["differences"]) == set(check.differences)
        for quantity, value in check.differences.items():
            assert math.isclose(saved["differences"][quantity], value, abs_tol=1e-5)


def test_extrapolated_inputs_are_the_ones_outside_the_train(engine: Any) -> None:
    assert observed_in_train(engine, "diet.composition.crude_protein", 215.0)
    assert not observed_in_train(engine, "diet.composition.crude_protein", 270.0)
    assert not observed_in_train(engine, "diet.composition.crude_protein", 195.0)
    assert observed_in_train(engine, "additive.dose", 1.0e9)


def test_evaluate_reports_a_wrong_status(engine: Any) -> None:
    scenario = scenario_by_id("additive-dose-control")
    comparison = compare_scenario(engine, scenario.request())
    wrong = scenario.model_copy(update={"expected_status": "estimable"})
    sha = checkpoint_sha256(engine.run_dir)

    assert _failed(
        evaluate(wrong, comparison, checkpoint=sha, observed={"additive.dose": False})
    ) == {"C1"}


def test_evaluate_reports_a_wrong_checkpoint_and_a_missing_extrapolation_warning(
    engine: Any,
) -> None:
    scenario = scenario_by_id("crude-protein-270")
    comparison = compare_scenario(engine, scenario.request())
    variable = "diet.composition.crude_protein"

    assert _failed(
        evaluate(scenario, comparison, checkpoint="0" * 64, observed={variable: False})
    ) == {"C2"}
    sha = checkpoint_sha256(engine.run_dir)
    assert _failed(evaluate(scenario, comparison, checkpoint=sha, observed={variable: True})) == {
        "C7"
    }


def test_evaluate_reports_a_nonzero_null_intervention(engine: Any) -> None:
    scenario = scenario_by_id("crude-protein-270")
    comparison = compare_scenario(engine, scenario.request())
    as_null = scenario.model_copy(update={"null_intervention": True})
    sha = checkpoint_sha256(engine.run_dir)

    results = evaluate(
        as_null, comparison, checkpoint=sha, observed={"diet.composition.crude_protein": False}
    )
    assert _failed(results) == {"C5"}
