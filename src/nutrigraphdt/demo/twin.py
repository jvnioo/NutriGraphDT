"""Lógica de la página Gemelo (#412), sin Streamlit.

La página Gemelo es la vista principal de la plataforma: el animal base, sus entradas editables,
la predicción de AGCC comparada con el basal y el grafo del escenario, todo en una pantalla. Este
módulo arma lo que la página dibuja; no llama a Streamlit, así que se prueba sin la interfaz.

- `controls` da los controles de entrada de la corrida: los de la cohorte con respuesta
  declarada (`RESPONSE_INPUTS`, #411) que la corrida admite, con su rango de entrenamiento.
- `base_values` lee los valores del animal base; `build_request` arma el `ScenarioRequest` con
  solo las entradas que cambian (contrato de datos v2, INS-06 e INS-07).
- `predict_pair` predice basal e intervenido; `summary_rows` los compara.
- `response_curve` recorre el rango de una entrada con las demás fijas.

**Datos sintéticos.** La corrida de la página aprende una regla sintética declarada
(`docs/synthetic-dataset/response-cohort.md`): lo que muestra describe al modelo, no un efecto
biológico.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from nutrigraphdt.api.contract import API_CONTRACT_VERSION, ESTIMABLE, ScenarioRequest
from nutrigraphdt.data.synthetic.response import RESPONSE_INPUTS

TWIN_RUN: Final[str] = "synthetic_response"
"""Corrida de la página: la única cuyas entradas varían en el entrenamiento (#411)."""

GROUPS: Final[dict[str, str]] = {"diet": "Dieta", "additive": "Aditivo", "host": "Huésped"}
"""Tipos de nodo intervenibles y su nombre en la interfaz, en el orden en que se muestran."""

COMPONENT_LABELS: Final[dict[str, str]] = {
    "acetate": "Acetato",
    "propionate": "Propionato",
    "butyrate": "Butirato",
}
CURVE_POINTS: Final[int] = 11


@dataclass(frozen=True)
class Control:
    """Entrada editable: variable del contrato, su grupo y su rango de entrenamiento."""

    variable: str
    group: str
    """Tipo de nodo (`diet`, `additive`, `host`)."""
    label: str
    unit: str
    low: float
    high: float
    decimals: int

    @property
    def step(self) -> float:
        span = self.high - self.low
        return float(10 ** math.floor(math.log10(span / 100))) if span > 0 else 1.0

    def clamp(self, value: float) -> float:
        return min(self.high, max(self.low, value))


UNIT_LABELS: Final[dict[str, str]] = {
    "g_kg": "g/kg",
    "MJ_kg": "MJ/kg",
    "CFU_kg": "UFC/kg",
    "d": "días",
    "g": "g",
}


def controls(engine: Any) -> list[Control]:
    """Controles de la corrida de `engine`, por grupo y en el orden de `RESPONSE_INPUTS`.

    El rango es el observado en el train de la corrida (`train_coverage`): fuera de él el modelo
    extrapola. Una entrada que la corrida no admite no aparece.
    """
    coverage = engine.train_coverage
    found: list[Control] = []
    for spec in RESPONSE_INPUTS:
        if spec.variable not in engine.base.variables:
            continue
        low, high = coverage.get(spec.variable, (spec.low, spec.high))
        found.append(
            Control(
                variable=spec.variable,
                group=spec.variable.partition(".")[0],
                label=spec.label,
                unit=UNIT_LABELS.get(spec.unit, spec.unit),
                low=float(low),
                high=float(high),
                decimals=spec.decimals,
            )
        )
    order = list(GROUPS)
    return sorted(found, key=lambda c: order.index(c.group) if c.group in order else len(order))


PRESETS_FILE: Final[Path] = (
    Path(__file__).resolve().parents[3] / "configs" / "demo" / "presets.json"
)
"""Escenarios precargados de la página Gemelo, uno por paso del guion (A134-P2, #376)."""


@dataclass(frozen=True)
class Preset:
    """Escenario precargado: animal base y valores de las entradas que cambian."""

    id: str
    label: str
    animal: str
    values: Mapping[str, float]
    expected_status: str


def load_presets(path: Path = PRESETS_FILE) -> list[Preset]:
    """Escenarios precargados de `configs/demo/presets.json`, en orden."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("run") != TWIN_RUN:
        raise ValueError(f"{path}: los escenarios precargados son de la corrida {TWIN_RUN!r}.")
    return [
        Preset(
            id=str(item["id"]),
            label=str(item["label"]),
            animal=str(item["animal"]),
            values={str(k): float(v) for k, v in item["values"].items()},
            expected_status=str(item["expected_status"]),
        )
        for item in data["presets"]
    ]


def preset_values(
    preset: Preset, items: Sequence[Control], base: Mapping[str, float]
) -> dict[str, float]:
    """Valores de todos los controles para `preset`: los del animal base y los del escenario,
    cada uno limitado al rango de entrenamiento de su control."""
    known = {c.variable for c in items}
    unknown = sorted(set(preset.values) - known)
    if unknown:
        raise ValueError(f"{preset.id}: entradas que no son controles de la página: {unknown}.")
    return {
        c.variable: c.clamp(preset.values.get(c.variable, base[c.variable]))
        for c in items
        if c.variable in base
    }


def test_animals(engine: Any) -> list[str]:
    """Animales del test de la corrida: los que el modelo no vio al entrenar."""
    return sorted(engine.loaded.info["sample_ids"]["test"])


def base_values(engine: Any, sample_id: str, items: Sequence[Control]) -> dict[str, float]:
    """Valor de cada control en el animal base."""
    values: dict[str, float] = {}
    for control in items:
        found = engine.base.values_of(sample_id, control.variable)
        if found and isinstance(found[0], int | float):
            values[control.variable] = float(found[0])
    return values


def build_request(
    sample_id: str, values: Mapping[str, float], base: Mapping[str, float]
) -> ScenarioRequest:
    """Petición con solo las entradas que difieren del animal base."""
    intervention = [
        {"variable": variable, "value": value}
        for variable, value in sorted(values.items())
        if variable in base and not math.isclose(value, base[variable], rel_tol=1e-9, abs_tol=1e-9)
    ]
    return ScenarioRequest.model_validate(
        {
            "contract_version": API_CONTRACT_VERSION,
            "base_instance": sample_id,
            "intervention": intervention,
        }
    )


@dataclass(frozen=True)
class Pair:
    """Predicción basal e intervenida del mismo animal."""

    basal: Any
    scenario: Any

    @property
    def estimable(self) -> bool:
        return bool(self.basal.status == ESTIMABLE and self.scenario.status == ESTIMABLE)


def predict_pair(engine: Any, request: ScenarioRequest, *, with_interval: bool = True) -> Pair:
    """Basal (sin intervención) e intervenido del animal de `request`."""
    basal = build_request(request.base_instance, {}, {})
    return Pair(
        basal=engine.predict(basal, with_interval=with_interval),
        scenario=engine.predict(request, with_interval=with_interval),
    )


def total(response: Any) -> float | None:
    """Total de AGCC (mmol/kg) de una respuesta estimable."""
    return None if response.log_total is None else math.exp(response.log_total)


def concentrations(response: Any) -> dict[str, float] | None:
    """Concentración de cada AGCC (mmol/kg) de una respuesta estimable."""
    value = total(response)
    if value is None or response.fractions is None:
        return None
    return {name: getattr(response.fractions, name) * value for name in COMPONENT_LABELS}


def summary_rows(pair: Pair) -> list[dict[str, Any]]:
    """Basal, escenario y diferencia del total y de cada AGCC, en mmol/kg y en %."""
    if not pair.estimable:
        return []
    basal, scenario = concentrations(pair.basal), concentrations(pair.scenario)
    assert basal is not None and scenario is not None
    t_basal, t_scenario = total(pair.basal), total(pair.scenario)
    assert t_basal is not None and t_scenario is not None
    rows = [
        {
            "key": "total",
            "label": "AGCC totales",
            "basal": t_basal,
            "scenario": t_scenario,
            "share_basal": None,
            "share_scenario": None,
        }
    ]
    for name, label in COMPONENT_LABELS.items():
        rows.append(
            {
                "key": name,
                "label": label,
                "basal": basal[name],
                "scenario": scenario[name],
                "share_basal": getattr(pair.basal.fractions, name),
                "share_scenario": getattr(pair.scenario.fractions, name),
            }
        )
    return rows


def response_curve(
    engine: Any,
    sample_id: str,
    values: Mapping[str, float],
    base: Mapping[str, float],
    control: Control,
    *,
    points: int = CURVE_POINTS,
) -> list[dict[str, Any]]:
    """Predicción a lo largo del rango de `control`, con las demás entradas en `values`.

    Una fila por punto: valor de la entrada, estado y, si es estimable, el total y cada AGCC en
    mmol/kg. Sin intervalo: es una curva del modelo, no de su incertidumbre.
    """
    rows: list[dict[str, Any]] = []
    for i in range(points):
        x = control.low + (control.high - control.low) * i / (points - 1)
        request = build_request(sample_id, {**values, control.variable: x}, base)
        response = engine.predict(request)
        row: dict[str, Any] = {"x": x, "status": response.status}
        amounts = concentrations(response)
        if amounts is not None:
            row["total"] = total(response)
            row.update(amounts)
        rows.append(row)
    return rows


def sensitivity(
    engine: Any,
    sample_id: str,
    values: Mapping[str, float],
    base: Mapping[str, float],
    items: Sequence[Control],
) -> list[dict[str, Any]]:
    """Cuánto cambia la predicción al llevar cada entrada de su mínimo a su máximo.

    Las demás entradas quedan en `values`. Una fila por control, de mayor a menor efecto sobre el
    total: `total_low`/`total_high` en mmol/kg y `butyrate_low`/`butyrate_high` como fracción. Un
    extremo no estimable deja la fila sin cifras (`estimable = False`).
    """
    rows: list[dict[str, Any]] = []
    for control in items:
        ends = []
        for x in (control.low, control.high):
            request = build_request(sample_id, {**values, control.variable: x}, base)
            ends.append(engine.predict(request))
        row: dict[str, Any] = {
            "variable": control.variable,
            "label": control.label,
            "estimable": all(r.status == ESTIMABLE for r in ends),
        }
        if row["estimable"]:
            row["total_low"], row["total_high"] = total(ends[0]), total(ends[1])
            row["butyrate_low"] = ends[0].fractions.butyrate
            row["butyrate_high"] = ends[1].fractions.butyrate
            row["effect"] = abs(row["total_high"] - row["total_low"])
        else:
            row["effect"] = -1.0
        rows.append(row)
    return sorted(rows, key=lambda r: -float(r["effect"]))


def changed(values: Mapping[str, float], base: Mapping[str, float]) -> list[str]:
    """Variables cuyo valor difiere del animal base."""
    return [
        v
        for v in sorted(values)
        if v in base and not math.isclose(values[v], base[v], rel_tol=1e-9, abs_tol=1e-9)
    ]


__all__ = [
    "COMPONENT_LABELS",
    "CURVE_POINTS",
    "GROUPS",
    "PRESETS_FILE",
    "TWIN_RUN",
    "UNIT_LABELS",
    "Control",
    "Pair",
    "Preset",
    "base_values",
    "build_request",
    "changed",
    "concentrations",
    "controls",
    "load_presets",
    "predict_pair",
    "preset_values",
    "response_curve",
    "sensitivity",
    "summary_rows",
    "test_animals",
    "total",
]
