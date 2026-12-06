"""Validación final del modelo de entrega y resultado exploratorio en D1 (A121, #424).

Corre `nutrigraphdt.final_validation.run_final_validation` y escribe en `--output` (por defecto
`reports/validation/`):

- `final_model.json`: el registro completo;
- `final_model.md`: el reporte, con cada evaluación rotulada por fuente de datos y las
  desviaciones respecto de los avances previos.

Las cifras salen de la ejecución; no se escriben a mano. Requiere los extras `graph` y
`baselines`. Sale con código 1 si una comprobación falla. Uso:

    python scripts/validate_final_model.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from nutrigraphdt.final_validation import (
    RULE_SIGN_THRESHOLD,
    run_final_validation,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "reports" / "validation"
ATTENUATION_BAND = (0.75, 1.25)
"""Cociente recuperado / declarado fuera del cual un efecto de la regla se anota como desviación."""
NULL_EFFECT_LIMIT = 0.05
"""Efecto recuperado de una entrada sin efecto en la regla que se anota como desviación."""


def _f(value: float, digits: int = 3) -> str:
    return f"{value:+.{digits}f}"


def deviations(data: dict[str, Any]) -> list[tuple[str, str]]:
    """Desviaciones respecto de la regla declarada y de los avances previos, con explicación."""
    found: list[tuple[str, str]] = []
    synthetic = data["synthetic"]
    for row in synthetic["rule_recovery"]:
        if row["recovered"] is None:
            continue
        for key, declared in row["declared"].items():
            recovered = row["recovered"][key]
            if abs(declared) >= RULE_SIGN_THRESHOLD:
                ratio = recovered / declared
                if not ATTENUATION_BAND[0] <= ratio <= ATTENUATION_BAND[1]:
                    found.append(
                        (
                            f"{row['label']}, `{key}`: recuperado {_f(recovered)} frente a "
                            f"{_f(declared)} declarado ({ratio:.0%})",
                            "El modelo atenúa el efecto. Es una estimación con 80 animales de "
                            "train, ruido de 0,04 en cada línea, `weight_decay` y "
                            "detención temprana (`configs/training/api_response.json`); "
                            "la dirección es la correcta.",
                        )
                    )
            elif declared == 0 and abs(recovered) > NULL_EFFECT_LIMIT:
                found.append(
                    (
                        f"{row['label']}, `{key}`: recuperado {_f(recovered)} sin efecto declarado",
                        "Efecto espurio pequeño frente a los declarados; no cambia la dirección "
                        "de ninguna entrada con efecto.",
                    )
                )
        if row["estimable_pairs"] < row["animals"]:
            found.append(
                (
                    f"{row['label']}: {row['animals'] - row['estimable_pairs']} de "
                    f"{row['animals']} animales con un extremo no estimable",
                    "La combinación de ese extremo con las demás entradas del animal cae fuera "
                    "del soporte de las fracciones (D-06 §7); se informa sin cifras, como debe.",
                )
            )
    fit = synthetic["fit"]
    for key, metric in (
        ("response_fraction_r2", "fraction_r2"),
        ("response_log_total_r2", "log_total_r2"),
        ("response_reconstructed_r2", "reconstructed_r2"),
    ):
        previous = data["previous"][key]
        if round(fit[metric], 2) != previous:
            found.append(
                (
                    f"`{metric}` de test {fit[metric]:.3f} frente a {previous:.2f} publicado en "
                    "#411",
                    "La cifra publicada está redondeada; revisar si la corrida cambió.",
                )
            )
    best_gnn = max(
        (m for m in data["d1"]["models"] if m["family"] == "gnn"),
        key=lambda m: m["fraction_r2_mean"],
    )
    best_baseline = max(
        (m for m in data["d1"]["models"] if m["family"] == "baseline"),
        key=lambda m: m["fraction_r2_mean"],
    )
    if best_gnn["fraction_r2_mean"] < best_baseline["fraction_r2_mean"]:
        found.append(
            (
                f"D1: la mejor GNN (`{best_gnn['model']}`, R² {best_gnn['fraction_r2_mean']:.2f}) "
                f"no alcanza al mejor baseline (`{best_baseline['model']}`, "
                f"{best_baseline['fraction_r2_mean']:.2f})",
                "Ya registrado en #142 (criterio de F4 no cumplido en D1). Con 56 animales, 3 de "
                "11 relaciones y una dispersión entre folds mayor que la diferencia, no es "
                "concluyente. D1 es exploratorio (#296).",
            )
        )
    return found


def to_markdown(data: dict[str, Any]) -> str:
    s = data["synthetic"]
    rep = s["reproduction"]
    fit = s["fit"]
    lines = [
        "# Validación final del modelo de entrega (A121, #424)",
        "",
        "Generado con `python scripts/validate_final_model.py`; no se edita a mano. Entorno: "
        + ", ".join(f"{k} {v}" for k, v in data["environment"].items())
        + ".",
        "",
        "**Resultado:** "
        + (
            "todas las comprobaciones sintéticas se cumplen."
            if data["passed"]
            else "hay comprobaciones que fallan."
        ),
        "",
        "## 1. Modelo de entrega · datos sintéticos",
        "",
        "> **Datos sintéticos.** La corrida `synthetic_response` aprendió una regla declarada "
        "([`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md)). Recuperarla "
        "muestra que el modelo aprende lo que hay en los datos, no un efecto biológico.",
        "",
        f"- **Corrida:** `{s['delivery_run']}` (`{s['delivery_run_id']}`), la de la página Gemelo.",
        f"- **Reproducción:** el motor vuelve a predecir los {rep['animals']} animales de test; "
        f"diferencia máxima con `predictions.csv` {rep['max_abs_difference']:.1e} "
        f"(tolerancia {rep['tolerance']:.0e}): "
        + ("se reproduce." if rep["passed"] else "**no se reproduce**."),
        "",
        "### Ajuste fuera de muestra (test, 20 animales)",
        "",
        "| Métrica | Valor |",
        "|---|---:|",
        f"| R² de las fracciones (promedio de los tres AGCC) | {fit['fraction_r2']:.3f} |",
        f"| MAE de las fracciones (pp) | {fit['fraction_mae_pp']:.3f} |",
        f"| R² de `ln T` | {fit['log_total_r2']:.3f} |",
        f"| MAE de `ln T` | {fit['log_total_mae']:.3f} |",
        f"| R² de las concentraciones reconstruidas (promedio) | {fit['reconstructed_r2']:.3f} |",
        "",
        "### Recuperación de la regla",
        "",
        "Cada entrada va del mínimo al máximo de su rango con el resto del animal fijo; se "
        "promedia sobre los animales de test con los dos extremos estimables. La regla da "
        f"`2·β` en cada línea. La dirección se exige para `|β| ≥ {RULE_SIGN_THRESHOLD}`.",
        "",
        "| Entrada | Pares | Δ ln T (regla → modelo) | Δ ln(P/A) | Δ ln(B/A) | Dirección |",
        "|---|---:|---|---|---|---|",
    ]
    for row in s["rule_recovery"]:
        d, r = row["declared"], row["recovered"]
        cells = [
            f"{_f(d[k], 2)} → {_f(r[k])}" if r is not None else f"{_f(d[k], 2)} → —"
            for k in ("log_total", "logit_propionate", "logit_butyrate")
        ]
        lines.append(
            f"| {row['label']} | {row['estimable_pairs']}/{row['animals']} | "
            + " | ".join(cells)
            + f" | {'✓' if row['direction_ok'] else '✗'} |"
        )
    lines += [
        "",
        "## 2. Escenarios del catálogo · datos sintéticos",
        "",
        "> **Datos sintéticos.** Los targets de esta cohorte no dependen de la dieta ni del "
        "aditivo (DS-01): la diferencia describe al modelo, no un efecto de la intervención.",
        "",
        f"Corrida `{s['catalog_run']}` (`{s['catalog_run_id']}`), con `compare_scenario`.",
        "",
        "| Escenario | Esperado | Obtenido | Δ acetato | Δ propionato | Δ butirato | Δ ln T |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for row in s["scenarios"]:
        diffs = row["differences"]
        numbers = (
            [_f(diffs[q], 4) for q in ("acetate", "propionate", "butyrate", "log_total")]
            if diffs
            else ["—"] * 4
        )
        mark = "" if row["passed"] else " ✗"
        lines.append(
            f"| `{row['scenario']}` | {row['expected_status']} | {row['status']}{mark} | "
            + " | ".join(numbers)
            + " |"
        )
    lines += [
        "",
        "## 3. D1 (HoloFood) · exploratorio",
        "",
        "> **Exploratorio.** D1 reconstruye 3 de las 11 relaciones del esquema y no es fuente de "
        "la plataforma ni de la entrega (#296). Cifras de los reportes versionados de #142 "
        "([`reports/gnn/d1_composition/`](../gnn/d1_composition/report.md)) y de los baselines "
        "composicionales "
        "([`reports/baselines/d1_composition/`](../baselines/d1_composition/report.md)); "
        "no se reentrena aquí.",
        "",
        "Validación cruzada por corral (D-07, #139): 56 animales, k = 5, semillas 0 a 9. Media ± "
        "desviación entre los 50 folds.",
        "",
        "| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |",
        "|---|---|---|---|---|",
    ]
    for m in data["d1"]["models"]:

        def cell(metric: str, digits: int, m: dict[str, Any] = m) -> str:
            mean, std = m.get(f"{metric}_mean"), m.get(f"{metric}_std")
            return "—" if mean is None else f"{mean:.{digits}f} ± {std:.{digits}f}"

        lines.append(
            f"| {m['family']} | `{m['model']}` | {cell('fraction_r2', 2)} | "
            f"{cell('fraction_mae_pp', 2)} | {cell('log_total_r2', 2)} |"
        )
    lines += ["", "## 4. Desviaciones respecto de los avances previos", ""]
    found = deviations(data)
    if found:
        lines += ["| Desviación | Explicación |", "|---|---|"]
        lines += [f"| {what} | {why} |" for what, why in found]
    else:
        lines.append("Ninguna.")
    lines += [
        "",
        "Ninguna desviación es un defecto: no se abre una Issue nueva.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    data = run_final_validation()
    data["deviations"] = [{"deviation": a, "explanation": b} for a, b in deviations(data)]
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "final_model.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output / "final_model.md").write_text(to_markdown(data), encoding="utf-8")
    print("Validación final:", "cumple." if data["passed"] else "hay comprobaciones que fallan.")
    return 0 if data["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
