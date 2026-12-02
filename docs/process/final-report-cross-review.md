# Revisión cruzada del informe técnico con el código (A133-P2)

**Responsable:** lauti121.
**Actividad:** A133-P1 a A133-P3 (#370).
**Estado base:** `main` en `c66c0fd2d164cc45380afad11a284ef3d9753cd1`.

## Comandos de revisión

```bash
git grep -n 'synthetic_cohort\|generate_scenario_dataset\|homo_sage'
git grep -n 'd06.hydrogen.propionate_bound\|propionate_bound'
git grep -n 'DATA_SCOPE\|CAUSAL_WARNING\|no_estimable'
python scripts/run_delivery.py
pytest -m e2e tests/e2e
```

## Resultados verificados

| Documento o afirmación | Código/reporte fuente | Resultado |
|---|---|---|
| Alcance sintético de la entrega | `docs/process/final-scope.md`, `configs/delivery.json` | Coincide |
| 20 animales, 640 nodos, 1602 aristas | `reports/delivery/results.json`, `reports/delivery/report.md` | Coincide |
| Dos corridas `homo_sage`, una restringida | `configs/training/api_fixture*.json`, reporte de entrega | Coincide |
| λ = 0,1 y cota D-06 | `configs/training/api_fixture_constrained.json`, reporte de entrega | Coincide |
| Métricas 6,2093 / -0,1433 / 0,1101 | `reports/delivery/results.json`, reporte de entrega | Coincide |
| Reproducción exacta y 6/6 escenarios | `reports/delivery/results.json`, reporte de entrega | Coincide |
| 17 pruebas E2E | `reports/e2e/report.md` | Coincide |
| D1 queda como resultado exploratorio | `docs/process/final-scope.md`, `docs/models/*d1*` | Coincide |

## Diferencias corregidas

Se corrigió la redacción del borrador para no presentar métricas sintéticas como capacidad
predictiva en animales reales y para distinguir explícitamente datos sintéticos de resultados
exploratorios de D1.

No se encontraron diferencias que requirieran cambiar código en esta tarea.

## Validación pendiente

Los checks locales completos se registran en el PR de A133. El documento no declara que los
checks o la aprobación hayan pasado si todavía no existe evidencia registrada.
