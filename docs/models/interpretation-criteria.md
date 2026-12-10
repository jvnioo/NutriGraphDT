# Criterios de interpretación de los resultados de la plataforma (A86, #420)

Un solo documento para leer lo que muestra la plataforma: qué se puede concluir de cada salida, qué
no y de dónde sale cada criterio. Reúne A93 ([`scenario-comparison.md`](scenario-comparison.md)),
el soporte empírico ([`scenario-support.md`](scenario-support.md), #245), la incertidumbre
([`uncertainty.md`](uncertainty.md), #391), la coherencia bioquímica de A84
([`scenario-coherence.md`](scenario-coherence.md)), la comparación entre escenarios de A85
(§8 de `scenario-comparison.md`) y las advertencias de la Web App.

> **Datos sintéticos.** Todo lo que muestra la plataforma de entrega sale de modelos entrenados con
> cohortes sintéticas. Ningún resultado describe animales reales ni un efecto biológico.

## Criterios generales

| # | Criterio | Fuente |
|---|---|---|
| G1 | Un escenario es la predicción del modelo para una instancia que no se observó, no un efecto causal. | `CAUSAL_WARNING`; [`api-contract.md`](../architecture/api-contract.md) |
| G2 | La diferencia entre un escenario y su basal, o entre dos escenarios, es la de dos predicciones del mismo modelo: describe al modelo. | `DIFFERENCE_WARNING`; [`scenario-comparison.md`](scenario-comparison.md) §2 y §8 |
| G3 | No hay umbral de «diferencia relevante»: se informa la diferencia y su intervalo, sin calificarla. | [Decisión de Investigación](../research/decision_platform_open_questions.md) §1 |
| G4 | Una predicción fuera del soporte empírico de las fracciones del train es «no estimable» y no lleva cifras. | D-06 §7; [`scenario-support.md`](scenario-support.md) |
| G5 | Una entrada fuera de lo que vio el train se advierte, pero no cambia el estado. | [Decisión de Investigación](../research/decision_platform_open_questions.md) §2 |
| G6 | Cumplir las restricciones bioquímicas no prueba plausibilidad biológica: en datos sintéticos solo comprueba la mecánica. | [`scenario-coherence.md`](scenario-coherence.md) |
| G7 | Las cifras de D1 (HoloFood) son exploratorias: 3 de 11 relaciones, fuera de la entrega. | [`final-scope.md`](../process/final-scope.md); [`final-validation.md`](final-validation.md) |

## Cada salida: qué se puede y qué no se puede concluir

| Salida | Se puede concluir | No se puede concluir | Ejemplo | Fuente |
|---|---|---|---|---|
| **Composición predicha** (acetato, propionato, butirato; suman 1) | Qué composición predice el modelo para esa instancia. | La composición real de un animal. | Animal 0101 basal: 59,0 / 30,0 / 11,1 % ([guion](../process/demo-script.md), paso 1). | G1 |
| **Total `T`** (mmol/kg) y `ln T` | El total que predice el modelo; la diferencia de `ln T` es el logaritmo del cociente de totales. | Una concentración plausible en el ciego: ninguna restricción aprobada acota el total y Investigación decidió no fijarla ([decisión de Investigación](../research/decision_total_scfa_bound.md), #431). | Fibra de 29,5 a 60 g/kg: total de 61,9 a 98,0 ([guion](../process/demo-script.md), paso 2). | [`scenario-comparison.md`](scenario-comparison.md) §2 |
| **Diferencia con el basal** | Cuánto cambia la predicción del modelo al cambiar esa entrada, con el resto fijo. | Que la intervención cause ese cambio en un animal. | `crude-protein-270`: Δ butirato +0,008 ([`reference_check.md`](../../reports/scenarios/reference_check.md)). | G1, G2 |
| **Diferencia entre escenarios** | Si el modelo distingue los dos escenarios y si sus intervalos se superponen. | Que un escenario sea mejor que otro. | 195 frente a 270 g/kg: intervalos superpuestos en todo ([`between.md`](../../reports/scenarios/between.md)). | G2, G3 |
| **Intervalo** (MC-dropout, nivel 80 %) | La incertidumbre del modelo congelado; si está calibrado, con el factor de #391 y su cobertura en test. | Un intervalo de confianza del efecto. Si dice «sin calibrar», su cobertura no se midió para esa cohorte. | Corrida `synthetic`: calibrado, cobertura en test 71–78 % al 80 % ([`between.md`](../../reports/scenarios/between.md)). | [`uncertainty.md`](uncertainty.md) |
| **«No estimable»** | La predicción cae fuera de lo que la corrida vio; el motivo dice qué fracción y fuera de qué intervalo. | Ningún número: no se informa ni se interpola. | `additive-dose-control` ([`reference_check.md`](../../reports/scenarios/reference_check.md)). | G4 |
| **Advertencia de extrapolación** | La entrada está fuera de lo observado en el train; el modelo extrapola. | Que la predicción sea inválida: si es estimable, se informa con la advertencia. | `crude-protein-195` y `-270`: el train solo tiene 215 g/kg. | G5 |
| **Curva de respuesta** (página Gemelo) | Cómo cambia la predicción a lo largo del rango de entrenamiento de una entrada, con el resto fijo. | Una relación dosis-respuesta biológica. | Fibra bruta: total y butirato suben a lo largo del rango ([guion](../process/demo-script.md), paso 3). | [`response-cohort.md`](../synthetic-dataset/response-cohort.md) |
| **«¿Qué entrada pesa más?»** | Qué entrada mueve más la predicción del modelo para ese animal. | Qué nutriente importa más en un animal real. | Fibra +46, edad +26 ([guion](../process/demo-script.md), paso 4); el modelo recupera la regla declarada ([`final_model.md`](../../reports/validation/final_model.md)). | [`final-validation.md`](final-validation.md) |
| **Métricas del modelo** (R² y MAE de test) | Qué tan bien aprende el modelo la regla sintética en animales que no vio. | El desempeño en animales reales. | R² de test 0,92 en fracciones y `ln T` ([`final_model.md`](../../reports/validation/final_model.md)). | [`metrics.md`](metrics.md) |
| **Restricciones bioquímicas** | Que las salidas cumplen el cierre, la no negatividad y la cota de D-06. | Plausibilidad biológica (G6). | VR 0 % ([`coherence.md`](../../reports/scenarios/coherence.md)). | [`constraints.md`](constraints.md) |
| **Resultados en D1** | Lo que da el pipeline sobre datos públicos parciales. | Una evaluación de la plataforma de entrega (G7). | Mejor GNN R² 0,07 ± 0,31 frente a random forest 0,15 ± 0,27. | [`final-validation.md`](final-validation.md) |

## Textos de la Web App

Las advertencias que muestra la plataforma dicen lo mismo que estos criterios. Se citan textuales;
`tests/unit/test_interpretation_criteria.py` comprueba que este documento las contiene, así que si
un texto cambia en el código hay que actualizarlo aquí.

| Texto en la app | Criterio |
|---|---|
| «Escenario hipotético: es la predicción del modelo para una instancia que no se observó, no un efecto causal de la intervención.» | G1 |
| «Datos sintéticos: la instancia base y el modelo no describen animales reales.» | Datos sintéticos |
| «La diferencia entre el escenario y el basal es la de dos predicciones del mismo modelo: describe al modelo, no un efecto de la intervención.» | G2 |
| «Cohorte con respuesta declarada (#411): los AGCC de entrenamiento siguen una regla sintética de la dieta, el aditivo y la edad. El modelo aprende esa regla; no es un efecto biológico.» | Datos sintéticos, G1 |
| «Escenario basal: no cambia ninguna variable; sirve de control de calidad del simulador.» | Basal |
| «El animal base está en el train de la corrida: la predicción no es una evaluación fuera de muestra.» | Métricas |
| «no se observó en el train de la corrida» (advertencia de extrapolación) | G5 |
| «No estimable: la predicción cae fuera del soporte empírico de la corrida (lo que vio en su entrenamiento), así que no se informan fracciones ni total.» | G4 |
| Página Modelo, «Qué no se puede afirmar»: ningún efecto biológico; las métricas no estiman el desempeño en animales reales; la plataforma no recomienda una dieta o un aditivo; fuera del rango de entrenamiento extrapola y, fuera del soporte, «no estimable». | G1, G4, G5, Métricas |
