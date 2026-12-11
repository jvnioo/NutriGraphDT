"""Formato de cifras y motivos que muestra la Web App (Guía de uso, Modelo y datos y Gemelo)."""

from __future__ import annotations

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("streamlit")
pytest.importorskip("plotly")

from nutrigraphdt.demo.pages import guide, model, twin  # noqa: E402


def test_large_doses_are_written_as_powers_of_ten() -> None:
    assert model._number(2e9) == "2 × 10⁹"
    assert model._number(1.5e9) == "1.5 × 10⁹"
    assert model._number(0) == "0"
    assert model._number(183.2) == "183.2"


def test_not_estimable_reasons_name_the_scfa_in_spanish() -> None:
    reason = twin._reason("acetate = 0.51864 fuera de [0.518905, 0.667517]")
    assert reason.startswith("la fracción de acetato = 0.51864")


def test_metric_cells_show_a_dash_where_the_metric_does_not_apply() -> None:
    assert model._format(None) == "—"
    assert model._format(0.91234) == "0.912"
    assert model._format("R² de ln T") == "R² de ln T"


def test_guide_offers_the_versioned_manual() -> None:
    assert guide.MANUAL_PDF.is_file()
    assert guide.MANUAL_PDF.read_bytes().startswith(b"%PDF")
