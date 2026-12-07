# Comparación entre escenarios nutricionales (A85, #419)

> **Datos sintéticos.** Los targets de la cohorte no dependen de la dieta ni del aditivo (DS-01). Una diferencia entre escenarios es la de dos predicciones del mismo modelo: describe al modelo, **no es un efecto biológico ni causal**.

Generado con `python scripts/compare_scenarios.py`; no se edita a mano.

- **Corrida:** `synthetic` (`20261113-031630_homo_sage_with_inferred_s0_f0`).
- **Intervalo:** `mc_dropout_calibrado` al 80%; calibrado con el factor de reports/uncertainty/synthetic (50 folds de synthetic_cohort; cobertura en el test al 80 %: log_propionate_acetate 74 %, log_butyrate_acetate 71 %, log_total 71 %, acetate 71 %, propionate 78 %, butyrate 76 %).
- **Soporte:** una predicción fuera del soporte de las fracciones del train es `no_estimable` y no lleva cifras (D-06 §7).

## Predicción de cada escenario

Valor puntual [intervalo al 80%]. Fracciones molares; `ln T` con `T` en mmol/kg.

| Escenario | Estado | Acetato | Propionato | Butirato | ln T |
|---|---|---|---|---|---|
| `additive-dose-control` | no_estimable | — | — | — | — |
| `additive-dose-null` | estimable | 0.617 [0.245, 0.806] | 0.162 [0.024, 0.541] | 0.220 [0.048, 0.512] | 4.436 [3.783, 5.094] |
| `basal` | estimable | 0.617 [0.245, 0.806] | 0.162 [0.024, 0.541] | 0.220 [0.048, 0.512] | 4.436 [3.783, 5.094] |
| `crude-protein-195` | estimable | 0.619 [0.267, 0.801] | 0.164 [0.028, 0.518] | 0.217 [0.052, 0.493] | 4.445 [3.824, 5.069] |
| `crude-protein-270` | estimable | 0.615 [0.192, 0.821] | 0.156 [0.016, 0.611] | 0.229 [0.038, 0.561] | 4.410 [3.643, 5.183] |
| `crude-protein-null` | estimable | 0.617 [0.245, 0.806] | 0.162 [0.024, 0.541] | 0.220 [0.048, 0.512] | 4.436 [3.783, 5.094] |

![Predicción e intervalo por escenario](figures/between.png)

## Comparaciones

Diferencia `a − b` de las predicciones puntuales. «Se superponen»: los intervalos de `a` y `b` comparten algún valor en esa cantidad.

| a | b | Estado | Δ Acetato | Δ Propionato | Δ Butirato | Δ ln T | Intervalos se superponen |
|---|---|---|---:|---:|---:|---:|---|
| `crude-protein-195` | `crude-protein-270` | estimable | +0.0036 | +0.0080 | -0.0116 | +0.0352 | sí, en todas |
| `crude-protein-195` | `basal` | estimable | +0.0013 | +0.0019 | -0.0031 | +0.0083 | sí, en todas |
| `crude-protein-270` | `basal` | estimable | -0.0024 | -0.0061 | +0.0084 | -0.0270 | sí, en todas |
| `additive-dose-control` | `additive-dose-null` | no_estimable | — | — | — | — | — |
| `crude-protein-null` | `basal` | estimable | +0.0000 | +0.0000 | +0.0000 | +0.0000 | sí, en todas |
| `additive-dose-null` | `basal` | estimable | +0.0000 | +0.0000 | +0.0000 | +0.0000 | sí, en todas |

## Lectura

- **Proteína 195 frente a 270 g/kg.** Las fracciones cambian menos de 1.2 puntos porcentuales y el total un 3.6%; los intervalos se superponen en todas las cantidades. El modelo casi no distingue los dos escenarios, lo esperable porque el train solo tiene 215 g/kg y los targets no dependen de la dieta: los dos escenarios son extrapolación y la respuesta lo advierte.
- **Dosis de aditivo 0 frente a 1 × 10⁹ UFC/kg.** La dosis 0 es `no_estimable`: la comparación no lleva cifras.
- **Intervenciones nulas.** Dan diferencia cero exacta con el basal, como exige A93.
- **Sin umbral de relevancia.** No se califica ninguna diferencia como relevante ([decisión de Investigación](../../docs/research/decision_platform_open_questions.md) §1).
