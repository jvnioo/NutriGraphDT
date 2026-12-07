"""Los criterios de interpretación citan textualmente las advertencias de la plataforma (A86, #420).

Si un texto cambia en el código, `docs/models/interpretation-criteria.md` debe cambiar con él.
"""

from __future__ import annotations

from pathlib import Path

from nutrigraphdt.api.contract import CAUSAL_WARNING, SYNTHETIC_WARNING
from nutrigraphdt.api.engine import (
    BASAL_WARNING,
    COVERAGE_WARNING,
    IN_TRAIN_WARNING,
    RESPONSE_WARNING,
)
from nutrigraphdt.simulation.compare import DIFFERENCE_WARNING

DOC = Path(__file__).resolve().parents[2] / "docs" / "models" / "interpretation-criteria.md"


def test_every_platform_warning_is_quoted_verbatim() -> None:
    text = " ".join(DOC.read_text(encoding="utf-8").split())
    for warning in (
        CAUSAL_WARNING,
        SYNTHETIC_WARNING,
        DIFFERENCE_WARNING,
        RESPONSE_WARNING,
        BASAL_WARNING,
        IN_TRAIN_WARNING,
    ):
        assert " ".join(warning.split()) in text, warning
    assert "no se observó en el train de la corrida" in COVERAGE_WARNING
    assert "no se observó en el train de la corrida" in text


def test_not_estimable_text_of_the_app_is_quoted() -> None:
    import pytest

    pytest.importorskip("streamlit")
    from nutrigraphdt.demo.pages.scenario import NOT_ESTIMABLE_TEXT

    text = " ".join(DOC.read_text(encoding="utf-8").split())
    assert " ".join(NOT_ESTIMABLE_TEXT.split()) in text


def test_every_linked_document_exists() -> None:
    import re

    for target in re.findall(r"\]\(([^)#]+)", DOC.read_text(encoding="utf-8")):
        if target.startswith("http"):
            continue
        assert (DOC.parent / target).resolve().exists(), target
