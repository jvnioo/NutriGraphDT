"""Cohorte sintética con respuesta declarada de los AGCC a la dieta, el aditivo y el huésped (#411).

En la cohorte de DS-01 (`build_synthetic_cohort`) todos los animales comen la misma dieta, reciben
la misma dosis de aditivo y tienen la misma edad, y los AGCC no dependen de esas entradas
(`docs/process/final-scope.md` §5). Un modelo entrenado con ella no puede mostrar cómo cambia la
predicción al cambiar un input: casi todo cambio cae fuera de soporte.

`build_response_cohort` parte de esa cohorte (mismo esquema, mismo microbioma y mismas aristas) y
a cada animal le asigna:

1. **Entradas muestreadas** de `RESPONSE_INPUTS`: los seis componentes de la dieta, la dosis del
   aditivo y la edad, uniformes en su rango, con semilla propia del animal. El peso y el sexo
   quedan como los genera DS-01.
2. **AGCC recalculados** con `scfa_response`: el total y la composición (acetato, propionato,
   butirato) son una función lineal en escala logarítmica de las entradas estandarizadas
   (`RESPONSE_EFFECTS`), más un ruido normal. Lactato y succinato no cambian.

**Los coeficientes no son valores científicos.** Son una convención sintética para demostrar la
plataforma, como el +25 % de proteína de DS-05: su dirección se eligió para que sea legible
(más fibra, más butirato), no a partir de bibliografía, y su magnitud para que el efecto se
distinga del ruido con una cohorte pequeña. Una predicción con esta cohorte describe al modelo
entrenado con esta regla, no un efecto biológico. Ver `docs/synthetic-dataset/response-cohort.md`.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Final

from nutrigraphdt.data.synthetic.export import SyntheticDataset

RESPONSE_COHORT_ID: Final[str] = "synthetic_response_cohort"
RESPONSE_VERSION: Final[str] = "response-1"


@dataclass(frozen=True)
class ResponseInput:
    """Entrada del modelo que varía entre animales: variable del contrato y su rango."""

    variable: str
    """Ruta del contrato de escenarios (`diet.composition.crude_fiber`, `additive.dose`…)."""
    low: float
    high: float
    unit: str
    label: str
    decimals: int

    @property
    def center(self) -> float:
        return (self.low + self.high) / 2

    @property
    def half_width(self) -> float:
        return (self.high - self.low) / 2

    def standardized(self, value: float) -> float:
        """`value` llevado a [-1, 1] sobre el rango (0 en el centro)."""
        return (value - self.center) / self.half_width


RESPONSE_INPUTS: Final[tuple[ResponseInput, ...]] = (
    ResponseInput("diet.composition.crude_protein", 180.0, 260.0, "g_kg", "Proteína bruta", 1),
    ResponseInput("diet.composition.crude_fiber", 25.0, 65.0, "g_kg", "Fibra bruta", 1),
    ResponseInput("diet.composition.crude_fat", 35.0, 70.0, "g_kg", "Grasa bruta", 1),
    ResponseInput(
        "diet.composition.metabolizable_energy", 11.5, 13.5, "MJ_kg", "Energía metabolizable", 2
    ),
    ResponseInput("diet.composition.calcium", 8.0, 11.0, "g_kg", "Calcio", 2),
    ResponseInput("diet.composition.total_phosphorus", 5.5, 7.5, "g_kg", "Fósforo total", 2),
    ResponseInput("additive.dose", 0.0, 2.0e9, "CFU_kg", "Dosis del probiótico", 0),
    ResponseInput("host.covariates.age_days", 21.0, 49.0, "d", "Edad", 0),
)
"""Rangos de muestreo (convención sintética). Se eligieron alrededor de los valores del catálogo
de dietas de DS-01 (`_DIET_CATALOG`) y de la dosis del probiótico (1e9 CFU/kg)."""

RESPONSE_INPUTS_BY_VARIABLE: Final[dict[str, ResponseInput]] = {
    item.variable: item for item in RESPONSE_INPUTS
}


@dataclass(frozen=True)
class ScfaEffect:
    """Efecto de una entrada estandarizada sobre `ln T` y los logits de propionato y butirato."""

    log_total: float = 0.0
    propionate: float = 0.0
    butyrate: float = 0.0


RESPONSE_EFFECTS: Final[dict[str, ScfaEffect]] = {
    "diet.composition.crude_fiber": ScfaEffect(log_total=0.30, propionate=-0.10, butyrate=0.45),
    "diet.composition.crude_protein": ScfaEffect(log_total=-0.12, propionate=0.30),
    "diet.composition.metabolizable_energy": ScfaEffect(log_total=0.15),
    "additive.dose": ScfaEffect(log_total=0.12, butyrate=0.30),
    "host.covariates.age_days": ScfaEffect(log_total=0.20, propionate=-0.15),
}
"""Coeficientes por unidad de entrada estandarizada (de -1 a 1 sobre su rango). Convención
sintética e ilustrativa; no son valores científicos. Grasa, calcio y fósforo varían pero no tienen
efecto: el modelo debería aprender que no importan."""

BASE_TOTAL: Final[float] = 80.0
"""Total de AGCC (mmol/kg) con todas las entradas en el centro de su rango."""
BASE_FRACTIONS: Final[tuple[float, float, float]] = (0.60, 0.24, 0.16)
"""Acetato, propionato y butirato con todas las entradas en el centro de su rango."""
NOISE_SD: Final[float] = 0.04
"""Desviación del ruido normal sobre `ln T` y sobre cada logit."""

SCFA_CHEMICAL_IDS: Final[tuple[str, str, str]] = (
    "synthetic:metabolite:acetate",
    "synthetic:metabolite:propionate",
    "synthetic:metabolite:butyrate",
)


def scfa_response(
    inputs: Mapping[str, float], noise: tuple[float, float, float] = (0.0, 0.0, 0.0)
) -> tuple[float, float, float]:
    """Concentraciones (mmol/kg) de acetato, propionato y butirato para `inputs`.

    `inputs` va de variable a valor en su unidad; una entrada que falta queda en el centro de su
    rango. `noise` se suma a `ln T` y a los logits de propionato y butirato (el acetato es la
    referencia). Sin ruido es la respuesta esperada de la regla.
    """
    log_total = math.log(BASE_TOTAL) + noise[0]
    logit_p = math.log(BASE_FRACTIONS[1] / BASE_FRACTIONS[0]) + noise[1]
    logit_b = math.log(BASE_FRACTIONS[2] / BASE_FRACTIONS[0]) + noise[2]
    for variable, effect in RESPONSE_EFFECTS.items():
        spec = RESPONSE_INPUTS_BY_VARIABLE[variable]
        u = spec.standardized(float(inputs.get(variable, spec.center)))
        log_total += effect.log_total * u
        logit_p += effect.propionate * u
        logit_b += effect.butyrate * u
    weights = (1.0, math.exp(logit_p), math.exp(logit_b))
    total = math.exp(log_total)
    norm = sum(weights)
    acetate, propionate, butyrate = (total * w / norm for w in weights)
    return acetate, propionate, butyrate


def sample_inputs(seed: int) -> dict[str, float]:
    """Entradas del animal de semilla `seed`, uniformes en su rango y redondeadas."""
    rng = random.Random(f"{RESPONSE_VERSION}|inputs|{seed}")
    return {
        item.variable: round(rng.uniform(item.low, item.high), item.decimals)
        for item in RESPONSE_INPUTS
    }


def _noise(seed: int) -> tuple[float, float, float]:
    rng = random.Random(f"{RESPONSE_VERSION}|noise|{seed}")
    return (rng.gauss(0.0, NOISE_SD), rng.gauss(0.0, NOISE_SD), rng.gauss(0.0, NOISE_SD))


def build_response_cohort(n_samples: int, first_seed: int) -> SyntheticDataset:
    """Cohorte de `n_samples` animales (semillas consecutivas) con respuesta declarada.

    Determinista: la misma semilla da el mismo animal. Cada animal conserva el microbioma, las
    aristas y el huésped de DS-01 salvo la edad; la dieta, la dosis y los tres AGCC objetivo
    salen de `sample_inputs` y `scfa_response`.
    """
    from nutrigraphdt.models.baselines import build_synthetic_cohort

    cohort = build_synthetic_cohort(n_samples, first_seed)
    seeds = {
        inst.graph_id: first_seed + index
        for index, inst in enumerate(sorted(cohort.instances, key=lambda i: i.graph_id))
    }
    concentrations: dict[tuple[str, str], float] = {}
    for graph_id, seed in seeds.items():
        inputs = sample_inputs(seed)
        for chemical_id, value in zip(
            SCFA_CHEMICAL_IDS, scfa_response(inputs, _noise(seed)), strict=True
        ):
            concentrations[(graph_id, chemical_id)] = round(value, 3)

    node_chemical: dict[tuple[str, str], str] = {}
    for node in cohort.nodes:
        inputs = sample_inputs(seeds[node.graph_id])
        attributes = node.attributes
        if node.node_type == "diet":
            for item in attributes["composition"]:
                variable = f"diet.composition.{item['component_id']}"
                if variable in inputs:
                    item["value"] = inputs[variable]
        elif node.node_type == "additive":
            attributes["dose"] = inputs["additive.dose"]
        elif node.node_type == "host":
            attributes["covariates"]["age_days"] = int(inputs["host.covariates.age_days"])
        elif node.node_type == "metabolite":
            chemical_id = str(attributes.get("chemical_id"))
            key = (node.graph_id, chemical_id)
            if key in concentrations:
                attributes["concentration"] = concentrations[key]
                node_chemical[(node.graph_id, node.node_id)] = chemical_id
    outputs = []
    for output in cohort.outputs:
        chemical_id = node_chemical.get((output.graph_id, output.target_id))
        if chemical_id is not None:
            output = replace(output, value=concentrations[(output.graph_id, chemical_id)])
        outputs.append(output)

    metadata = {
        **cohort.metadata,
        "dataset_id": RESPONSE_COHORT_ID,
        "response": {
            "version": RESPONSE_VERSION,
            "inputs": {
                i.variable: {"low": i.low, "high": i.high, "unit": i.unit} for i in RESPONSE_INPUTS
            },
            "effects": {
                k: {"log_total": e.log_total, "propionate": e.propionate, "butyrate": e.butyrate}
                for k, e in RESPONSE_EFFECTS.items()
            },
            "base_total": BASE_TOTAL,
            "base_fractions": list(BASE_FRACTIONS),
            "noise_sd": NOISE_SD,
        },
    }
    return replace(cohort, metadata=metadata, outputs=outputs)


__all__ = [
    "BASE_FRACTIONS",
    "BASE_TOTAL",
    "NOISE_SD",
    "RESPONSE_COHORT_ID",
    "RESPONSE_EFFECTS",
    "RESPONSE_INPUTS",
    "RESPONSE_INPUTS_BY_VARIABLE",
    "RESPONSE_VERSION",
    "ResponseInput",
    "ScfaEffect",
    "build_response_cohort",
    "sample_inputs",
    "scfa_response",
]
