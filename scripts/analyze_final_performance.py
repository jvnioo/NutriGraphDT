"""Análisis final de desempeño predictivo, coherencia e incertidumbre (A131, #426).

Corre `nutrigraphdt.performance.run_performance` y escribe en `--output` (por defecto
`reports/performance/`) `final.json` y `final.md`. Cada cifra enlaza el reporte versionado del que
sale; los baselines del modelo de entrega se entrenan aquí (segundos, sklearn). Requiere los extras
`graph` y `baselines`. Uso:

    python scripts/analyze_final_performance.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from nutrigraphdt.performance import CV_FOLDS, CV_SEEDS, run_performance

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "reports" / "performance"


def _ms(row: dict[str, Any], metric: str, seed: bool = True) -> str:
    mean = row.get(f"{metric}_mean")
    if mean is None:
        return "—"
    text = f"{mean:.2f} ± {row[f'{metric}_std']:.2f}"
    if seed and f"{metric}_seed_std" in row:
        text += f" (sem. {row[f'{metric}_seed_std']:.2f})"
    return text


def to_markdown(data: dict[str, Any]) -> str:
    d = data["delivery"]
    single = {r["model"]: r for r in d["single_split"]}
    gnn, ridge = single["homo_sage"], single["ridge"]
    lines = [
        "# Análisis final de desempeño, coherencia e incertidumbre (A131, #426)",
        "",
        "Generado con `python scripts/analyze_final_performance.py`; no se edita a mano.",
        "",
        "## 1. Modelo de entrega · datos sintéticos",
        "",
        "> **Datos sintéticos.** `synthetic_response` aprendió una regla declarada y lineal en las "
        "entradas ([`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md)). "
        "Las métricas describen cuánto de esa regla se recupera, no un efecto biológico.",
        "",
        "### Mismo test de 20 animales",
        "",
        "GNN: métricas de la corrida congelada "
        "([`metrics.csv`](../../tests/fixtures/api/frozen_runs/synthetic_response/metrics.csv); "
        "una semilla, un fold). Baselines: entrenados aquí con el mismo train (100 animales) sobre "
        "las ocho entradas.",
        "",
        "| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T | MAE ln T |",
        "|---|---|---:|---:|---:|---:|",
        *(
            f"| {r['family']} | `{r['model']}` | {r['fraction_r2']:.3f} | "
            f"{r['fraction_mae_pp']:.3f} | {r['log_total_r2']:.3f} | {r['log_total_mae']:.3f} |"
            for r in d["single_split"]
        ),
        "",
        f"### Baselines en validación cruzada (k = {CV_FOLDS}, semillas "
        f"{CV_SEEDS[0]} a {CV_SEEDS[-1]})",
        "",
        "Media ± desviación entre los 50 folds (entre paréntesis, desviación entre semillas). "
        "La GNN no se reentrena en CV aquí: la corrida congelada de la plataforma es de un fold "
        "([`limitations.md`](../../docs/models/limitations.md) M2).",
        "",
        "| Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |",
        "|---|---|---|---|",
        *(
            f"| `{r['model']}` | {_ms(r, 'fraction_r2')} | {_ms(r, 'fraction_mae_pp')} | "
            f"{_ms(r, 'log_total_r2')} |"
            for r in d["baselines_cv"]
        ),
        "",
        "## 2. Cohorte sintética de DS-01 · datos sintéticos",
        "",
        "GNN en CV por semilla y fold (A68-P2, brazo sin restricciones), desde "
        "[`comparison.csv`](../constraints/comparison/comparison.csv). Los AGCC de esta cohorte no "
        "dependen de las entradas: ninguna cifra mide capacidad predictiva.",
        "",
        "| Modelo | Folds | R² fracciones | MAE fracciones (pp) | MAE ln T |",
        "|---|---:|---|---|---|",
        *(
            f"| `{r['model']}` | {r['n_folds']} | {_ms(r, 'fraction_r2')} | "
            f"{_ms(r, 'fraction_mae_pp')} | {_ms(r, 'log_total_mae')} |"
            for r in data["ds01"]["models"]
        ),
        "",
        "## 3. D1 (HoloFood) · exploratorio",
        "",
        "> **Exploratorio** (#296): 3 de 11 relaciones, 56 animales. CV por corral (D-07, #139), "
        "desde [`gnn/d1_composition`](../gnn/d1_composition/metrics.csv) y "
        "[`baselines/d1_composition`](../baselines/d1_composition/metrics.csv).",
        "",
        "| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |",
        "|---|---|---|---|---|",
        *(
            f"| {r['family']} | `{r['model']}` | {_ms(r, 'fraction_r2')} | "
            f"{_ms(r, 'fraction_mae_pp')} | {_ms(r, 'log_total_r2')} |"
            for r in data["d1"]["models"]
        ),
        "",
        "## 4. Coherencia bioquímica",
        "",
        "Desde [`coherence.json`](../scenarios/coherence.json) (A84, revisión de Desarrollo).",
        "",
        "| Fuente | Corrida | Predicciones | VR máxima | Propionato máximo |",
        "|---|---|---:|---:|---:|",
        *(
            f"| {name} | `{c['run']}` | {c['estimable']} | {c['max_violation_rate_percent']:.1f} % "
            f"| {c['propionate_max']:.3f} |"
            for name, c in data["coherence"].items()
        ),
        "",
        "## 5. Calibración de la incertidumbre",
        "",
        "Cobertura en el test de los folds al 80 %, método elegido y calibrado, cohorte de DS-01 "
        "(#391), desde [`coverage.csv`](../uncertainty/synthetic/coverage.csv).",
        "",
        "| Salida | Observada | Desv. semillas | Wilson 95 % | Veredicto |",
        "|---|---:|---:|---|---|",
        *(
            f"| `{c['output']}` | {c['observed']:.0%} | {c['seed_std']:.0%} | "
            f"{c['wilson'][0]:.0%}–{c['wilson'][1]:.0%} | {c['verdict']} |"
            for c in data["calibration"]
        ),
        "",
        "## 6. Lectura y límites",
        "",
        "- **Modelo de entrega.** La GNN recupera la regla (R² de fracciones "
        f"{gnn['fraction_r2']:.2f}), "
        + (
            "pero un ridge sobre las ocho entradas la iguala o supera en el mismo test "
            if ridge["fraction_r2"] >= gnn["fraction_r2"]
            else "y supera a un ridge sobre las ocho entradas en el mismo test "
        )
        + f"({ridge['fraction_r2']:.2f}). "
        "Es lo esperable: la regla es lineal en esas entradas y el microbioma no responde a la "
        "dieta, así que el grafo no aporta información que el ridge no tenga. "
        "La GNN demuestra el flujo de la plataforma, no una ventaja del grafo.",
        "- **DS-01.** R² negativo: los AGCC no dependen de las entradas (DS-01); confirma que el "
        "pipeline no inventa señal.",
        "- **D1.** La mejor GNN no alcanza al mejor baseline (random forest) y la dispersión entre "
        "folds es mayor que las diferencias: no concluyente, exploratorio (#142).",
        "- **Coherencia.** Ninguna restricción activa se viola en las salidas de la plataforma; en "
        "datos sintéticos esto comprueba la mecánica, no la plausibilidad biológica.",
        "- **Incertidumbre.** Con el factor de #391 la cobertura al 80 % en test queda entre "
        f"{min(c['observed'] for c in data['calibration']):.0%} y "
        f"{max(c['observed'] for c in data['calibration']):.0%}; "
        + (
            "compatible con el nominal en todas las salidas. "
            if all(c["verdict"] == "compatible" for c in data["calibration"])
            else "con subcobertura en alguna salida. "
        )
        + "El intervalo de "
        "`synthetic_response` no está calibrado para esa cohorte.",
        "- Lista completa de limitaciones: [`limitations.md`](../../docs/models/limitations.md).",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    data = run_performance()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "final.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output / "final.md").write_text(to_markdown(data), encoding="utf-8")
    print(f"Reporte escrito en {args.output}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
