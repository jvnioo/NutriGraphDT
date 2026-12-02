# Anexos técnicos del informe final (A133-P3)

Este documento identifica las fuentes versionadas de las figuras, configuraciones y reportes
citados por el borrador técnico. No incluye datos crudos, credenciales ni artefactos locales.

## Configuración de entrega

| Anexo | Origen | Commit o hash |
|---|---|---|
| Configuración de entrega | `configs/delivery.json` | SHA-256 registrado en `reports/delivery/results.json`: `6eaf6886b31d302acf5991ef1218f79f3e260e8aa81807c9ceb7739a64ed4b19` |
| Corrida base | `configs/training/api_fixture.json` | SHA-256 registrado: `021847dde7542c2741152a3c9e2f8fa655c6757c27c2614f67335a376d090066` |
| Corrida restringida | `configs/training/api_fixture_constrained.json` | SHA-256 registrado: `299a761147622835c3614f46dd890a7186dd26694546f06d205447a380e4379a` |
| Configuración de plataforma | `configs/platform.json` | Reportada por el código de la aplicación |

## Reportes de entrega

| Anexo | Origen |
|---|---|
| Resumen de entrega | `reports/delivery/report.md` |
| Datos completos de entrega | `reports/delivery/results.json` |
| Métricas y comparación | `reports/delivery/results.json`, sección `runs` |
| Figuras de entrega | `reports/delivery/figures/` |

## E2E y validación

| Anexo | Origen | Evidencia |
|---|---|---|
| Registro E2E | `reports/e2e/report.md` | Commit `4ddc0e71b21c99a66bf6d93fbe536bfb3282a731`, 17/17 pruebas |
| Casos E2E | `docs/process/e2e-cases.md` | Casos E2E-01 a E2E-11 |
| Validación del sistema | `docs/process/delivery.md` | Comando y alcance de A117 |

## Reportes D1 exploratorios

D1 no es fuente de la entrega final. Los anexos exploratorios están bajo:

- `docs/models/*d1*`
- `reports/*/d1/`
- `reports/gnn/d1_composition/`
- `reports/constraints/d1/`
- `reports/explainability/d1/`
- `reports/uncertainty/d1/`

Su interpretación queda limitada por [Alcance de la etapa final](final-scope.md).

## Procedencia del borrador

- Rama: `docs/370-a133-final-report`
- Base técnica inspeccionada: commit `c66c0fd2d164cc45380afad11a284ef3d9753cd1`
- Cambio: borrador, revisión cruzada y anexos A133
- Datos: cohorte sintética; D1 solo como referencia exploratoria
- Artefactos excluidos: `data/raw/`, `artifacts/`, `.claude/`, credenciales y claves
