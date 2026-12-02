"""Prueba de humo del flujo completo (A136-P2, #380).

Corre `run_smoke` en un directorio temporal (unos segundos en CPU): cohorte sintética, corrida
corta, escenario de referencia y la Web App (AppTest y `streamlit run` sin navegador). Requiere
los extras `graph`, `baselines` y `demo`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")
pytest.importorskip("streamlit")
pytest.importorskip("plotly")

from nutrigraphdt import smoke  # noqa: E402


@pytest.fixture(scope="module")
def record(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    return smoke.run_smoke(work_dir=tmp_path_factory.mktemp("smoke"), log=lambda _: None)


def test_every_step_passes(record: dict[str, Any]) -> None:
    assert list(record["steps"]) == ["datos", "modelo", "simulación", "app"]
    failed = [name for name, step in record["steps"].items() if not step["ok"]]
    assert not failed, record["steps"]
    assert record["passed"]


def test_data_and_short_run(record: dict[str, Any]) -> None:
    data, model = record["steps"]["datos"], record["steps"]["modelo"]
    assert data["n_animals"] == smoke.N_ANIMALS
    assert "ERROR" not in data["findings"]
    assert model["n_animals"]["test"] == smoke.TEST_ANIMALS
    assert model["checkpoint"]


def test_reference_scenario_is_labelled_synthetic(record: dict[str, Any]) -> None:
    simulation = record["steps"]["simulación"]
    assert simulation["scenario"] == smoke.REFERENCE_SCENARIO
    assert simulation["status"] == simulation["expected"]
    assert simulation["is_synthetic"]
    assert "no un efecto causal" in record["note"]


def test_app_opens(record: dict[str, Any]) -> None:
    app = record["steps"]["app"]
    assert app["script"]["exceptions"] == []
    assert app["script"]["synthetic_label"]
    assert app["server"]["health"] == "ok" and app["server"]["page_served"]


def test_report_is_written(record: dict[str, Any], tmp_path: Path) -> None:
    smoke.write_smoke_report(record, tmp_path)
    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "Datos sintéticos" in report
    assert "**Resultado:** pasa" in report
    assert (tmp_path / "results.json").is_file()
