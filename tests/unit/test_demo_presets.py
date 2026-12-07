"""Escenarios precargados de la página Gemelo (A134-P2, #376)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from nutrigraphdt.demo import twin


def test_presets_are_valid_and_follow_the_script_order() -> None:
    presets = twin.load_presets()
    assert [p.id for p in presets][0] == "paso-1-basal"
    assert len({p.id for p in presets}) == len(presets)
    assert {p.expected_status for p in presets} == {"estimable", "no_estimable"}
    script = (Path(twin.PRESETS_FILE).parents[2] / "docs" / "process" / "demo-script.md").read_text(
        encoding="utf-8"
    )
    assert "Animal 0101" in script
    assert all(p.animal == "synthetic:sample:0101" for p in presets)


def test_preset_values_fill_the_base_and_clamp_to_the_control_range() -> None:
    control = twin.Control(
        variable="diet.composition.crude_fat",
        label="Grasa bruta",
        unit="g/kg",
        group="diet",
        low=36.1,
        high=69.6,
        decimals=1,
    )
    preset = twin.Preset("x", "x", "a", {"diet.composition.crude_fat": 70.0}, "estimable")
    assert twin.preset_values(preset, [control], {"diet.composition.crude_fat": 40.0}) == {
        "diet.composition.crude_fat": 69.6
    }
    empty = twin.Preset("y", "y", "a", {}, "estimable")
    assert twin.preset_values(empty, [control], {"diet.composition.crude_fat": 40.0}) == {
        "diet.composition.crude_fat": 40.0
    }


def test_unknown_inputs_and_other_runs_are_rejected(tmp_path: Path) -> None:
    preset = twin.Preset("z", "z", "a", {"diet.name": 1.0}, "estimable")
    with pytest.raises(ValueError, match="no son controles"):
        twin.preset_values(preset, [], {})
    path = tmp_path / "presets.json"
    path.write_text(json.dumps({"run": "synthetic", "presets": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="synthetic_response"):
        twin.load_presets(path)
