# Coherencia bioquímica de las salidas de los escenarios (A84, #418)

> **Revisión de Desarrollo, no aprobación de Investigación.** Comprueba las restricciones activas del código sobre las predicciones que muestra la plataforma.

> **Datos sintéticos.** Una predicción coherente con las restricciones no es un resultado biológico.

Generado con `python scripts/check_scenario_coherence.py`; no se edita a mano.

## Predicciones revisadas

| Fuente | Corrida | Estimables | No estimables (excluidas) |
|---|---|---:|---:|
| Catálogo (basal e intervenido de cada escenario, A83) | `synthetic` | 11 | 1 |
| Página Gemelo (test: basal y cada entrada en sus extremos, A121) | `synthetic_response` | 337 | 3 |

## Restricciones

| Restricción | Espacio | Catálogo: VR % | Gemelo: VR % | Peor magnitud |
|---|---|---:|---:|---:|
| `structural.non_negative.fractions.acetate` | fractions | 0.0 | 0.0 | 0 |
| `structural.non_negative.fractions.propionate` | fractions | 0.0 | 0.0 | 0 |
| `structural.non_negative.fractions.butyrate` | fractions | 0.0 | 0.0 | 0 |
| `structural.non_negative.concentrations.acetate` | concentrations | 0.0 | 0.0 | 0 |
| `structural.non_negative.concentrations.propionate` | concentrations | 0.0 | 0.0 | 0 |
| `structural.non_negative.concentrations.butyrate` | concentrations | 0.0 | 0.0 | 0 |
| `structural.simplex_closure` | fractions | 0.0 | 0.0 | 0 |
| `d06.hydrogen.propionate_bound` | fractions | 0.0 | 0.0 | 0 |

## Rango de las predicciones

| Fuente | Acetato | Propionato | Butirato | ln T |
|---|---|---|---|---|
| Catálogo | 0.615–0.619 | 0.156–0.164 | 0.217–0.229 | 4.410–4.445 |
| Gemelo | 0.521–0.665 | 0.169–0.336 | 0.083–0.274 | 3.844–4.953 |

## Hallazgos

| Hallazgo | Estado | Evidencia | Fuente |
|---|---|---|---|
| Cierre de las fracciones (`sum(p) = 1`, tolerancia 1e-6) | coherente | VR 0 % en las dos fuentes. | [`constraints.md`](../../docs/models/constraints.md) (cierre simplex) |
| No negatividad de fracciones y concentraciones | coherente | VR 0 % en las dos fuentes. Es una garantía matemática de la inversa `softmax · exp(ln T)`, no evidencia de mejora del modelo. | [`constraints.md`](../../docs/models/constraints.md) (política `intrinsic_softmax`) |
| Cota de propionato de D-06 (`p_p ≤ 2/3`) | coherente | VR 0 %; propionato máximo 0.336. D-06 se derivó para el ciego de D1 con los supuestos S1–S3: en datos sintéticos solo comprueba la mecánica, no la plausibilidad biológica. | [D-06 v1](../../docs/research/D-06%20%E2%80%94%20Restricciones%20bioqu%C3%ADmicas%20para%20D1.md) §3.5 |
| Predicciones no estimables (4) | coherente | No llevan cifras y no entran en la revisión; entre ellas la composición degenerada de `additive-dose-control` (A83). | D-06 §7; [`scenario-support.md`](../../docs/models/scenario-support.md) |
| Total de AGCC entre 46.7 y 141.6 mmol/kg | sin fuente | Ninguna restricción aprobada acota el total. Pregunta abierta para Investigación en #431; no bloquea esta revisión. | [`constraints.md`](../../docs/models/constraints.md) (la cota no es el balance completo de Wolin) |
| Lactato y succinato | sin fuente | El modelo no los predice (contrato v2: acetato, propionato y butirato); no hay restricción que revisar. | [`response-cohort.md`](../../docs/synthetic-dataset/response-cohort.md) |

Estados: **coherente** (la restricción se cumple), **a revisar** (hay violaciones), **sin fuente** (no hay una restricción aprobada contra la que revisar).
