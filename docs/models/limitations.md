# Limitaciones del prototipo y fuentes de incertidumbre (A113, #422)

Lista única y trazable de las limitaciones de NutriGraphDT. Cada una enlaza la evidencia del
repositorio que la sostiene. Reúne lo que estaba repartido en
[`final-scope.md`](../process/final-scope.md), [`uncertainty.md`](uncertainty.md),
[`scenario-support.md`](scenario-support.md), la [model card](model-card.md) y los reportes de la
validación final. Cómo leer cada salida a la luz de estas limitaciones:
[`interpretation-criteria.md`](interpretation-criteria.md).

> **Datos sintéticos.** La plataforma de entrega usa cohortes sintéticas. Ninguna cifra describe
> animales reales ni un efecto biológico.

## 1. Datos

| # | Limitación | Evidencia |
|---|---|---|
| D1 | En la cohorte sintética de DS-01 los AGCC no dependen de la dieta ni del aditivo, y dieta, aditivo y edad son iguales en todos los animales: la corrida `synthetic` no puede mostrar un efecto de las entradas. | [`final-scope.md`](../process/final-scope.md) §5; [`synthetic-dataset-spec.md`](../synthetic-dataset/synthetic-dataset-spec.md) |
| D2 | La cohorte con respuesta declarada (página Gemelo) sigue una regla inventada, lineal en escala logarítmica y sin interacciones; el modelo no puede mostrar efectos que la regla no tiene. | [`response-cohort.md`](../synthetic-dataset/response-cohort.md), «Límites» |
| D3 | El microbioma no responde a la dieta: taxones y funciones son los de DS-01 en todos los escenarios. | [`response-cohort.md`](../synthetic-dataset/response-cohort.md), «Límites» |
| D4 | Cohortes pequeñas: 120 animales en `synthetic_response` (80 / 20 / 20) y 20 en la corrida de entrega `synthetic` (test de 4). | [`final_model.md`](../../reports/validation/final_model.md); [`reports/delivery/report.md`](../../reports/delivery/report.md) §3 |
| D5 | Los valores de los escenarios y de la regla (270 g/kg, composición de las dietas, dosis, rangos, coeficientes) no tienen fuente bibliográfica: son convenciones sintéticas. | [`escenarios-nutricionales.md`](../synthetic-dataset/escenarios-nutricionales.md), «Preguntas abiertas» |
| D6 | D1 (HoloFood) reconstruye 3 de las 11 relaciones del esquema y tiene 56 animales con los tres AGCC: no valida el flujo de dieta o aditivo y queda como resultado exploratorio. | [`final-scope.md`](../process/final-scope.md) §2; [`final-validation.md`](final-validation.md) |
| D7 | Especie y segmento (`chicken`, `cecum`) son marcadores del generador, no una población. | [`final-scope.md`](../process/final-scope.md) §6 |

## 2. Modelo

| # | Limitación | Evidencia |
|---|---|---|
| M1 | El modelo recupera la dirección de la regla, pero atenúa algunos efectos (energía metabolizable al 75 % del declarado). | [`final_model.md`](../../reports/validation/final_model.md) §4 |
| M2 | Las corridas congeladas de la plataforma son de una semilla y un fold (`seed 0`, `fold 0`): sus métricas no tienen dispersión entre particiones. | [`response-cohort.md`](../synthetic-dataset/response-cohort.md), «Corrida congelada» |
| M3 | En D1 la mejor GNN (R² de fracciones 0,07 ± 0,31) no alcanza al mejor baseline (random forest, 0,15 ± 0,27); el criterio de F4 no se cumple. | [`reports/gnn/d1_composition/report.md`](../../reports/gnn/d1_composition/report.md) |
| M4 | Las métricas sintéticas no estiman el desempeño en animales reales. | [`final-scope.md`](../process/final-scope.md) §5 |
| M5 | Una importancia del explicador describe al modelo, no un mecanismo biológico; su estabilidad no está validada. | [`final-scope.md`](../process/final-scope.md) §5; [`explanation-contract.md`](explanation-contract.md) |

## 3. Simulación

| # | Limitación | Evidencia |
|---|---|---|
| S1 | Un escenario es una predicción del modelo, no un efecto causal. | `CAUSAL_WARNING`; [`interpretation-criteria.md`](interpretation-criteria.md) G1 |
| S2 | Los escenarios de dieta del catálogo extrapolan (el train solo tiene 215 g/kg): el modelo casi no distingue 195 de 270 g/kg. | [`between.md`](../../reports/scenarios/between.md); [decisión de Investigación](../research/decision_platform_open_questions.md) §2 |
| S3 | El soporte empírico es un control de cobertura de las fracciones del train, no una restricción bioquímica. | [`scenario-support.md`](scenario-support.md), «Qué no es» |
| S4 | La cota de D-06 se derivó para el ciego de D1 con supuestos (S1–S3 de D-06): en datos sintéticos solo comprueba la mecánica. | [`constraints.md`](constraints.md); [`scenario-coherence.md`](scenario-coherence.md) |
| S5 | Ninguna restricción aprobada acota el total de AGCC. | [`coherence.md`](../../reports/scenarios/coherence.md); #431 |
| S6 | No hay umbral de diferencia relevante entre escenarios. | [Decisión de Investigación](../research/decision_platform_open_questions.md) §1 |

## 4. Plataforma

| # | Limitación | Evidencia |
|---|---|---|
| P1 | Los controles de la página Gemelo se limitan al rango de entrenamiento; la API acepta valores fuera de él (con advertencia) y rechaza los que no caben en `float32`. | [`e2e-cases.md`](../process/e2e-cases.md), ROB-09 y ROB-16; [`api-contract.md`](../architecture/api-contract.md) |
| P2 | El intervalo de `synthetic_response` no está calibrado para esa cohorte (la calibración de #391 es la de DS-01); la app lo dice. | [`response-cohort.md`](../synthetic-dataset/response-cohort.md), «Límites» |
| P3 | La app publicada en Streamlit Community Cloud se duerme y tarda cerca de un minuto en volver. | [`demo-script.md`](../process/demo-script.md), «Antes de empezar» |
| P4 | El repositorio no tiene licencia de software asignada. | [`model-card.md`](model-card.md), «Limitaciones» |

## 5. Fuentes de incertidumbre

| Fuente | Qué la produce | Cómo se informa | Evidencia |
|---|---|---|---|
| **Datos** | Ruido de la regla (`NOISE_SD = 0,04` en `ln T` y en cada logit) y tamaño de las cohortes. | No se informa por predicción; está en las métricas de test (R², MAE). | [`response-cohort.md`](../synthetic-dataset/response-cohort.md); [`final_model.md`](../../reports/validation/final_model.md) |
| **Semilla y partición** | Inicialización y reparto de animales en train, val y test. | Media ± desviación entre folds y semillas en las evaluaciones con validación cruzada (columnas `_std` y `_seed_std`); no en las corridas congeladas de la plataforma (M2). | [`cross-validation.md`](cross-validation.md); [`reports/gnn/d1_composition/metrics.csv`](../../reports/gnn/d1_composition/metrics.csv) |
| **Modelo** | Variabilidad de las predicciones del modelo congelado. | Intervalo MC-dropout al 80 % en cada predicción estimable, con el factor de calibración de #391 si la corrida lo tiene, y el rótulo «calibrado» o «sin calibrar». | [`uncertainty.md`](uncertainty.md) §7 y «Limitaciones» |
| **Soporte** | Predicción fuera de lo que la corrida vio en su train. | Estado `no_estimable`, sin cifras, con el motivo; advertencia de extrapolación si una entrada no se observó. | [`scenario-support.md`](scenario-support.md); [`interpretation-criteria.md`](interpretation-criteria.md) G4 y G5 |

Las limitaciones propias de los intervalos (miden la variabilidad del modelo, no el error; val
interno pequeño; normal por salida; niveles elegidos por Desarrollo) están en
[`uncertainty.md`](uncertainty.md), «Limitaciones».
