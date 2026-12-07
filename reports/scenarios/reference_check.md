# Salidas del simulador en los escenarios de referencia (A83, #417)

> **Datos sintéticos.** Los targets sintéticos no dependen de la dieta ni del aditivo (DS-01): una diferencia describe al modelo, no un efecto de la intervención.

Generado con `python scripts/check_reference_scenarios.py`; no se edita a mano. Criterios de [`scenario-comparison.md`](../../docs/models/scenario-comparison.md).

- **Corrida:** `synthetic` (`20261113-031630_homo_sage_with_inferred_s0_f0`), checkpoint `5765323c7724`.
- **Entorno:** python 3.13.17, torch 2.15.0+cpu, torch_geometric 2.8.1, pydantic 2.14.4.
- **Resultado:** todos los criterios se cumplen.

## Salidas

Diferencia `intervenido − basal`: fracciones molares (adimensionales) y `ln(T_int / T_basal)`.

| Escenario | Intervención | Esperado | Obtenido | Δ acetato | Δ propionato | Δ butirato | Δ ln T |
|---|---|---|---|---:|---:|---:|---:|
| `additive-dose-control` | `additive.dose` = 0 | no_estimable | no_estimable | — | — | — | — |
| `additive-dose-null` | `additive.dose` = 1e+09 | estimable | estimable | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| `basal` | — | estimable | estimable | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| `crude-protein-195` | `diet.composition.crude_protein` = 195 | estimable | estimable | +0.001254 | +0.001885 | -0.003139 | +0.008251 |
| `crude-protein-270` | `diet.composition.crude_protein` = 270 | estimable | estimable | -0.002369 | -0.006068 | +0.008438 | -0.026991 |
| `crude-protein-null` | `diet.composition.crude_protein` = 215 | estimable | estimable | +0.000000 | +0.000000 | +0.000000 | +0.000000 |

## Criterios

| Criterio | Qué se comprueba |
|---|---|
| C1 | Estado igual al esperado del escenario. |
| C2 | Basal e intervenido con el mismo checkpoint (corrida y SHA-256). |
| C3 | Si no es estimable: sin números y con motivo. |
| C4 | Si es estimable: una diferencia por cantidad, unidades de A93, fracciones que suman 1 y diferencias que suman 0. |
| C5 | Intervención nula: diferencia cero exacta. |
| C6 | Advertencias de efecto no causal, de diferencia del modelo y de datos sintéticos. |
| C7 | Advertencia de extrapolación si y solo si la entrada no se observó en el train. |

| Escenario | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|
| `additive-dose-control` | ✓ | ✓ | ✓ | n/a | n/a | ✓ | ✓ |
| `additive-dose-null` | ✓ | ✓ | n/a | ✓ | ✓ | ✓ | ✓ |
| `basal` | ✓ | ✓ | n/a | ✓ | n/a | ✓ | n/a |
| `crude-protein-195` | ✓ | ✓ | n/a | ✓ | n/a | ✓ | ✓ |
| `crude-protein-270` | ✓ | ✓ | n/a | ✓ | n/a | ✓ | ✓ |
| `crude-protein-null` | ✓ | ✓ | n/a | ✓ | ✓ | ✓ | ✓ |

`n/a`: el criterio no aplica al escenario (C3 solo a los no estimables, C4 a los estimables, C5 a las intervenciones nulas, C7 a los que tienen intervención).

## Motivos de los no estimables

- `additive-dose-control`: intervenido: acetate = 0 fuera de [0.500372, 0.734653]
- `additive-dose-control`: intervenido: propionate = 0 fuera de [0.129717, 0.334962]
- `additive-dose-control`: intervenido: butyrate = 1 fuera de [0.125918, 0.284607]
