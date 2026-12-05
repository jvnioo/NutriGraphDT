# Registro de la suite E2E de la Web App (A105-P4, #342)

> **Datos sintéticos.** La suite recorre la app con la cohorte sintética y las corridas sintéticas congeladas. Comprueba el flujo y los contratos, no efectos biológicos.

- **Commit:** `aae654f2fd9e0ede1e715dc998f0a88cfeb96f0c` (con cambios sin commit)
- **Fecha:** 2026-12-05T00:47:44+00:00
- **Comando:** `pytest -m e2e tests/e2e` (93.7 s)
- **Entorno:** python 3.13.18, platform Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39, torch 2.15.0+cu132, torch_geometric 2.8.1, streamlit 1.67.0, plotly 7.2.0, pydantic 2.14.4
- **Totales:** 14 pruebas; 14 pasan, 0 fallan, 0 omitidas.

## Casos

| Caso | Pruebas | Pasan | Fallan | Detalle |
|---|---:|---:|---:|---|
| E2E-01 | 1 | 1 | 0 | — |
| E2E-02 | 1 | 1 | 0 | — |
| E2E-03 | 1 | 1 | 0 | — |
| E2E-04 | 1 | 1 | 0 | — |
| E2E-05 | 1 | 1 | 0 | — |
| E2E-06 | 1 | 1 | 0 | — |
| E2E-07 | 1 | 1 | 0 | — |
| E2E-08 | 1 | 1 | 0 | — |
| E2E-09 | 1 | 1 | 0 | — |
| E2E-10 | 1 | 1 | 0 | — |
| E2E-11 | 1 | 1 | 0 | — |
| E2E-12 | 1 | 1 | 0 | — |
| E2E-13 | 1 | 1 | 0 | — |
| test_demo_script_runs_step_by_step | 1 | 1 | 0 | — |

Qué prueba cada caso y los defectos encontrados y corregidos: [`docs/process/e2e-cases.md`](../../docs/process/e2e-cases.md).

Regenerar: `python scripts/report_e2e.py`.
