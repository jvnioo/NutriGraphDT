# Conclusiones del prototipo (A114, #423)

Conclusiones de Desarrollo sobre lo que muestra el repositorio. Cada una enlaza la evidencia que la
sostiene. Salen de los resultados consolidados ([`scientific-results.md`](scientific-results.md),
A112), las limitaciones ([`limitations.md`](limitations.md), A113) y el análisis final
([`final-performance.md`](final-performance.md), A131). No son aprobaciones de Investigación:
donde se cita una decisión de Investigación, se enlaza el documento en que la emitió.

> **Datos sintéticos.** Todo lo que el prototipo demuestra lo demuestra con cohortes sintéticas.

## 1. Lo que el prototipo demuestra

| # | Conclusión | Evidencia |
|---|---|---|
| C1 | El flujo funciona de punta a punta con un grafo heterogéneo de 8 tipos de nodo y 11 relaciones: datos, grafo, modelo, restricciones, simulación, explicación, API y Web App. | [`delivery/report.md`](../../reports/delivery/report.md); [`smoke/report.md`](../../reports/smoke/report.md); [`e2e/report.md`](../../reports/e2e/report.md) |
| C2 | Las corridas se reproducen: el pipeline de entrega reproduce las corridas congeladas y el motor reproduce las predicciones congeladas del modelo de entrega. | [`delivery/report.md`](../../reports/delivery/report.md) §3; [`final_model.md`](../../reports/validation/final_model.md) §1 |
| C3 | Cuando los datos tienen una relación declarada entre entradas y AGCC, la GNN la aprende: R² de test 0,92 y la dirección correcta en las ocho entradas, con las tres entradas sin efecto casi sin efecto. | [`final_model.md`](../../reports/validation/final_model.md) |
| C4 | Cuando los datos no tienen señal, el pipeline no la inventa: R² negativo en la cohorte de DS-01. | [`performance/final.md`](../../reports/performance/final.md) §2 |
| C5 | Los contratos de la simulación se cumplen: estado esperado, mismo modelo en basal y escenario, invariancia, intervención nula exacta y «no estimable» sin cifras fuera de soporte. | [`reference_check.md`](../../reports/scenarios/reference_check.md); [`between.md`](../../reports/scenarios/between.md) |
| C6 | Las salidas de la plataforma cumplen las restricciones activas (cierre, no negatividad y cota de D-06). | [`coherence.md`](../../reports/scenarios/coherence.md) |
| C7 | El intervalo calibrado de la corrida de DS-01 tiene una cobertura en test compatible con el nominal del 80 %. | [`uncertainty/synthetic`](../../reports/uncertainty/synthetic/report.md) |
| C8 | La API y la app resisten entradas incompletas y extremas: rechazan con un error del contrato o responden «no estimable». | [`e2e-cases.md`](../process/e2e-cases.md), «Robustez» |

## 2. Lo que el prototipo no demuestra

| # | Conclusión | Evidencia |
|---|---|---|
| N1 | Ningún efecto biológico ni causal de una dieta o un aditivo: las cohortes son sintéticas y una diferencia entre escenarios describe al modelo. | [`final-scope.md`](../process/final-scope.md) §5; [`interpretation-criteria.md`](interpretation-criteria.md) G1–G2 |
| N2 | Una ventaja del grafo sobre modelos tabulares: en la cohorte de entrega un ridge sobre las entradas iguala o supera a la GNN, y en D1 la mejor GNN no alcanza al mejor baseline. | [`performance/final.md`](../../reports/performance/final.md) §1 y §3 |
| N3 | El desempeño en animales reales: las métricas son de cohortes sintéticas y D1 es exploratorio, con 3 de 11 relaciones. | [`limitations.md`](limitations.md) D6, M4 |
| N4 | Plausibilidad biológica de las salidas: cumplir las restricciones solo comprueba la mecánica, y el total de AGCC no tiene una cota con fuente ([decisión de Investigación](../research/decision_total_scfa_bound.md), #431). | [`scenario-coherence.md`](scenario-coherence.md) |
| N5 | Un mecanismo biológico a partir de las explicaciones: el modelo explicado en D1 no supera a los tabulares y la importancia mide asociación. | [`explainability/d1`](../../reports/explainability/d1/report.md) §1–§2 |
| N6 | Que la plataforma recomiende una dieta o un aditivo. | [`final-scope.md`](../process/final-scope.md) §5; [`model-card.md`](model-card.md), «Usos no válidos» |

## 3. Qué haría falta para ir más allá

- Datos reales con el tramo dieta → sustrato → taxón y aditivos, para que el grafo pueda llevar el
  efecto de una intervención ([`final-scope.md`](../process/final-scope.md) §2).
- Valores con fuente para los escenarios
  ([`escenarios-nutricionales.md`](../synthetic-dataset/escenarios-nutricionales.md)) y valores
  por animal del total de AGCC, que hoy no tiene cota
  ([decisión de Investigación](../research/decision_total_scfa_bound.md), #431).
- Validación cruzada del modelo de entrega en varias semillas y un baseline que use el grafo, para
  medir si el grafo aporta ([`limitations.md`](limitations.md) M2).
