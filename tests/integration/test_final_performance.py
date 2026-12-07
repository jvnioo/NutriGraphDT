"""Análisis final de desempeño (A131, #426): cifras regenerables y enlazadas a reportes versionados.

Requiere el extra `baselines` (sklearn).
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pytest

pytest.importorskip("sklearn")

from nutrigraphdt.performance import (  # noqa: E402
    calibration_summary,
    d1_cv,
    delivery_single_split,
    ds01_cv,
    response_data,
)

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports" / "performance"


def test_response_targets_reproduce_the_cohort_rule() -> None:
    from nutrigraphdt.data.synthetic.response import build_response_cohort

    ids, _, targets = response_data()
    cohort = build_response_cohort(3, 1)
    values = {}
    for node in cohort.nodes:
        if node.node_type == "metabolite" and "concentration" in node.attributes:
            values.setdefault(node.graph_id, []).append(node.attributes["concentration"])
    for sample_id, target in zip(ids[:3], targets[:3], strict=True):
        found = next(v for g, v in values.items() if g.endswith(sample_id.rsplit(":", 1)[1]))
        assert sorted(target) == sorted(found[:3])


def test_single_split_matches_the_versioned_report() -> None:
    saved = json.loads((REPORT / "final.json").read_text(encoding="utf-8"))
    rows = delivery_single_split()
    assert [r["model"] for r in rows] == ["homo_sage", "ridge", "dummy_mean"]
    for old, new in zip(saved["delivery"]["single_split"], rows, strict=True):
        for key, value in new.items():
            if isinstance(value, float):
                assert math.isclose(old[key], value, abs_tol=1e-6), key
    by_model = {r["model"]: r for r in rows}
    assert by_model["dummy_mean"]["fraction_r2"] < by_model["homo_sage"]["fraction_r2"]


def test_versioned_sources_are_read_with_dispersion() -> None:
    assert all("fraction_r2_std" in r for r in ds01_cv())
    assert {r["family"] for r in d1_cv()} == {"gnn", "baseline"}
    assert all("fraction_r2_seed_std" in r for r in d1_cv())
    assert len(calibration_summary()) == 6


def test_every_figure_links_an_existing_report() -> None:
    md = REPORT / "final.md"
    links = re.findall(r"\]\(([^)#]+)", md.read_text(encoding="utf-8"))
    assert len(links) >= 6
    for target in links:
        assert (md.parent / target).resolve().exists(), target
    assert "exploratorio" in md.read_text(encoding="utf-8").lower()
