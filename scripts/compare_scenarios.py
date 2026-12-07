"""Comparación entre escenarios nutricionales con incertidumbre y soporte (A85, #419).

Corre `nutrigraphdt.simulation.between.run_between` con la corrida sintética congelada y escribe
en `--output` (por defecto `reports/scenarios/`):

- `between.json`: cada escenario del catálogo con su predicción, intervalo y estado, y la
  comparación de los pares de `PAIRS`;
- `between.md`: las tablas y su lectura, con las advertencias de datos sintéticos;
- `figures/between.png`: predicción e intervalo de cada escenario estimable.

Requiere los extras `graph`, `baselines` y `plots`. Uso:

    python scripts/compare_scenarios.py
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from nutrigraphdt.simulation.between import QUANTITIES, run_between  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "reports" / "scenarios"
NAMES = {
    "acetate": "Acetato",
    "propionate": "Propionato",
    "butyrate": "Butirato",
    "log_total": "ln T",
}


def figure(data: dict[str, Any], path: Path) -> None:
    estimable = [(k, v) for k, v in data["scenarios"].items() if v["status"] == "estimable"]
    fig, axes = plt.subplots(1, len(QUANTITIES), figsize=(4 * len(QUANTITIES), 3.6), sharey=True)
    for ax, q in zip(axes, QUANTITIES, strict=True):
        for y, (_, row) in enumerate(estimable):
            value = row["values"][q]
            lo, hi = row["interval"]["bounds"][q]
            ax.errorbar(value, y, xerr=[[value - lo], [hi - value]], fmt="o", color="#2f6690")
        ax.set_title(NAMES[q])
        ax.grid(axis="x", alpha=0.3)
    axes[0].set_yticks(range(len(estimable)), [k for k, _ in estimable])
    level = estimable[0][1]["interval"]["level"]
    fig.suptitle(
        f"Predicción e intervalo al {level:.0%} por escenario (datos sintéticos; "
        "no es un efecto causal)",
        fontsize=10,
    )
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _cell(row: dict[str, Any], q: str) -> str:
    if row["status"] != "estimable":
        return "—"
    lo, hi = row["interval"]["bounds"][q]
    return f"{row['values'][q]:.3f} [{lo:.3f}, {hi:.3f}]"


def to_markdown(data: dict[str, Any]) -> str:
    first = next(v for v in data["scenarios"].values() if v["status"] == "estimable")
    level = first["interval"]["level"]
    lines = [
        "# Comparación entre escenarios nutricionales (A85, #419)",
        "",
        "> **Datos sintéticos.** Los targets de la cohorte no dependen de la dieta ni del aditivo "
        "(DS-01). Una diferencia entre escenarios es la de dos predicciones del mismo modelo: "
        "describe al modelo, **no es un efecto biológico ni causal**.",
        "",
        "Generado con `python scripts/compare_scenarios.py`; no se edita a mano.",
        "",
        f"- **Corrida:** `{data['run']}` (`{data['run_id']}`).",
        f"- **Intervalo:** `{first['interval']['method']}` al {level:.0%}; "
        f"{data['calibration_note']}",
        "- **Soporte:** una predicción fuera del soporte de las fracciones del train es "
        "`no_estimable` y no lleva cifras (D-06 §7).",
        "",
        "## Predicción de cada escenario",
        "",
        f"Valor puntual [intervalo al {level:.0%}]. Fracciones molares; `ln T` con `T` en mmol/kg.",
        "",
        "| Escenario | Estado | " + " | ".join(NAMES[q] for q in QUANTITIES) + " |",
        "|---|---|" + "---|" * len(QUANTITIES),
    ]
    for key, row in data["scenarios"].items():
        lines.append(
            f"| `{key}` | {row['status']} | " + " | ".join(_cell(row, q) for q in QUANTITIES) + " |"
        )
    lines += [
        "",
        "![Predicción e intervalo por escenario](figures/between.png)",
        "",
        "## Comparaciones",
        "",
        "Diferencia `a − b` de las predicciones puntuales. «Se superponen»: los intervalos de "
        "`a` y `b` comparten algún valor en esa cantidad.",
        "",
        "| a | b | Estado | "
        + " | ".join(f"Δ {NAMES[q]}" for q in QUANTITIES)
        + " | Intervalos se superponen |",
        "|---|---|---|" + "---:|" * len(QUANTITIES) + "---|",
    ]
    for c in data["comparisons"]:
        if c["status"] == "estimable":
            diffs = [f"{c['differences'][q]:+.4f}" for q in QUANTITIES]
            overlap = (
                "sí, en todas"
                if all(c["overlap"].values())
                else ", ".join(NAMES[q] for q, v in c["overlap"].items() if not v) + ": no"
            )
        else:
            diffs = ["—"] * len(QUANTITIES)
            overlap = "—"
        lines.append(
            f"| `{c['a']}` | `{c['b']}` | {c['status']} | " + " | ".join(diffs) + f" | {overlap} |"
        )
    p195 = next(
        c
        for c in data["comparisons"]
        if c["a"] == "crude-protein-195" and c["b"] == "crude-protein-270"
    )
    lines += [
        "",
        "## Lectura",
        "",
        f"- **Proteína 195 frente a 270 g/kg.** Las fracciones cambian menos de "
        f"{max(abs(p195['differences'][q]) for q in QUANTITIES[:3]) * 100:.1f} puntos "
        f"porcentuales y el total un {abs(math.expm1(p195['differences']['log_total'])):.1%}; "
        + (
            "los intervalos se superponen en todas las cantidades. "
            if all(p195["overlap"].values())
            else "los intervalos no se superponen en alguna cantidad. "
        )
        + "El modelo casi no distingue los dos "
        "escenarios, lo esperable porque el train solo tiene 215 g/kg y los targets no dependen de "
        "la dieta: los dos escenarios son extrapolación y la respuesta lo advierte.",
        "- **Dosis de aditivo 0 frente a 1 × 10⁹ UFC/kg.** La dosis 0 es `no_estimable`: la "
        "comparación no lleva cifras.",
        "- **Intervenciones nulas.** Dan diferencia cero exacta con el basal, como exige A93.",
        "- **Sin umbral de relevancia.** No se califica ninguna diferencia como relevante "
        "([decisión de Investigación]"
        "(../../docs/research/decision_platform_open_questions.md) §1).",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    data = run_between()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "between.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    figure(data, args.output / "figures" / "between.png")
    (args.output / "between.md").write_text(to_markdown(data), encoding="utf-8")
    print(f"{len(data['comparisons'])} comparaciones escritas en {args.output}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
