# Validación final del modelo de entrega (A121, #424)

Generado con `python scripts/validate_final_model.py`; no se edita a mano. Entorno: python 3.13.17, torch 2.15.0+cpu, torch_geometric 2.8.1, pydantic 2.14.4.

**Resultado:** todas las comprobaciones sintéticas se cumplen.

## 1. Modelo de entrega · datos sintéticos

> **Datos sintéticos.** La corrida `synthetic_response` aprendió una regla declarada ([`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md)). Recuperarla muestra que el modelo aprende lo que hay en los datos, no un efecto biológico.

- **Corrida:** `synthetic_response` (`20261203-011006_homo_sage_with_inferred_s0_f0`), la de la página Gemelo.
- **Reproducción:** el motor vuelve a predecir los 20 animales de test; diferencia máxima con `predictions.csv` 1.2e-07 (tolerancia 1e-04): se reproduce.

### Ajuste fuera de muestra (test, 20 animales)

| Métrica | Valor |
|---|---:|
| R² de las fracciones (promedio de los tres AGCC) | 0.915 |
| MAE de las fracciones (pp) | 0.711 |
| R² de `ln T` | 0.919 |
| MAE de `ln T` | 0.044 |
| R² de las concentraciones reconstruidas (promedio) | 0.878 |

### Recuperación de la regla

Cada entrada va del mínimo al máximo de su rango con el resto del animal fijo; se promedia sobre los animales de test con los dos extremos estimables. La regla da `2·β` en cada línea. La dirección se exige para `|β| ≥ 0.12`.

| Entrada | Pares | Δ ln T (regla → modelo) | Δ ln(P/A) | Δ ln(B/A) | Dirección |
|---|---:|---|---|---|---|
| Proteína bruta | 19/20 | -0.24 → -0.232 | +0.60 → +0.518 | +0.00 → +0.023 | ✓ |
| Fibra bruta | 19/20 | +0.60 → +0.582 | -0.20 → -0.200 | +0.90 → +0.792 | ✓ |
| Grasa bruta | 20/20 | +0.00 → +0.002 | +0.00 → +0.013 | +0.00 → -0.009 | ✓ |
| Energía metabolizable | 20/20 | +0.30 → +0.225 | +0.00 → +0.030 | +0.00 → +0.018 | ✓ |
| Calcio | 20/20 | +0.00 → -0.009 | +0.00 → -0.001 | +0.00 → -0.016 | ✓ |
| Fósforo total | 20/20 | +0.00 → -0.022 | +0.00 → -0.020 | +0.00 → -0.039 | ✓ |
| Dosis del probiótico | 19/20 | +0.24 → +0.245 | +0.00 → +0.017 | +0.60 → +0.546 | ✓ |
| Edad | 20/20 | +0.40 → +0.406 | -0.30 → -0.287 | +0.00 → +0.046 | ✓ |

## 2. Escenarios del catálogo · datos sintéticos

> **Datos sintéticos.** Los targets de esta cohorte no dependen de la dieta ni del aditivo (DS-01): la diferencia describe al modelo, no un efecto de la intervención.

Corrida `synthetic` (`20261113-031630_homo_sage_with_inferred_s0_f0`), con `compare_scenario`.

| Escenario | Esperado | Obtenido | Δ acetato | Δ propionato | Δ butirato | Δ ln T |
|---|---|---|---:|---:|---:|---:|
| `additive-dose-control` | no_estimable | no_estimable | — | — | — | — |
| `additive-dose-null` | estimable | estimable | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| `basal` | estimable | estimable | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| `crude-protein-195` | estimable | estimable | +0.0013 | +0.0019 | -0.0031 | +0.0083 |
| `crude-protein-270` | estimable | estimable | -0.0024 | -0.0061 | +0.0084 | -0.0270 |
| `crude-protein-null` | estimable | estimable | +0.0000 | +0.0000 | +0.0000 | +0.0000 |

## 3. D1 (HoloFood) · exploratorio

> **Exploratorio.** D1 reconstruye 3 de las 11 relaciones del esquema y no es fuente de la plataforma ni de la entrega (#296). Cifras de los reportes versionados de #142 ([`reports/gnn/d1_composition/`](../gnn/d1_composition/report.md)) y de los baselines composicionales ([`reports/baselines/d1_composition/`](../baselines/d1_composition/report.md)); no se reentrena aquí.

Validación cruzada por corral (D-07, #139): 56 animales, k = 5, semillas 0 a 9. Media ± desviación entre los 50 folds.

| Familia | Modelo | R² fracciones | MAE fracciones (pp) | R² ln T |
|---|---|---|---|---|
| baseline | `random_forest` | 0.15 ± 0.27 | 3.80 ± 0.71 | -0.27 ± 0.59 |
| baseline | `elasticnet` | 0.07 ± 0.32 | 3.95 ± 0.70 | -0.41 ± 0.79 |
| baseline | `ridge_design` | 0.06 ± 0.29 | 3.98 ± 0.72 | -0.34 ± 0.45 |
| baseline | `day_only` | 0.04 ± 0.30 | 4.03 ± 0.64 | -0.32 ± 0.72 |
| baseline | `hist_gradient_boosting` | -0.11 ± 0.35 | 4.27 ± 0.67 | -0.84 ± 1.39 |
| baseline | `dummy_mean` | -0.24 ± 0.30 | 4.63 ± 0.75 | -0.32 ± 0.51 |
| baseline | `ridge` | -0.55 ± 1.99 | 4.40 ± 1.54 | -0.63 ± 0.94 |
| gnn | `homo_sage` | 0.07 ± 0.31 | 3.89 ± 0.66 | -0.35 ± 0.61 |
| gnn | `hetero_gat` | 0.06 ± 0.33 | 3.95 ± 0.68 | -0.38 ± 0.71 |
| gnn | `hetero_sage` | 0.04 ± 0.27 | 3.94 ± 0.66 | -0.38 ± 0.54 |

## 4. Desviaciones respecto de los avances previos

| Desviación | Explicación |
|---|---|
| Proteína bruta: 1 de 20 animales con un extremo no estimable | La combinación de ese extremo con las demás entradas del animal cae fuera del soporte de las fracciones (D-06 §7); se informa sin cifras, como debe. |
| Fibra bruta: 1 de 20 animales con un extremo no estimable | La combinación de ese extremo con las demás entradas del animal cae fuera del soporte de las fracciones (D-06 §7); se informa sin cifras, como debe. |
| Energía metabolizable, `log_total`: recuperado +0.225 frente a +0.300 declarado (75%) | El modelo atenúa el efecto. Es una estimación con 80 animales de train, ruido de 0,04 en cada línea, `weight_decay` y detención temprana (`configs/training/api_response.json`); la dirección es la correcta. |
| Dosis del probiótico: 1 de 20 animales con un extremo no estimable | La combinación de ese extremo con las demás entradas del animal cae fuera del soporte de las fracciones (D-06 §7); se informa sin cifras, como debe. |
| D1: la mejor GNN (`homo_sage`, R² 0.07) no alcanza al mejor baseline (`random_forest`, 0.15) | Ya registrado en #142 (criterio de F4 no cumplido en D1). Con 56 animales, 3 de 11 relaciones y una dispersión entre folds mayor que la diferencia, no es concluyente. D1 es exploratorio (#296). |

Ninguna desviación es un defecto: no se abre una Issue nueva.
