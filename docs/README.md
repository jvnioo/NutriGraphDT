# Documentación de NutriGraphDT

| Carpeta | Contenido |
|---|---|
| [`process/`](process/) | Guía de reproducibilidad, entrega y forma de trabajo de la Célula de Desarrollo: flujo Scrumban, tablero del proyecto, entorno de desarrollo y política de costos. |
| [`architecture/`](architecture/) | Módulos y API pública, límites de módulos, dirección de dependencias, contrato de la API y diseño del pipeline de datos. |
| [`synthetic-dataset/`](synthetic-dataset/) | Contrato (DS-01), diccionario de datos y guía de uso del dataset sintético. |
| [`data-sources/`](data-sources/) | Fuentes de datos reales: cómo se obtienen, qué contienen y sus cautelas. D1 queda como resultado exploratorio. |
| [`graph/`](graph/) | Esquema y diccionario del grafo, reglas de integridad, constructor, prototipo `HeteroData` y reportes de validación. |
| [`models/`](models/) | Partición, tabla de atributos, métricas, baselines y diseño de la GNN. |
| [`research/`](research/) | Documentos de Investigación: Esquema General del proyecto, estudio bibliométrico, revisión de repositorios y datasets, y respuestas a las solicitudes de Desarrollo. |

> **Alcance de la etapa final (#296).** La plataforma, la simulación y la entrega final usan datos
> sintéticos, porque los datos públicos no reconstruyen el flujo completo del grafo. Los documentos
> sobre D1 son resultados exploratorios. Ver [Alcance de la etapa final](process/final-scope.md).

## Índice

- **Empezar aquí**
  - [Guía de reproducibilidad: del clon a la app (A120)](process/reproducibility-guide.md)
  - [Módulos de la entrega y API pública (A120)](architecture/modules.md)
- **Demo**
  - [Web App en Streamlit (A88)](demo.md)
  - [Manual de usuario de la plataforma (PDF y fuente)](manual/README.md)
  - [Casos de prueba E2E de la Web App (#412)](process/e2e-cases.md)
  - [Guion de la demostración: página Gemelo (#412)](process/demo-script.md)
  - [Ambiente de la demostración y plan de contingencia (A134)](process/demo-environment.md)
  - [Guion preliminar de la demostración (A123)](process/demo-script-preliminary.md)
  - [Pruebas manuales de la plataforma](process/platform-manual-test.md)
  - [Guion de la prueba de usabilidad con Investigación (A100)](process/usability-test.md)
- **Proceso**
  - [Inventario de entrega y procedencia (A124)](process/delivery-inventory.md)
  - [Auditoría de licencias y exclusión de datos/credenciales (A124)](process/delivery-license-audit.md)
  - [Borrador técnico del informe final (A133)](process/final-report-draft.md)
  - [Revisión cruzada informe ↔ código (A133)](process/final-report-cross-review.md)
  - [Anexos técnicos del informe final (A133)](process/final-report-annexes.md)
  - [Alcance de la etapa final: datos sintéticos (#296)](process/final-scope.md)
  - [Validación del sistema completo con la configuración de entrega (A117)](process/delivery.md)
  - [Congelamiento de código y versión de entrega v0.1.0 (A127)](process/code-freeze.md)
  - [Prueba de humo del flujo completo (A136)](process/smoke-test.md)
  - [Preguntas técnicas previsibles y sus respuestas (A132)](process/technical-qa.md)
  - [Verificación de reproducibilidad de la entrega (A115)](process/reproducibility.md)
  - [Figuras del proyecto: comando y procedencia (A115)](process/figures.md)
  - [Flujo de trabajo](process/workflow.md)
  - [Guía del GitHub Project](process/project-board-guide.md)
  - [Entorno de desarrollo](process/development.md)
  - [Política de costos](process/cost-policy.md)
- **Arquitectura**
  - [Arquitectura](architecture/architecture.md)
  - [Módulos de la entrega y API pública (A120)](architecture/modules.md)
  - [Contrato de la capa `nutrigraphdt.api` (A81)](architecture/api-contract.md)
  - [Diseño del pipeline de datos](architecture/data-pipeline-design.md)
- **Dataset sintético**
  - [Especificación (DS-01)](synthetic-dataset/synthetic-dataset-spec.md)
  - [Diccionario de datos](synthetic-dataset/synthetic-dataset-dictionary.md)
  - [Guía de uso](synthetic-dataset/synthetic-dataset-usage.md)
  - [Escenarios nutricionales y pruebas del generador](synthetic-dataset/escenarios-y-pruebas-entrega.md)
  - [Cohorte con respuesta declarada (#411)](synthetic-dataset/response-cohort.md)
  - [Escenarios nutricionales y sus supuestos (A82, #416)](synthetic-dataset/escenarios-nutricionales.md)
- **Fuentes reales**
  - [D1 HoloFood (pollo; resultados exploratorios)](data-sources/holofood-source.md)
- **Grafo**
  - [Esquema v1](graph/graph-schema-v1.md)
  - [Diccionario de datos del grafo](graph/graph-data-dictionary.md)
  - [Reglas de integridad](graph/graph-integrity-rules.md)
  - [Propuesta de evidencia y escenario (reglas 1.2.0; contrastada por Investigación)](graph/evidence-and-scenario-proposal.md)
  - [Guía de validación](graph/graph-validation-usage.md)
  - [Prototipo `HeteroData`](graph/heterodata-prototype.md)
  - [Reporte de validación del prototipo sintético](graph/prototype-validation-report.md)
  - [Constructor desde datos preprocesados](graph/graph-builder.md)
  - [Reporte de validación de los grafos reales](graph/real-graph-validation-report.md)
  - [Auditoría de procedencia del reporte de grafos reales (#174)](graph/real-graph-provenance-audit.md)
  - [Contrato de datos v2 (aprobado por Investigación el 25-10-2026)](graph/data-contract-v2.md)
- **Modelos**
  - [Model card del modelo sintético de entrega (A124)](models/model-card.md)
  - [Validación final del modelo de entrega (A121, #424)](models/final-validation.md)
  - [Análisis final de desempeño, coherencia e incertidumbre (A131, #426)](models/final-performance.md)
  - [Resultados científicos del prototipo (A112, #421)](models/scientific-results.md)
  - [Conclusiones del prototipo (A114, #423)](models/conclusions.md)
  - [Interfaz de restricciones y registro de violaciones (A57-P1, #163)](models/constraints.md)
  - [Revisión cruzada de PRs del módulo de restricciones (A57-P6, #165)](models/constraints-pr-cross-review.md)
  - [Revisión de PRs del ciclo de entrenamiento con restricciones (A66-P5, #177)](models/constrained-training-pr-cross-review.md)
  - [Tabla de atributos (A40-3)](models/tabular-features.md)
  - [Métricas de evaluación (A40-2)](models/metrics.md)
  - [Baselines no basados en grafos (A40-4, A40-5)](models/baselines.md)
  - [Diseño de la arquitectura GNN (A41-1)](models/gnn-architecture.md)
  - [Componentes compartidos de las GNN (A41-5)](models/gnn-components.md)
  - [GNN homogénea de referencia `homo_sage` (A41-2)](models/gnn-homo-sage.md)
  - [GraphSAGE heterogénea `hetero_sage` (A41-3)](models/gnn-hetero-sage.md)
  - [GAT heterogénea `hetero_gat` (A41-4)](models/gnn-hetero-gat.md)
  - [Configuración y fábrica de modelos GNN (A41-8)](models/gnn-model-config.md)
  - [Prueba de sobreajuste de las GNN (A41-7)](models/gnn-overfit-check.md)
  - [Pipeline de entrenamiento GNN y `train_gnn.py` (A44-1, A44-3 a A44-6)](models/gnn-training.md)
  - [Escalado de features y targets (A44-2)](models/gnn-scaling.md)
  - [Búsqueda de hiperparámetros y variabilidad por semilla (A45-5)](models/gnn-tuning.md)
  - [Comparación GNN frente a baselines y curvas de aprendizaje (A45-6, A45-7)](models/gnn-evaluation.md)
  - [Revisión cruzada de PRs del módulo GNN (A52-P1, #159)](models/gnn-pr-cross-review.md)
  - [Perfilado de entrenamiento en CPU y filtrado de taxones raros (A52-P2, #160)](models/gnn-cpu-profiling.md)
  - [Cobertura de tests de modelos y del pipeline de entrenamiento (A52-P3, #154)](models/gnn-test-coverage.md)
  - [Protocolo de evaluación con/sin restricciones y criterios de aceptación (A55-P1, #155)](models/constraints-evaluation-protocol.md)
  - [Barrido de λ y selección solo por validación interna (A68-P1, #178)](models/constraints-lambda-sweep.md)
  - [Evaluación pareada con y sin restricciones (A68-P2, #185)](models/constraints-paired-evaluation.md)
  - [Comparación con y sin restricciones bioquímicas (A73, #272)](models/constraints-comparison-a73.md)
  - [Control de soporte empírico de las predicciones de escenarios (F6, #245)](models/scenario-support.md)
  - [Contrato de salida de las explicaciones (A55-P3, #156)](models/explanation-contract.md)
  - [Prueba de concepto de explicadores de PyG sobre las GNN heterogéneas (A55-P2, #157)](models/explainers-poc.md)
  - [Revisión cruzada del protocolo y del contrato de explicaciones con Investigación (A55-P4, #158)](models/explanations-protocol-review.md)
  - [Wrapper de explicadores para HeteroData y compatibilidad (A60-P1, #170)](models/explainer-wrapper-compatibility.md)
  - [Explicación fuera de fold: cada animal con el modelo del fold en que estuvo en test (C-05, #241)](models/out-of-fold-explanations.md)
  - [Revisión de Pull Requests y criterios del módulo de explicabilidad (A60-P5, #167)](models/explainability-pr-cross-review.md)
  - [Comparación de escenarios y criterios de resultado (A93, #308)](models/scenario-comparison.md)
  - [Coherencia bioquímica de las salidas de los escenarios (A84, #418)](models/scenario-coherence.md)
  - [Criterios de interpretación de los resultados de la plataforma (A86, #420)](models/interpretation-criteria.md)
  - [Limitaciones del prototipo y fuentes de incertidumbre (A113, #422)](models/limitations.md)
- **Resultados exploratorios en D1** (fuera del alcance de la entrega; ver [alcance](process/final-scope.md))
  - [Validación cruzada por corral de D1 (D-07, #139)](models/cross-validation.md)
  - [Baselines de D1 con objetivo composicional y CV por corral (#140)](models/baselines-d1-composition.md)
  - [GNN de D1 con objetivo composicional y CV por corral (#142)](models/gnn-d1-composition.md)
  - [Identidad de los taxones por linaje en D1 (#266)](models/gnn-taxon-identity.md)
  - [Por qué la GNN no aprovecha el perfil por familia en D1 (#268)](models/gnn-microbiome-diagnosis.md)
  - [Incertidumbre y calibración de las predicciones: D1 y cohorte sintética de la plataforma (A75-P1, A75-P2 y A101-P1b; #283, #284 y #391)](models/uncertainty.md)
  - [Revisión de coherencia bioquímica de las predicciones de D1 (A75-P3, #285)](models/a75-biochemical-coherence.md)
- **Investigación**
  - [Esquema General del proyecto](research/Esquema_General_del_proyecto_Microbioma_Digital.md)
  - [Estudio bibliométrico](<research/Estudio Bibliometrico — PIA Microbioma Digital.md>)
  - [Repositorios y datasets](<research/Repositorios y Datasets — PIA Microbioma Digital.md>)
  - [Respuesta a la solicitud de revisión v1.1 (16-10-2026)](<research/Respuesta de Investigación a la Solicitud de revisión v1.1.md>)
  - [Respuesta a la respuesta de Desarrollo (25-10-2026)](<research/Respuesta de Investigación a la Respuesta de Desarrollo.md>)
  - [Respuesta a la revisión A55 (#158)](<research/Respuesta de Investigación a la revisión A55.md>)
  - [D-06 · Restricciones bioquímicas para D1 (29-10-2026)](<research/D-06 — Restricciones bioquímicas para D1.md>)
  - [S-01 y S-02 · Composición de la dieta basal de HoloFood (04-11-2026)](<research/S-01 y S-02 — Composición de la dieta basal de HoloFood.md>)
  - [Regla `has_capacity` para D1 y revisión de la tabla S-04 (#236)](research/decision_has_capacity_D1.md)
  - [Relaciones `function → produces → metabolite` y nivel de función en D1 (#257)](research/decision_produces_D1.md)
  - [Dieta y sustratos en D1: limitación declarada (#258)](research/decision_diet_substrate_D1.md)
  - [Identidad de los taxones en el grafo de D1 (#239)](research/decision_taxon_identity_D1.md)
  - [Grafo mínimo de D1 y alcance de la ruta mecanística (#256)](research/decision_minimal_graph_D1.md)
  - [Tres preguntas abiertas de la plataforma de escenarios (29-11-2026)](research/decision_platform_open_questions.md)
  - [Cota del total de AGCC: no se fija (#431)](research/decision_total_scfa_bound.md)
