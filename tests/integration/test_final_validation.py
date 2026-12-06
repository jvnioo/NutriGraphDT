"""Validación final del modelo de entrega (A121, #424).

Corre `run_final_validation` con las corridas congeladas y exige que se reproduzca, que recupere la
dirección de la regla declarada y que el catálogo dé el estado esperado; compara con el registro
versionado de `reports/validation/final_model.json`. Requiere los extras `graph` y `baselines`.
"""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")

from nutrigraphdt.final_validation import (  # noqa: E402
    D1_BASELINE_METRICS,
    D1_GNN_METRICS,
    d1_exploratory,
    run_final_validation,
)

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports" / "validation" / "final_model.json"


@pytest.fixture(scope="module")
def result() -> dict[str, Any]:
    return run_final_validation()


def _script() -> Any:
    spec = importlib.util.spec_from_file_location(
        "validate_final_model", ROOT / "scripts" / "validate_final_model.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_delivery_model_reproduces_and_recovers_the_rule(result: dict[str, Any]) -> None:
    synthetic = result["synthetic"]

    assert result["passed"] is True
    assert synthetic["is_synthetic"] is True
    assert synthetic["reproduction"]["passed"]
    assert synthetic["fit"]["fraction_r2"] > 0.7
    assert len(synthetic["rule_recovery"]) == 8
    for row in synthetic["rule_recovery"]:
        assert row["direction_ok"], row["variable"]
        assert row["estimable_pairs"] > row["animals"] // 2


def test_catalog_scenarios_give_the_expected_status(result: dict[str, Any]) -> None:
    scenarios = result["synthetic"]["scenarios"]
    assert {s["scenario"] for s in scenarios} >= {"basal", "additive-dose-control"}
    assert all(s["passed"] for s in scenarios)


def test_d1_is_labelled_exploratory_and_read_from_the_versioned_reports(
    result: dict[str, Any],
) -> None:
    assert result["d1"]["is_exploratory"] is True
    families = {m["family"] for m in result["d1"]["models"]}
    assert families == {"gnn", "baseline"}
    assert result["d1"]["models"] == d1_exploratory(
        {"gnn": D1_GNN_METRICS, "baseline": D1_BASELINE_METRICS}
    )


def test_versioned_report_matches_the_run(result: dict[str, Any]) -> None:
    saved = json.loads(REPORT.read_text(encoding="utf-8"))

    assert saved["passed"] is True
    assert saved["synthetic"]["delivery_run_id"] == result["synthetic"]["delivery_run_id"]
    assert saved["d1"] == json.loads(json.dumps(result["d1"]))
    for old, new in zip(
        saved["synthetic"]["rule_recovery"], result["synthetic"]["rule_recovery"], strict=True
    ):
        assert old["variable"] == new["variable"]
        assert old["estimable_pairs"] == new["estimable_pairs"]
        for key, value in new["recovered"].items():
            assert math.isclose(old["recovered"][key], value, abs_tol=1e-4)


def test_report_lists_deviations_with_their_explanation(result: dict[str, Any]) -> None:
    script = _script()
    found = script.deviations(result)
    markdown = script.to_markdown(result)

    assert all(why for _, why in found)
    assert "exploratorio" in markdown.lower()
    assert "Datos sintéticos" in markdown
    for what, _ in found:
        assert what in markdown
