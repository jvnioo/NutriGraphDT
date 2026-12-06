"""Corre los escenarios de referencia y deja el registro de sus comprobaciones (A83, #417).

Recorre el catálogo de `configs/scenarios/` con la corrida sintética congelada
(`nutrigraphdt.api.DEMO_RUNS["synthetic"]`), contrasta cada salida con los criterios de A93
(`nutrigraphdt.simulation.reference_check`) y escribe en `--output` (por defecto
`reports/scenarios/`):

- `reference_check.json`: corrida, entorno y, por escenario, estado, diferencias, motivos,
  advertencias y el resultado de cada criterio;
- `reference_check.md`: la tabla escenario → salida → criterio → resultado.

Las cifras salen de la ejecución; no se escriben a mano. Requiere los extras `graph` y
`baselines`. Sale con código 1 si algún criterio falla. Uso:

    python scripts/check_reference_scenarios.py
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path
from typing import Any

from nutrigraphdt.api import DEMO_RUNS
from nutrigraphdt.simulation import load_catalog
from nutrigraphdt.simulation.compare import LOG_TOTAL, checkpoint_sha256
from nutrigraphdt.simulation.reference_check import (
    CRITERIA,
    REFERENCE_CHECK_VERSION,
    ReferenceCheck,
    check_catalog,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "reports" / "scenarios"
RUN = "synthetic"
DIGITS = 6
"""Decimales del registro: las diferencias salen de `float32`."""


def _versions() -> dict[str, str]:
    found = {"python": platform.python_version()}
    for name in ("torch", "torch_geometric", "pydantic"):
        try:
            module = __import__(name)
            found[name] = str(getattr(module, "__version__", "?"))
        except ImportError:
            found[name] = "no instalado"
    return found


def to_json(checks: tuple[ReferenceCheck, ...], *, run_id: str, checkpoint: str) -> dict[str, Any]:
    return {
        "reference_check_version": REFERENCE_CHECK_VERSION,
        "run": RUN,
        "run_id": run_id,
        "checkpoint_sha256": checkpoint,
        "is_synthetic": True,
        "environment": _versions(),
        "criteria": CRITERIA,
        "passed": all(c.passed for c in checks),
        "scenarios": [
            {
                "scenario": c.scenario,
                "version": c.version,
                "intervention": [list(item) for item in c.intervention],
                "expected_status": c.expected_status,
                "status": c.status,
                "differences": {k: round(v, DIGITS) for k, v in c.differences.items()},
                "reasons": list(c.reasons),
                "criteria": [r.model_dump() for r in c.criteria],
                "passed": c.passed,
            }
            for c in checks
        ],
    }


def _intervention(check: ReferenceCheck) -> str:
    if not check.intervention:
        return "—"
    return ", ".join(
        f"`{variable}` = {value:g}" if isinstance(value, float) else f"`{variable}` = {value}"
        for variable, value in check.intervention
    )


def _outcome(check: ReferenceCheck, criterion: str) -> str:
    result = next(r for r in check.criteria if r.criterion == criterion)
    if not result.applies:
        return "n/a"
    return "✓" if result.passed else f"✗ {result.detail}"


def to_markdown(data: dict[str, Any], checks: tuple[ReferenceCheck, ...]) -> str:
    lines = [
        "# Salidas del simulador en los escenarios de referencia (A83, #417)",
        "",
        "> **Datos sintéticos.** Los targets sintéticos no dependen de la dieta ni del aditivo "
        "(DS-01): una diferencia describe al modelo, no un efecto de la intervención.",
        "",
        "Generado con `python scripts/check_reference_scenarios.py`; no se edita a mano. "
        "Criterios de [`scenario-comparison.md`](../../docs/models/scenario-comparison.md).",
        "",
        f"- **Corrida:** `{data['run']}` (`{data['run_id']}`), checkpoint "
        f"`{data['checkpoint_sha256'][:12]}`.",
        "- **Entorno:** " + ", ".join(f"{k} {v}" for k, v in data["environment"].items()) + ".",
        "- **Resultado:** "
        + ("todos los criterios se cumplen." if data["passed"] else "hay criterios que fallan."),
        "",
        "## Salidas",
        "",
        "Diferencia `intervenido − basal`: fracciones molares (adimensionales) y "
        "`ln(T_int / T_basal)`.",
        "",
        "| Escenario | Intervención | Esperado | Obtenido | Δ acetato | Δ propionato | Δ butirato "
        "| Δ ln T |",
        "|---|---|---|---|---:|---:|---:|---:|",
    ]
    for check in checks:
        if check.differences:
            numbers = [
                f"{check.differences[q]:+.{DIGITS}f}"
                for q in ("acetate", "propionate", "butyrate", LOG_TOTAL)
            ]
        else:
            numbers = ["—"] * 4
        lines.append(
            f"| `{check.scenario}` | {_intervention(check)} | {check.expected_status} | "
            f"{check.status} | " + " | ".join(numbers) + " |"
        )
    lines += [
        "",
        "## Criterios",
        "",
        "| Criterio | Qué se comprueba |",
        "|---|---|",
        *(f"| {k} | {v} |" for k, v in CRITERIA.items()),
        "",
        "| Escenario | " + " | ".join(CRITERIA) + " |",
        "|---|" + "---|" * len(CRITERIA),
        *(
            f"| `{c.scenario}` | " + " | ".join(_outcome(c, k) for k in CRITERIA) + " |"
            for c in checks
        ),
        "",
        "`n/a`: el criterio no aplica al escenario (C3 solo a los no estimables, C4 a los "
        "estimables, C5 a las intervenciones nulas, C7 a los que tienen intervención).",
        "",
        "## Motivos de los no estimables",
        "",
    ]
    reasons = [(c.scenario, r) for c in checks for r in c.reasons]
    lines += [f"- `{s}`: {r}" for s, r in reasons] or ["Ninguno."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    run = DEMO_RUNS[RUN]
    engine = run.engine()
    checks = check_catalog(engine, load_catalog())
    data = to_json(
        checks, run_id=engine.model_ref.run_id, checkpoint=checkpoint_sha256(run.run_dir)
    )

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "reference_check.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output / "reference_check.md").write_text(to_markdown(data, checks), encoding="utf-8")
    print(f"{sum(c.passed for c in checks)}/{len(checks)} escenarios cumplen todos los criterios.")
    return 0 if data["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
