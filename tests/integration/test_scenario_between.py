"""Comparación entre escenarios nutricionales (A85, #419).

Requiere los extras `graph` y `baselines`. Datos sintéticos: las diferencias describen al modelo.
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

from nutrigraphdt.simulation import load_catalog  # noqa: E402
from nutrigraphdt.simulation.between import (  # noqa: E402
    PAIRS,
    QUANTITIES,
    compare_pair,
    run_between,
)

REPORT = Path(__file__).resolve().parents[2] / "reports" / "scenarios" / "between.json"


@pytest.fixture(scope="module")
def result() -> dict[str, Any]:
    return run_between()


def test_every_catalog_scenario_has_its_status_and_interval(result: dict[str, Any]) -> None:
    expected = {s.id: s.expected_status for s in load_catalog()}
    assert result["is_synthetic"] is True
    assert {k: v["status"] for k, v in result["scenarios"].items()} == expected
    for row in result["scenarios"].values():
        if row["status"] == "estimable":
            for q in QUANTITIES:
                lo, hi = row["interval"]["bounds"][q]
                assert lo <= row["values"][q] <= hi
        else:
            assert "values" not in row and row["reasons"]


def test_comparisons_carry_no_numbers_when_a_side_is_not_estimable(result: dict[str, Any]) -> None:
    assert [(c["a"], c["b"]) for c in result["comparisons"]] == list(PAIRS)
    for c in result["comparisons"]:
        sides = (result["scenarios"][c["a"]]["status"], result["scenarios"][c["b"]]["status"])
        if "no_estimable" in sides:
            assert c["status"] == "no_estimable" and c["differences"] == {}
        else:
            assert set(c["differences"]) == set(QUANTITIES)


def test_null_interventions_equal_the_basal(result: dict[str, Any]) -> None:
    for c in result["comparisons"]:
        if c["a"].endswith("-null"):
            assert all(v == 0.0 for v in c["differences"].values())


def test_overlap_is_detected() -> None:
    a = {
        "status": "estimable",
        "values": dict.fromkeys(QUANTITIES, 0.5),
        "interval": {"bounds": {q: [0.4, 0.6] for q in QUANTITIES}},
    }
    b = {
        "status": "estimable",
        "values": dict.fromkeys(QUANTITIES, 0.9),
        "interval": {"bounds": {q: [0.8, 1.0] for q in QUANTITIES}},
    }
    out = compare_pair(a, b)
    assert not any(out["overlap"].values())
    assert all(math.isclose(v, -0.4) for v in out["differences"].values())


def test_versioned_report_matches_the_run(result: dict[str, Any]) -> None:
    saved = json.loads(REPORT.read_text(encoding="utf-8"))
    for old, new in zip(saved["comparisons"], result["comparisons"], strict=True):
        assert old["status"] == new["status"]
        assert old["overlap"] == new["overlap"]
        for q, value in new["differences"].items():
            assert math.isclose(old["differences"][q], value, abs_tol=1e-5)
