# Análisis final de desempeño, coherencia e incertidumbre (A131, #426)

Generado con `python scripts/analyze_final_performance.py`; no se edita a mano.

## 1. Modelo de entrega · datos sintéticos

> **Datos sintéticos.** `synthetic_response` aprendió una regla declarada y lineal en las entradas ([`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md)). Las métricas describen cuánto de esa regla se recupera, no un efecto biológico.

### Mismo test de 20 animales

GNN: métricas de la corrida congelada ([`metrics.csv`](../../tests/fixtures/api/frozen_runs/synthetic_response/metrics.csv); una semilla, un fold). Baselines: entrenados aquí con el mismo train (100 animales) sobre las ocho entradas.

| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T | MAE ln T |
|---|---|---:|---:|---:|---:|
| gnn | `homo_sage` | 0.915 | 0.711 | 0.919 | 0.044 |
| baseline | `ridge` | 0.933 | 0.631 | 0.933 | 0.040 |
| baseline | `dummy_mean` | -0.344 | 2.782 | -0.319 | 0.179 |

### Baselines en validación cruzada (k = 5, semillas 0 a 9)

Media ± desviación entre los 50 folds (entre paréntesis, desviación entre semillas). La GNN no se reentrena en CV aquí: la corrida congelada de la plataforma es de un fold ([`limitations.md`](../../docs/models/limitations.md) M2).

| Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |
|---|---|---|---|
| `ridge` | 0.97 ± 0.01 (sem. 0.00) | 0.56 ± 0.05 (sem. 0.01) | 0.97 ± 0.02 (sem. 0.00) |
| `dummy_mean` | -0.06 ± 0.08 (sem. 0.03) | 3.46 ± 0.33 (sem. 0.01) | -0.06 ± 0.15 (sem. 0.07) |

## 2. Cohorte sintética de DS-01 · datos sintéticos

GNN en CV por semilla y fold (A68-P2, brazo sin restricciones), desde [`comparison.csv`](../constraints/comparison/comparison.csv). Los AGCC de esta cohorte no dependen de las entradas: ninguna cifra mide capacidad predictiva.

| Modelo | Folds | R² fracciones | MAE fracciones (pp) | MAE ln T |
|---|---:|---|---|---|
| `homo_sage` | 50 | -0.23 ± 0.28 | 5.10 ± 0.65 | 0.12 ± 0.02 |
| `hetero_sage` | 50 | -0.27 ± 0.26 | 5.15 ± 0.67 | 0.12 ± 0.02 |
| `hetero_gat` | 50 | -0.29 ± 0.32 | 5.18 ± 0.65 | 0.12 ± 0.02 |

## 3. D1 (HoloFood) · exploratorio

> **Exploratorio** (#296): 3 de 11 relaciones, 56 animales. CV por corral (D-07, #139), desde [`gnn/d1_composition`](../gnn/d1_composition/metrics.csv) y [`baselines/d1_composition`](../baselines/d1_composition/metrics.csv).

| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |
|---|---|---|---|---|
| baseline | `random_forest` | 0.15 ± 0.27 (sem. 0.08) | 3.80 ± 0.71 (sem. 0.05) | -0.27 ± 0.59 (sem. 0.21) |
| baseline | `elasticnet` | 0.07 ± 0.32 (sem. 0.13) | 3.95 ± 0.70 (sem. 0.15) | -0.41 ± 0.79 (sem. 0.30) |
| baseline | `ridge_design` | 0.06 ± 0.29 (sem. 0.08) | 3.98 ± 0.72 (sem. 0.07) | -0.34 ± 0.45 (sem. 0.17) |
| baseline | `day_only` | 0.04 ± 0.30 (sem. 0.09) | 4.03 ± 0.64 (sem. 0.07) | -0.32 ± 0.72 (sem. 0.21) |
| baseline | `hist_gradient_boosting` | -0.11 ± 0.35 (sem. 0.20) | 4.27 ± 0.67 (sem. 0.25) | -0.84 ± 1.39 (sem. 0.44) |
| baseline | `dummy_mean` | -0.24 ± 0.30 (sem. 0.11) | 4.63 ± 0.75 (sem. 0.05) | -0.32 ± 0.51 (sem. 0.20) |
| baseline | `ridge` | -0.55 ± 1.99 (sem. 0.81) | 4.40 ± 1.54 (sem. 0.46) | -0.63 ± 0.94 (sem. 0.37) |
| gnn | `homo_sage` | 0.07 ± 0.31 (sem. 0.12) | 3.89 ± 0.66 (sem. 0.14) | -0.35 ± 0.61 (sem. 0.19) |
| gnn | `hetero_gat` | 0.06 ± 0.33 (sem. 0.12) | 3.95 ± 0.68 (sem. 0.17) | -0.38 ± 0.71 (sem. 0.26) |
| gnn | `hetero_sage` | 0.04 ± 0.27 (sem. 0.09) | 3.94 ± 0.66 (sem. 0.14) | -0.38 ± 0.54 (sem. 0.14) |

## 4. Coherencia bioquímica

Desde [`coherence.json`](../scenarios/coherence.json) (A84, revisión de Desarrollo).

| Fuente | Corrida | Predicciones | VR máxima | Propionato máximo |
|---|---|---:|---:|---:|
| catalog | `synthetic` | 11 | 0.0 % | 0.164 |
| twin | `synthetic_response` | 337 | 0.0 % | 0.336 |

## 5. Calibración de la incertidumbre

Cobertura en el test de los folds al 80 %, método elegido y calibrado, cohorte de DS-01 (#391), desde [`coverage.csv`](../uncertainty/synthetic/coverage.csv).

| Salida | Observada | Desv. semillas | Wilson 95 % | Veredicto |
|---|---:|---:|---|---|
| `acetate` | 72% | 7% | 59%–81% | compatible |
| `butyrate` | 76% | 7% | 65%–86% | compatible |
| `log_butyrate_acetate` | 74% | 7% | 61%–83% | compatible |
| `log_propionate_acetate` | 75% | 6% | 63%–84% | compatible |
| `log_total` | 72% | 7% | 59%–81% | compatible |
| `propionate` | 79% | 4% | 68%–88% | compatible |

## 6. Lectura y límites

- **Modelo de entrega.** La GNN recupera la regla (R² de fracciones 0.92), pero un ridge sobre las ocho entradas la iguala o supera en el mismo test (0.93). Es lo esperable: la regla es lineal en esas entradas y el microbioma no responde a la dieta, así que el grafo no aporta información que el ridge no tenga. La GNN demuestra el flujo de la plataforma, no una ventaja del grafo.
- **DS-01.** R² negativo: los AGCC no dependen de las entradas (DS-01); confirma que el pipeline no inventa señal.
- **D1.** La mejor GNN no alcanza al mejor baseline (random forest) y la dispersión entre folds es mayor que las diferencias: no concluyente, exploratorio (#142).
- **Coherencia.** Ninguna restricción activa se viola en las salidas de la plataforma; en datos sintéticos esto comprueba la mecánica, no la plausibilidad biológica.
- **Incertidumbre.** Con el factor de #391 la cobertura al 80 % en test queda entre 72% y 79%; compatible con el nominal en todas las salidas. El intervalo de `synthetic_response` no está calibrado para esa cohorte.
- Lista completa de limitaciones: [`limitations.md`](../../docs/models/limitations.md).
