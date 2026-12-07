# Resultados científicos del prototipo (A112, #421)

Tabla única de resultados por componente: métrica, valor, reporte versionado y estado. Lo
**sintético** (la entrega) va separado de lo **exploratorio en D1** (HoloFood, fuera de la entrega
por #296). Cada reporte indica el comando que lo regenera. Cómo leer estas cifras:
[`interpretation-criteria.md`](interpretation-criteria.md); sus límites:
[`limitations.md`](limitations.md).

> **Datos sintéticos.** Las cifras sintéticas describen modelos entrenados con reglas declaradas o
> con targets que no dependen de las entradas. Ninguna es un efecto biológico.

## 1. Sintético: entrega

| Componente | Métrica | Valor | Reporte | Estado |
|---|---|---|---|---|
| Modelo de entrega (`synthetic_response`) | R² de test, fracciones / `ln T` | 0,92 / 0,92 | [`final_model.md`](../../reports/validation/final_model.md) §1 | Sintético |
| Modelo de entrega | Reproducción de las predicciones congeladas | diferencia máx. 1,2e-7 | [`final_model.md`](../../reports/validation/final_model.md) §1 | Sintético |
| Modelo de entrega | Efectos de la regla con la dirección correcta | 8 de 8 | [`final_model.md`](../../reports/validation/final_model.md) §1 | Sintético |
| Modelo de entrega frente a baselines | R² de fracciones en test: GNN / ridge / media | 0,92 / 0,93 / −0,34 | [`performance/final.md`](../../reports/performance/final.md) §1 | Sintético |
| Baselines en CV (k = 5, 10 semillas) | R² de fracciones: ridge / media | 0,97 ± 0,01 / −0,06 ± 0,08 | [`performance/final.md`](../../reports/performance/final.md) §1 | Sintético |
| GNN en la cohorte de DS-01 (A68-P2) | R² de fracciones en CV, mejor GNN | −0,23 ± 0,28 (`homo_sage`) | [`performance/final.md`](../../reports/performance/final.md) §2 | Sintético (targets sin señal) |
| Restricciones (barrido de λ) | VR de D-06 en el val interno, todas las λ | 0 % | [`lambda_sweep/synthetic`](../../reports/constraints/lambda_sweep/synthetic/report.md) | Sintético |
| Restricciones (entrega) | Con y sin restricción, métricas | idénticas | [`delivery/report.md`](../../reports/delivery/report.md) §5 | Sintético |
| Incertidumbre (#391) | Cobertura del intervalo al 80 % en test | 72 % a 79 %, compatible en 6 de 6 salidas | [`uncertainty/synthetic`](../../reports/uncertainty/synthetic/report.md) | Sintético |
| Escenarios de referencia (A83) | Escenarios que cumplen los 7 criterios de A93 | 6 de 6 | [`reference_check.md`](../../reports/scenarios/reference_check.md) | Sintético |
| Comparación entre escenarios (A85) | Proteína 195 frente a 270 g/kg | < 1,2 pp y 3,6 % del total; intervalos superpuestos | [`between.md`](../../reports/scenarios/between.md) | Sintético |
| Coherencia bioquímica (A84) | VR de las restricciones activas en 348 predicciones | 0 % | [`coherence.md`](../../reports/scenarios/coherence.md) | Sintético; revisión de Desarrollo |
| Sistema completo (A117) | Corridas que reproducen la congelada / escenarios con el estado esperado | 2 de 2 (máx. 0,0) / 6 de 6 | [`delivery/report.md`](../../reports/delivery/report.md) §3 | Sintético |
| Explicación (A117) | Contrato de la explicación de `crude-protein-270` | cumple, 32 nodos | [`delivery/report.md`](../../reports/delivery/report.md) §3 | Sintético |
| Prueba de humo (A136) | Pasos del flujo que pasan | 5 de 5 | [`smoke/report.md`](../../reports/smoke/report.md) | Sintético |
| Web App (E2E) | Casos que pasan | 14 de 14 | [`e2e/report.md`](../../reports/e2e/report.md) | Sintético |

## 2. Exploratorio: D1 (HoloFood)

> **Exploratorio.** D1 reconstruye 3 de las 11 relaciones del esquema ([`final-scope.md`](../process/final-scope.md) §2):
> no valida el flujo de dieta o aditivo ni el modelo de entrega.

| Componente | Métrica | Valor | Reporte | Estado |
|---|---|---|---|---|
| Cohorte supervisada | Animales (≥ 1000 lecturas SSU, tres AGCC) | 56 | [`cohort/d1_holofood.md`](../../reports/cohort/d1_holofood.md) | Exploratorio D1 |
| GNN composicional (#142) | R² de fracciones en CV por corral, mejor GNN | 0,07 ± 0,31 (`homo_sage`) | [`gnn/d1_composition`](../../reports/gnn/d1_composition/report.md) | Exploratorio D1 |
| Baselines composicionales | R² de fracciones en CV por corral, mejor baseline | 0,15 ± 0,27 (`random_forest`) | [`gnn/d1_composition`](../../reports/gnn/d1_composition/report.md) | Exploratorio D1 |
| Criterio de F4 | La mejor GNN iguala o supera al mejor baseline | no se cumple (no concluyente) | [`gnn/d1_composition`](../../reports/gnn/d1_composition/report.md) | Exploratorio D1 |
| Restricciones (A73) | VR de D-06, con y sin restricción | 0 % | [`constraints/comparison`](../../reports/constraints/comparison/report.md) | Exploratorio D1 |
| Explicabilidad (A71-P3) | MAE de fracciones del modelo explicado frente a ridge por familia | 4,11 frente a 3,69 pp | [`explainability/d1`](../../reports/explainability/d1/report.md) §2 | Exploratorio D1 |
| Costo de explicar (C-05) | Segundos por explicación, `hetero_sage`, 100 épocas | 0,11 | [`explanation_cost.md`](../../reports/explainability/explanation_cost.md) | Exploratorio D1 |
