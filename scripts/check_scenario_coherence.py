"""Revisión de coherencia bioquímica de las salidas de los escenarios (A84, #418).

Corre `nutrigraphdt.simulation.coherence.run_coherence` y escribe en `--output` (por defecto
`reports/scenarios/`) `coherence.json` y `coherence.md`: las restricciones activas sobre cada
fuente de predicciones y los hallazgos con su estado (coherente, a revisar o sin fuente) y su
fuente. Es una revisión de Desarrollo, no una aprobación de Investigación. Requiere los extras
`graph` y `baselines`. Sale con código 1 si una restricción se viola. Uso:

    python scripts/check_scenario_coherence.py
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from nutrigraphdt.simulation.coherence import COHERENT, NO_SOURCE, TO_REVIEW, run_coherence

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "reports" / "scenarios"
CONSTRAINTS_DOC = "[`constraints.md`](../../docs/models/constraints.md)"
D06 = (
    "[D-06 v1](../../docs/research/"
    "D-06%20%E2%80%94%20Restricciones%20bioqu%C3%ADmicas%20para%20D1.md)"
)
TOTAL_QUESTION_ISSUE = "#431"
"""Issue con la pregunta para Investigación sobre una cota del total de AGCC."""


def _status(data: dict[str, Any], names: tuple[str, ...]) -> str:
    rows = [
        row
        for source in ("catalog", "twin")
        for row in data[source]["constraints"]
        if row["constraint"] in names or any(row["constraint"].startswith(n) for n in names)
    ]
    return COHERENT if rows and all(r["violations"] == 0 for r in rows) else TO_REVIEW


def findings(data: dict[str, Any]) -> list[tuple[str, str, str, str]]:
    """`(hallazgo, estado, evidencia, fuente)` de la revisión."""
    twin, catalog = data["twin"]["ranges"], data["catalog"]["ranges"]
    total_low = math.exp(min(twin["log_total_min"], catalog["log_total_min"]))
    total_high = math.exp(max(twin["log_total_max"], catalog["log_total_max"]))
    not_estimable = data["catalog"]["not_estimable"] + data["twin"]["not_estimable"]
    return [
        (
            "Cierre de las fracciones (`sum(p) = 1`, tolerancia 1e-6)",
            _status(data, ("structural.simplex_closure",)),
            "VR 0 % en las dos fuentes.",
            CONSTRAINTS_DOC + " (cierre simplex)",
        ),
        (
            "No negatividad de fracciones y concentraciones",
            _status(data, ("structural.non_negative",)),
            "VR 0 % en las dos fuentes. Es una garantía matemática de la inversa "
            "`softmax · exp(ln T)`, no evidencia de mejora del modelo.",
            CONSTRAINTS_DOC + " (política `intrinsic_softmax`)",
        ),
        (
            "Cota de propionato de D-06 (`p_p ≤ 2/3`)",
            _status(data, ("d06.hydrogen.propionate_bound",)),
            "VR 0 %; propionato máximo "
            f"{max(twin['propionate_max'], catalog['propionate_max']):.3f}. "
            "D-06 se derivó para el ciego de D1 con los supuestos S1–S3: en datos sintéticos solo "
            "comprueba la mecánica, no la plausibilidad biológica.",
            D06 + " §3.5",
        ),
        (
            f"Predicciones no estimables ({not_estimable})",
            COHERENT,
            "No llevan cifras y no entran en la revisión; entre ellas la composición degenerada "
            "de `additive-dose-control` (A83).",
            "D-06 §7; [`scenario-support.md`](../../docs/models/scenario-support.md)",
        ),
        (
            f"Total de AGCC entre {total_low:.1f} y {total_high:.1f} mmol/kg",
            NO_SOURCE,
            "Ninguna restricción aprobada acota el total. Pregunta abierta para Investigación en "
            f"{TOTAL_QUESTION_ISSUE}; no bloquea esta revisión.",
            CONSTRAINTS_DOC + " (la cota no es el balance completo de Wolin)",
        ),
        (
            "Lactato y succinato",
            NO_SOURCE,
            "El modelo no los predice (contrato v2: acetato, propionato y butirato); no hay "
            "restricción que revisar.",
            "[`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md)",
        ),
    ]


def to_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Coherencia bioquímica de las salidas de los escenarios (A84, #418)",
        "",
        "> **Revisión de Desarrollo, no aprobación de Investigación.** Comprueba las restricciones "
        "activas del código sobre las predicciones que muestra la plataforma.",
        "",
        "> **Datos sintéticos.** Una predicción coherente con las restricciones no es un resultado "
        "biológico.",
        "",
        "Generado con `python scripts/check_scenario_coherence.py`; no se edita a mano.",
        "",
        "## Predicciones revisadas",
        "",
        "| Fuente | Corrida | Estimables | No estimables (excluidas) |",
        "|---|---|---:|---:|",
        f"| Catálogo (basal e intervenido de cada escenario, A83) | `{data['catalog']['run']}` | "
        f"{data['catalog']['estimable']} | {data['catalog']['not_estimable']} |",
        f"| Página Gemelo (test: basal y cada entrada en sus extremos, A121) | "
        f"`{data['twin']['run']}` | {data['twin']['estimable']} | "
        f"{data['twin']['not_estimable']} |",
        "",
        "## Restricciones",
        "",
        "| Restricción | Espacio | Catálogo: VR % | Gemelo: VR % | Peor magnitud |",
        "|---|---|---:|---:|---:|",
    ]
    for cat, twin in zip(data["catalog"]["constraints"], data["twin"]["constraints"], strict=True):
        worst = max(cat["worst_case_magnitude"], twin["worst_case_magnitude"])
        lines.append(
            f"| `{cat['constraint']}` | {cat['space']} | {cat['violation_rate_percent']:.1f} | "
            f"{twin['violation_rate_percent']:.1f} | {worst:.2g} |"
        )
    lines += [
        "",
        "## Rango de las predicciones",
        "",
        "| Fuente | Acetato | Propionato | Butirato | ln T |",
        "|---|---|---|---|---|",
    ]
    for name, label in (("catalog", "Catálogo"), ("twin", "Gemelo")):
        r = data[name]["ranges"]
        lines.append(
            f"| {label} | {r['acetate_min']:.3f}–{r['acetate_max']:.3f} | "
            f"{r['propionate_min']:.3f}–{r['propionate_max']:.3f} | "
            f"{r['butyrate_min']:.3f}–{r['butyrate_max']:.3f} | "
            f"{r['log_total_min']:.3f}–{r['log_total_max']:.3f} |"
        )
    lines += [
        "",
        "## Hallazgos",
        "",
        "| Hallazgo | Estado | Evidencia | Fuente |",
        "|---|---|---|---|",
        *(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in findings(data)),
        "",
        f"Estados: **{COHERENT}** (la restricción se cumple), **{TO_REVIEW}** (hay violaciones), "
        f"**{NO_SOURCE}** (no hay una restricción aprobada contra la que revisar).",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    data = run_coherence()
    data["findings"] = [
        {"finding": a, "status": b, "evidence": c, "source": d} for a, b, c, d in findings(data)
    ]
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "coherence.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output / "coherence.md").write_text(to_markdown(data), encoding="utf-8")
    print("Coherencia:", "sin violaciones." if data["passed"] else "hay violaciones.")
    return 0 if data["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
