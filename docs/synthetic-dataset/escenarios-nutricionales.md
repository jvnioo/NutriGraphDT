# Escenarios nutricionales y sus supuestos (A82, #416)

Inventario de los escenarios nutricionales que simula la plataforma: qué variable cambia, con qué
valores y unidades, de dónde sale cada valor y qué se supone. Reúne lo que estaba repartido entre
DS-04/DS-05 ([`escenarios-y-pruebas-entrega.md`](escenarios-y-pruebas-entrega.md)), el catálogo de
A93 ([`configs/scenarios/`](../../configs/scenarios/README.md)) y la cohorte con respuesta declarada
de la página Gemelo ([`response-cohort.md`](response-cohort.md)). No agrega escenarios ni valores.

> **Datos sintéticos.** Todos los escenarios usan la cohorte y las corridas **sintéticas**. Los
> valores son convenciones computacionales, no rangos biológicos. Una diferencia entre un escenario
> y su basal describe al modelo, no un efecto causal de la intervención. D1 (HoloFood) es un
> resultado exploratorio fuera de la entrega ([`final-scope.md`](../process/final-scope.md)).

## Supuestos comunes

Valen para todos los escenarios, salvo que la tabla de cada uno diga otra cosa.

| # | Supuesto | Fuente |
|---|---|---|
| S1 | Solo cambian las variables declaradas en la intervención; el resto del grafo (nodos, aristas, microbioma, huésped, máscaras) es el del animal base. | `ScenarioBase.derive` (`src/nutrigraphdt/api/engine.py`); invariancia comprobada en `tests/integration/test_simulation_scenarios.py`. |
| S2 | El microbioma no responde a la dieta: taxones y funciones son los de DS-01 en todos los escenarios. | [`response-cohort.md`](response-cohort.md), «Límites». |
| S3 | Un escenario no es un efecto causal: es la predicción del modelo congelado con otra entrada. | `CAUSAL_WARNING` en cada respuesta ([`api-contract.md`](../architecture/api-contract.md)). |
| S4 | Una predicción fuera del soporte empírico de las fracciones del train se informa como `no_estimable`, sin cifras. | D-06 §7; [`scenario-support.md`](../models/scenario-support.md). |
| S5 | Una entrada que el train no observó se advierte (`COVERAGE_WARNING`) pero no cambia el estado. | [`decision_platform_open_questions.md`](../research/decision_platform_open_questions.md) §2. |
| S6 | La base de un escenario no puede tener aristas `hypothetical`: si las tiene, la predicción se rechaza. | `ScenarioBase.derive`; [`api-contract.md`](../architecture/api-contract.md). |
| S7 | No hay umbral de «diferencia relevante» entre escenarios: se informa la diferencia y su intervalo. | [`decision_platform_open_questions.md`](../research/decision_platform_open_questions.md) §1. |

## 1. Par basal / intervenido de DS-04 y DS-05

Instancias del dataset sintético (`nutrigraphdt.data.synthetic.scenarios`), no de la API. Sirven
para ejercitar los contratos de entrada y comprobar que la comparación detecta la variable
cambiada.

| Escenario | `graph_id` | Variable | Valor | Unidad | Semilla |
|---|---|---|---:|---|---:|
| Basal | `synthetic:scenario:basal:0001` | `diet.composition.crude_protein` | 215,0 | g/kg | 42 |
| Intervenido | `synthetic:scenario:intervened:0001` | `diet.composition.crude_protein` | 270,0 | g/kg | 42 |

| Supuesto | Fuente |
|---|---|
| 215 g/kg es la proteína bruta de la primera dieta del catálogo sintético. | `_DIET_CATALOG[0]` (`src/nutrigraphdt/data/synthetic/nodes.py`); `INTERVENTION_BASAL_VALUE`. |
| 270 g/kg (+25,58 %) se eligió solo para producir un cambio identificable. | Docstring de `scenarios.py`: «no refleja ninguna fuente bibliográfica». |
| Se mantienen constantes el resto de la composición, los ingredientes, `source_version` y todos los nodos de los otros siete tipos. | Docstring de `scenarios.py`; `tests/unit/test_scenarios.py`. |
| Los targets no cambian entre basal e intervenido: el generador no modela eficacia biológica. | DS-01 ([`synthetic-dataset-spec.md`](synthetic-dataset-spec.md)); [`escenarios-y-pruebas-entrega.md`](escenarios-y-pruebas-entrega.md). |

## 2. Catálogo de escenarios de referencia (A93)

Archivos de [`configs/scenarios/`](../../configs/scenarios/), validados por
`nutrigraphdt.simulation.load_catalog`. Todos usan la corrida `synthetic` y el animal base
`synthetic:sample:0017` (semilla 17, del test de la corrida). En esa cohorte la dieta y el aditivo
son iguales en todos los animales: 215 g/kg de proteína bruta y probiótico a 1 × 10⁹ UFC/kg.

| Escenario | Variable | Basal → escenario | Unidad | Origen del valor | Estado esperado |
|---|---|---|---|---|---|
| `basal` | — | — | — | — | `estimable` |
| `crude-protein-270` | `diet.composition.crude_protein` | 215 → 270 | g/kg | `INTERVENTION_INTERVENED_VALUE` (DS-04) | `estimable`, con advertencia de extrapolación |
| `crude-protein-195` | `diet.composition.crude_protein` | 215 → 195 | g/kg | `_DIET_CATALOG[1]` (dieta de trigo y cebada) | `estimable`, con advertencia de extrapolación |
| `crude-protein-null` | `diet.composition.crude_protein` | 215 → 215 | g/kg | `INTERVENTION_BASAL_VALUE` (DS-04) | `estimable`, igual al basal |
| `additive-dose-null` | `additive.dose` | 1 × 10⁹ → 1 × 10⁹ | UFC/kg | `_ADDITIVE_CATALOG[0]` (probiótico) | `estimable`, igual al basal |
| `additive-dose-control` | `additive.dose` | 1 × 10⁹ → 0 | UFC/kg | `_ADDITIVE_CATALOG[4]` (control) | `no_estimable` |

Supuestos propios del catálogo:

| Supuesto | Fuente |
|---|---|
| Cada escenario cambia una sola variable; el resto es el animal 0017. | Campo `intervention` de cada archivo; S1. |
| Las intervenciones nulas deben dar exactamente la predicción basal (control de calidad del simulador). | `null_intervention: true`; `tests/integration/test_simulation_scenarios.py`. |
| Los cambios de dieta son extrapolación: el train solo tiene 215 g/kg. Son `estimable` porque la composición predicha queda dentro del soporte. | S4, S5; [`decision_platform_open_questions.md`](../research/decision_platform_open_questions.md) §2. |
| La dosis 0 del control se expresa en UFC/kg aunque el catálogo la declare en mg/kg: con dosis 0 la unidad no cambia el valor, y la corrida solo admite `additive.dose` en UFC/kg. | `_ADDITIVE_CATALOG[4]` (`dose_unit: "mg_kg"`); [`configs/scenarios/README.md`](../../configs/scenarios/README.md). |
| Las otras dosis del catálogo de aditivos (prebiótico, fitogénico, ácido orgánico) no se usan: están en mg/kg y la interfaz no puede cambiar la unidad. | [`configs/scenarios/README.md`](../../configs/scenarios/README.md). |
| Los resultados se leen con los criterios de A93. | [`scenario-comparison.md`](../models/scenario-comparison.md). |

## 3. Entradas de la página Gemelo (cohorte con respuesta declarada, #411)

La página Gemelo usa la corrida `synthetic_response`. Un escenario es cualquier combinación de las
ocho entradas dentro de su rango de entrenamiento, sobre un animal de test; los controles no
permiten salir de él (`Control.clamp`).

| Variable | Rango | Unidad | Efecto en la regla `scfa_response` |
|---|---|---|---|
| `diet.composition.crude_protein` | 180 a 260 | g/kg | Total −, propionato + |
| `diet.composition.crude_fiber` | 25 a 65 | g/kg | Total +, propionato −, butirato + |
| `diet.composition.crude_fat` | 35 a 70 | g/kg | Ninguno |
| `diet.composition.metabolizable_energy` | 11,5 a 13,5 | MJ/kg | Total + |
| `diet.composition.calcium` | 8 a 11 | g/kg | Ninguno |
| `diet.composition.total_phosphorus` | 5,5 a 7,5 | g/kg | Ninguno |
| `additive.dose` (probiótico) | 0 a 2 × 10⁹ | UFC/kg | Total +, butirato + |
| `host.covariates.age_days` | 21 a 49 | d | Total +, propionato − |

| Supuesto | Fuente |
|---|---|
| Los rangos rodean los valores del catálogo de dietas de DS-01 y la dosis del probiótico. | `RESPONSE_INPUTS` (`src/nutrigraphdt/data/synthetic/response.py`). |
| La respuesta de los AGCC es lineal en escala logarítmica, sin interacciones, con los coeficientes de `RESPONSE_EFFECTS`. | [`response-cohort.md`](response-cohort.md). |
| Grasa, calcio y fósforo varían sin efecto, para comprobar que el modelo aprende a ignorarlos. | [`response-cohort.md`](response-cohort.md). |
| Dentro de los rangos, una combinación extrema puede quedar fuera del soporte (por ejemplo, las ocho entradas en el máximo) y se informa como `no_estimable`. | ROB-13 y E2E-11 ([`e2e-cases.md`](../process/e2e-cases.md)). |

Los escenarios concretos que se muestran en la demostración están en el
[guion](../process/demo-script.md).

## Preguntas abiertas

Valores sin fuente bibliográfica. No se inventa una; quedan como convención sintética declarada.

| # | Valor | Estado |
|---|---|---|
| P1 | 270 g/kg de proteína bruta (DS-04). | Sin fuente; elegido para producir un cambio identificable. |
| P2 | Composición de las dietas de `_DIET_CATALOG` (215 y 195 g/kg de proteína, fibra, grasa, energía, calcio, fósforo). | Convención sintética de DS-01; no cita fuente. La dieta basal de HoloFood (S-01, S-02) es otra y no alimenta la cohorte sintética. |
| P3 | Dosis del probiótico 1 × 10⁹ UFC/kg y su rango 0 a 2 × 10⁹ UFC/kg. | Convención sintética; no cita fuente. |
| P4 | Rangos de las ocho entradas de la cohorte con respuesta. | Convención sintética alrededor de los valores de DS-01. |
| P5 | Dirección y magnitud de los coeficientes de `RESPONSE_EFFECTS`. | Pregunta abierta para Investigación ya registrada en [`response-cohort.md`](response-cohort.md). |

Si Investigación aporta valores con fuente, se cambian en el código que los define, se sube la
`version` de los escenarios afectados y se vuelven a congelar las corridas que dependan de ellos.
