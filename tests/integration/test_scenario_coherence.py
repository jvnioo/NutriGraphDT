"""Coherencia bioquímica de las salidas de los escenarios (A84, #418).

Exige que las predicciones estimables de la plataforma cumplan las restricciones activas y que el
registro versionado `reports/scenarios/coherence.json` coincida con la ejecución. Comprueba también
que la evaluación detecta una violación de la cota de D-06. Requiere los extras `graph` y
`baselines`.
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

from nutrigraphdt.simulation.coherence import (  # noqa: E402
    COHERENT,
    TO_REVIEW,
    Prediction,
    evaluate,
    run_coherence,
)

REPORT = Path(__file__).resolve().parents[2] / "reports" / "scenarios" / "coherence.json"


@pytest.fixture(scope="module")
def result() -> dict[str, Any]:
    return run_coherence()


def test_platform_predictions_meet_every_active_constraint(result: dict[str, Any]) -> None:
    assert result["passed"] is True
    assert result["is_synthetic"] is True
    for source in ("catalog", "twin"):
        names = {row["constraint"] for row in result[source]["constraints"]}
        assert "d06.hydrogen.propionate_bound" in names
        assert "structural.simplex_closure" in names
        assert all(row["status"] == COHERENT for row in result[source]["constraints"])
    assert result["catalog"]["estimable"] > 0 and result["twin"]["estimable"] > 0


def test_versioned_report_matches_the_run(result: dict[str, Any]) -> None:
    saved = json.loads(REPORT.read_text(encoding="utf-8"))

    assert saved["passed"] is True
    assert {f["status"] for f in saved["findings"]} <= {COHERENT, TO_REVIEW, "sin fuente"}
    assert all(f["source"] for f in saved["findings"])
    for source in ("catalog", "twin"):
        assert saved[source]["estimable"] == result[source]["estimable"]
        assert saved[source]["not_estimable"] == result[source]["not_estimable"]
        for key, value in result[source]["ranges"].items():
            assert math.isclose(saved[source]["ranges"][key], value, abs_tol=1e-4)


def test_a_propionate_fraction_above_two_thirds_is_flagged() -> None:
    # ln(p/a) = ln 8 y ln(b/a) = 0: p = 0,8.
    bad = Prediction("test", "propionato 0,8", math.log(8.0), 0.0, math.log(80.0))
    ok = Prediction("test", "basal", math.log(0.4), math.log(16 / 60), math.log(80.0))

    rows, ranges = evaluate([ok, bad])
    bound = next(r for r in rows if r["constraint"] == "d06.hydrogen.propionate_bound")
    assert bound["violations"] == 1
    assert bound["status"] == TO_REVIEW
    assert math.isclose(ranges["propionate_max"], 0.8, rel_tol=1e-9)
