# Model card: modelo sintético de entrega

**Primera línea obligatoria: este modelo está entrenado y evaluado sobre datos sintéticos;
no representa una estimación validada de un efecto biológico.**

## Propósito

Demostrar de extremo a extremo que el prototipo construye un grafo, obtiene predicciones,
aplica restricciones, compara escenarios, calcula explicaciones y expone los resultados por
la API y la Web App. El modelo no pretende producir recomendaciones nutricionales ni inferir
causalidad en animales.

## Datos

- Cohorte sintética generada por `build_synthetic_cohort`.
- Dataset sintético generado por `generate_scenario_dataset`.
- El contrato sintético contiene 8 tipos de nodo y 11 relaciones.
- D1 HoloFood conserva resultados exploratorios; no participa en el entrenamiento ni en la
  entrega final.
- Los targets sintéticos son independientes de dieta y aditivos. Una diferencia de escenario
  describe el comportamiento del modelo, no un efecto nutricional o causal.

## Arquitectura y configuración

La arquitectura disponible y sus variantes están documentadas en
[Diseño de arquitectura GNN](gnn-architecture.md), [Componentes GNN](gnn-components.md) y
[Configuración y fábrica](gnn-model-config.md). La configuración versionada de la entrega se
ubica en `configs/` y debe seleccionarse por una versión reproducible.

Las restricciones bioquímicas y sus límites están en [Restricciones](constraints.md). Una
predicción fuera de soporte debe devolverse como no estimable.

## Métricas y resultados

Las métricas de la entrega sintética están en `reports/delivery/results.json` y su resumen en
`reports/delivery/report.md`. Los resultados más detallados, incluyendo comparaciones y
curvas, están bajo `reports/`. Las cifras deben citarse como demostración técnica sobre datos
sintéticos, no como evidencia biológica.

## Checkpoint

El checkpoint congelado usado por las pruebas de API está en:

```text
tests/fixtures/api/frozen_runs/synthetic/checkpoint.pt
```

SHA-256 correspondiente:

```text
5765323c7724b98027ff69b90f23e92bfda193a05b2b0f80a5db97403615ccf4
```

Este archivo está fuera de `artifacts/`, `checkpoints/` y `runs/`, y es pequeño porque es un
fixture versionado de la suite. No reemplaza un artefacto de modelo entrenado producido por una
experimentación externa.

## Usos previstos

- Verificar el pipeline completo sin datos privados.
- Ejecutar pruebas unitarias, de integración y E2E.
- Demostrar el flujo de escenarios, incertidumbre y explicabilidad.
- Comparar implementaciones y contratos dentro del repositorio.

## Usos no válidos

- Dar una recomendación dietética comercial o clínica.
- Afirmar que una intervención causa una modificación biológica.
- Generalizar fuera de la distribución sintética.
- Presentar resultados de D1 como validación del modelo final.

## Limitaciones

Lista completa, con evidencia y fuentes de incertidumbre: [`limitations.md`](limitations.md)
(A113, #422).

- Datos sintéticos, no observaciones animales.
- Cobertura reducida y relaciones sintéticas.
- Incertidumbre y soporte definidos por el contrato del proyecto.
- Sin licencia de software asignada: debe resolverse antes de cualquier redistribución.

## Procedencia

Las transformaciones, configuraciones y reportes deben conservar sus hashes y rutas. D1 y sus
dependencias están documentadas como trabajo exploratorio en
[HoloFood](../data-sources/holofood-source.md) y en
[Alcance de la etapa final](../process/final-scope.md).
