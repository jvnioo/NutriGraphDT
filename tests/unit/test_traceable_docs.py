"""Los documentos trazables de la etapa final enlazan evidencia que existe (A113, #422).

`limitations.md` debe enlazar la evidencia de cada limitación, y el informe final y la model card
deben enlazarlo.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[2] / "docs"
TRACEABLE = (
    "models/limitations.md",
    "models/interpretation-criteria.md",
    "models/scientific-results.md",
    "models/conclusions.md",
)


@pytest.mark.parametrize("name", TRACEABLE)
def test_every_relative_link_exists(name: str) -> None:
    doc = DOCS / name
    for target in re.findall(r"\]\(([^)#]+)", doc.read_text(encoding="utf-8")):
        if target.startswith("http"):
            continue
        assert (doc.parent / target).resolve().exists(), target


def test_every_limitation_row_cites_evidence() -> None:
    rows = [
        line
        for line in (DOCS / "models" / "limitations.md").read_text(encoding="utf-8").splitlines()
        if re.match(r"^\| [DMSP]\d ", line)
    ]
    assert len(rows) >= 20
    for row in rows:
        evidence = row.rstrip(" |").rsplit("|", 1)[-1]
        assert "](" in evidence or "#" in evidence, row


@pytest.mark.parametrize("name", ["process/final-report-draft.md", "models/model-card.md"])
def test_final_report_and_model_card_link_the_limitations(name: str) -> None:
    assert "limitations.md" in (DOCS / name).read_text(encoding="utf-8")


def test_every_result_links_a_versioned_report_and_has_a_status() -> None:
    text = (DOCS / "models" / "scientific-results.md").read_text(encoding="utf-8")
    rows = [
        line for line in text.splitlines() if line.startswith("| ") and "](../../reports/" in line
    ]
    assert len(rows) >= 20
    for row in rows:
        status = row.rstrip(" |").rsplit("|", 1)[-1]
        assert "Sintético" in status or "Exploratorio D1" in status, row


def test_every_conclusion_links_evidence_and_none_claims_research_approval() -> None:
    text = (DOCS / "models" / "conclusions.md").read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if re.match(r"^\| [CN]\d ", line)]
    assert len(rows) >= 10
    for row in rows:
        assert "](" in row.rstrip(" |").rsplit("|", 1)[-1], row
    lowered = text.lower()
    assert "aprobado por investigación" not in lowered
    assert "investigación aprobó" not in lowered
