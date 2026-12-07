"""Análisis final de desempeño predictivo, coherencia e incertidumbre (A131, #426).

Junta, rotulado por fuente de datos:

1. **Modelo de entrega** (`synthetic_response`, página Gemelo): la GNN congelada (una semilla, un
   fold) frente a dos baselines sobre las ocho entradas, `dummy_mean` y `ridge`, en el mismo test.
   Los baselines se repiten además en validación cruzada (k = 5, semillas 0 a 9) para dar la
   dispersión por fold y por semilla que la corrida congelada no tiene.
2. **Cohorte sintética de DS-01** (A68-P2): GNN en CV por semilla y fold, desde
   `reports/constraints/comparison/comparison.csv`.
3. **D1 (HoloFood), exploratorio:** GNN y baselines en CV por corral, desde los reportes de #142.
4. **Coherencia** (`reports/scenarios/coherence.json`, A84) y **calibración**
   (`reports/uncertainty/synthetic/coverage.csv`, #391).

**Datos sintéticos.** La regla de `synthetic_response` es una convención: un baseline lineal sobre
las entradas la recupera casi entera, y eso describe la regla, no un efecto biológico.
"""

from __future__ import annotations

import csv
import json
import math
import random
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
PERFORMANCE_VERSION: Final[str] = "1.0.0"

RESPONSE_RUN_DIR: Final[Path] = (
    REPO_ROOT / "tests" / "fixtures" / "api" / "frozen_runs" / "synthetic_response"
)
DS01_COMPARISON: Final[Path] = (
    REPO_ROOT / "reports" / "constraints" / "comparison" / "comparison.csv"
)
D1_GNN_METRICS: Final[Path] = REPO_ROOT / "reports" / "gnn" / "d1_composition" / "metrics.csv"
D1_BASELINE_METRICS: Final[Path] = (
    REPO_ROOT / "reports" / "baselines" / "d1_composition" / "metrics.csv"
)
COHERENCE_REPORT: Final[Path] = REPO_ROOT / "reports" / "scenarios" / "coherence.json"
COVERAGE: Final[Path] = REPO_ROOT / "reports" / "uncertainty" / "synthetic" / "coverage.csv"

METRICS: Final[tuple[str, ...]] = (
    "fraction_r2",
    "fraction_mae_pp",
    "log_total_r2",
    "log_total_mae",
)
CV_FOLDS: Final[int] = 5
CV_SEEDS: Final[tuple[int, ...]] = tuple(range(10))
RESPONSE_ANIMALS: Final[int] = 120
RIDGE_ALPHA: Final[float] = 1.0


def _sample_id(seed: int) -> str:
    return f"synthetic:sample:{seed:04d}"


def response_data() -> tuple[list[str], list[list[float]], list[list[float]]]:
    """Ids, entradas `[N, 8]` y concentraciones objetivo `[N, 3]` de la cohorte con respuesta.

    Reproduce la regla de `build_response_cohort` (entradas de `sample_inputs` y AGCC de
    `scfa_response` con el ruido del animal, redondeados a 3 decimales) sin construir el grafo.
    """
    from nutrigraphdt.data.synthetic import response

    ids, features, targets = [], [], []
    for seed in range(1, RESPONSE_ANIMALS + 1):
        inputs = response.sample_inputs(seed)
        ids.append(_sample_id(seed))
        features.append([inputs[i.variable] for i in response.RESPONSE_INPUTS])
        noise = response._noise(seed)  # noqa: SLF001 - misma regla que la cohorte
        targets.append([round(v, 3) for v in response.scfa_response(inputs, noise)])
    return ids, features, targets


def _fit_predict(
    model: str,
    x_train: Sequence[Sequence[float]],
    y_train: Sequence[Sequence[float]],
    x_test: Sequence[Sequence[float]],
) -> list[list[float]]:
    """Predice `(z1, z2, ln T)` con `dummy_mean` o `ridge` (entradas estandarizadas)."""
    import numpy as np
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    from nutrigraphdt.models.composition import compositional_target

    outputs = np.array([compositional_target(*row).model_output for row in y_train])
    if model == "dummy_mean":
        return [list(outputs.mean(axis=0)) for _ in x_test]
    pipeline = make_pipeline(StandardScaler(), Ridge(alpha=RIDGE_ALPHA))
    pipeline.fit(np.array(x_train), outputs)
    return [list(map(float, row)) for row in pipeline.predict(np.array(x_test))]


def _metrics(
    true: Sequence[Sequence[float]], predicted: Sequence[Sequence[float]]
) -> dict[str, float]:
    from nutrigraphdt.models.composition import evaluate_composition

    report = evaluate_composition(true, predicted, "m", split="test")
    return {
        row.metric: float(row.average)
        for row in report.rows
        if row.group == "all" and row.metric in METRICS
    }


def delivery_single_split() -> list[dict[str, Any]]:
    """GNN congelada y baselines en el mismo test de 20 animales de `synthetic_response`."""
    ids, x, y = response_data()
    plan = json.loads((RESPONSE_RUN_DIR / "plan.json").read_text(encoding="utf-8"))["folds"][0]
    index = {sample: i for i, sample in enumerate(ids)}
    train = [index[s] for s in plan["train"]]
    test = [index[s] for s in plan["test"]]
    rows: list[dict[str, Any]] = []
    gnn: dict[str, float] = {}
    with (RESPONSE_RUN_DIR / "metrics.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["split"] == "test" and row["group"] == "all" and row["metric"] in METRICS:
                gnn[row["metric"]] = float(row["average"])
    rows.append({"family": "gnn", "model": "homo_sage", **gnn})
    for model in ("ridge", "dummy_mean"):
        predicted = _fit_predict(
            model, [x[i] for i in train], [y[i] for i in train], [x[i] for i in test]
        )
        rows.append(
            {"family": "baseline", "model": model, **_metrics([y[i] for i in test], predicted)}
        )
    return rows


def delivery_baselines_cv() -> list[dict[str, Any]]:
    """Baselines en CV (k = 5, semillas 0 a 9) sobre los 120 animales: media y dispersión."""
    _, x, y = response_data()
    out: list[dict[str, Any]] = []
    for model in ("ridge", "dummy_mean"):
        per_fold: list[dict[str, float]] = []
        per_seed: list[dict[str, float]] = []
        for seed in CV_SEEDS:
            order = list(range(len(x)))
            random.Random(seed).shuffle(order)
            seed_rows = []
            for fold in range(CV_FOLDS):
                test = order[fold::CV_FOLDS]
                train = [i for i in order if i not in set(test)]
                predicted = _fit_predict(
                    model, [x[i] for i in train], [y[i] for i in train], [x[i] for i in test]
                )
                seed_rows.append(_metrics([y[i] for i in test], predicted))
            per_fold.extend(seed_rows)
            per_seed.append({m: statistics.fmean(r[m] for r in seed_rows) for m in METRICS})
        row: dict[str, Any] = {"family": "baseline", "model": model, "n_folds": len(per_fold)}
        for m in METRICS:
            row[f"{m}_mean"] = statistics.fmean(r[m] for r in per_fold)
            row[f"{m}_std"] = statistics.stdev(r[m] for r in per_fold)
            row[f"{m}_seed_std"] = statistics.stdev(r[m] for r in per_seed)
        out.append(row)
    return out


def ds01_cv(path: Path = DS01_COMPARISON) -> list[dict[str, Any]]:
    """GNN de la cohorte sintética de DS-01 en CV (brazo sin restricciones), A68-P2."""
    rows = []
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["dataset"] != "d1" and row["arm"] == "free" and row["group"] == "all":
                rows.append(
                    {
                        "family": "gnn",
                        "model": row["model"],
                        "n_folds": int(row["n_folds"]),
                        **{
                            f"{m}_{s}": float(row[f"{m}_{s}"])
                            for m in ("fraction_r2", "fraction_mae_pp", "log_total_mae")
                            for s in ("mean", "std")
                        },
                    }
                )
    return sorted(rows, key=lambda r: -r["fraction_r2_mean"])


def d1_cv() -> list[dict[str, Any]]:
    """GNN y baselines de D1 en CV por corral: media, dispersión por fold y por semilla."""
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for family, path in (("gnn", D1_GNN_METRICS), ("baseline", D1_BASELINE_METRICS)):
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row["split"] != "cv" or row["group"] != "all":
                    continue
                for m in METRICS:
                    for stat in ("mean", "std", "seed_std", "n"):
                        if row["metric"] == f"{m}_{stat}":
                            entry = out.setdefault(
                                (family, row["model"]), {"family": family, "model": row["model"]}
                            )
                            entry[f"{m}_{stat}"] = float(row["average"])
    return sorted(out.values(), key=lambda r: (r["family"], -r["fraction_r2_mean"]))


def coherence_summary(path: Path = COHERENCE_REPORT) -> dict[str, Any]:
    """Predicciones revisadas y tasa de violación de A84, leídas de `coherence.json`."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        name: {
            "run": data[name]["run"],
            "estimable": data[name]["estimable"],
            "max_violation_rate_percent": max(
                r["violation_rate_percent"] for r in data[name]["constraints"]
            ),
            "propionate_max": data[name]["ranges"]["propionate_max"],
        }
        for name in ("catalog", "twin")
    }


def calibration_summary(path: Path = COVERAGE) -> list[dict[str, Any]]:
    """Cobertura en el test de los folds al 80 %, método elegido y calibrado (#391)."""
    rows = []
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if (
                row["subset"] == "test"
                and row["method"] == "selected"
                and row["calibrated"] == "True"
                and math.isclose(float(row["level"]), 0.8)
                and row["day"] == "all"
            ):
                rows.append(
                    {
                        "output": row["output"],
                        "observed": float(row["observed"]),
                        "seed_std": float(row["seed_std"]),
                        "wilson": [float(row["wilson_low"]), float(row["wilson_high"])],
                        "verdict": row["verdict"],
                    }
                )
    return rows


def run_performance() -> dict[str, Any]:
    """Junta todas las secciones del análisis final (A131) en un diccionario serializable."""
    return {
        "performance_version": PERFORMANCE_VERSION,
        "delivery": {
            "is_synthetic": True,
            "run": "synthetic_response",
            "single_split": delivery_single_split(),
            "baselines_cv": delivery_baselines_cv(),
        },
        "ds01": {"is_synthetic": True, "models": ds01_cv()},
        "d1": {"is_exploratory": True, "models": d1_cv()},
        "coherence": coherence_summary(),
        "calibration": calibration_summary(),
    }


__all__ = [
    "CV_FOLDS",
    "CV_SEEDS",
    "METRICS",
    "PERFORMANCE_VERSION",
    "calibration_summary",
    "coherence_summary",
    "d1_cv",
    "delivery_baselines_cv",
    "delivery_single_split",
    "ds01_cv",
    "response_data",
    "run_performance",
]
