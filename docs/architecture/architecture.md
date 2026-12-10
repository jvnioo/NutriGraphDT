# Architecture

## Status

This document defines the **module boundaries and dependency direction**. They were first drafted in the technical-foundation stage and are now implemented in the delivery state (F9). What each module receives, returns, and its limits is in [`modules.md`](modules.md); how to install and run everything is in the [reproducibility guide](../process/reproducibility-guide.md).

**Data scope of the final stage (#296).** The `simulation` and `api` modules and the experimental web
interface run on the synthetic cohort, because the public data (D1 HoloFood) cover only 3 of the 11
graph relations and cannot carry a diet or additive change through the microbiome. The `data` and
`graph` modules keep supporting D1 for exploratory results. See
[`docs/process/final-scope.md`](../process/final-scope.md).

## Architectural goals

The software architecture should support:

- reproducible ingestion of public or explicitly synthetic research data;
- construction and validation of a heterogeneous gastrointestinal graph;
- comparison of classical baselines and graph neural networks;
- integration of scientifically informed biochemical constraints;
- reproducible scenario simulation;
- explainability at node, edge, and subgraph level;
- an API boundary for an experimental web interface;
- local execution without mandatory paid infrastructure.

## Planned modules

### `data`

Responsible for data contracts, loaders, normalization/preprocessing, provenance metadata, and synthetic/reference datasets.

The initial synthetic data contract, including its node and edge schema, serialization format,
and mapping to `HeteroData`, is defined in
[`docs/synthetic-dataset/synthetic-dataset-spec.md`](../synthetic-dataset/synthetic-dataset-spec.md).

It must not encode model-specific training logic.

### `graph`

Responsible for heterogeneous node/edge schemas, graph construction, integrity validation, and conversion to graph-learning representations.

The graph schema should remain explicit and documented rather than being hidden inside model code.

The integrity rules that a graph must satisfy before reaching a model, with their severities
and admitted exceptions, are defined in [`docs/graph/graph-integrity-rules.md`](../graph/graph-integrity-rules.md).
`nutrigraphdt.graph.validation.validate_graph` runs all of them, and
`prepare_graphs_for_model` is the gate that withholds invalid graphs before they reach a model;
see [`docs/graph/graph-validation-usage.md`](../graph/graph-validation-usage.md). The prototype conversion of
the synthetic dataset to `HeteroData` lives in `nutrigraphdt.graph.heterodata`; see
[`docs/graph/heterodata-prototype.md`](../graph/heterodata-prototype.md).

### `models`

Responsible for predictive baselines and GNN implementations, training/evaluation interfaces, and model-level metrics.

Model architecture selection remains a research decision. The repository must not assume that a specific GNN family is final before comparative evaluation.

### `constraints`

Responsible for biochemical/scientific constraints such as mass-balance, non-negativity, stoichiometric, or physiological plausibility terms once validated definitions become available.

Constraints should be testable independently from the predictive model whenever possible. The evaluation protocol and acceptance criteria for comparing models with and without constraints (A55-P1) are defined in [`docs/models/constraints-evaluation-protocol.md`](../models/constraints-evaluation-protocol.md).

The versioned constraint interface, active structural constraints, the D-06 v1 propionate bound,
and per-sample violation records are documented in
[`docs/models/constraints.md`](../models/constraints.md). Further biochemical constraints remain
outside the approved D-06 v1 scope.

### `simulation`

Responsible for defining basal/intervention scenarios, invoking trained computational components, comparing outputs, representing uncertainty, and serializing simulation results.

### `explainability`

Responsible for model explanations, node/edge importance, relevant subgraphs, and other interpretable outputs. Explainability methods remain subject to model compatibility and validation.

### `api`

Responsible for exposing stable application-facing contracts. Domain/model internals should not leak directly into HTTP handlers.

The versioned scenario contract between the engine and the interface (`ScenarioRequest` and
`ScenarioResponse`), its limits, and its open questions are defined in
[`api-contract.md`](api-contract.md).

## Dependency direction

The intended direction is `data -> graph -> models -> api -> interface`. The diagram below is
derived from the actual `nutrigraphdt.*` import statements in the delivery state (F9); an
arrow `A --> B` means "A imports B".

```mermaid
flowchart TB
    m_demo["<b>demo</b><br/>Streamlit web app"]
    m_delivery["<b>delivery · smoke · final_validation</b><br/>end-to-end runs"]
    m_simulation["<b>simulation</b><br/>basal vs intervened"]
    m_explain["<b>explainability</b><br/>importance, subgraphs"]
    m_api["<b>api</b><br/>versioned contract, engine"]
    m_training["<b>models.training</b><br/>training, tuning, CV"]
    m_constraints["<b>constraints</b><br/>D-06 penalties"]
    m_gnn["<b>models.gnn</b><br/>HomoSAGE, HeteroSAGE, HeteroGAT"]
    m_models["<b>models</b><br/>baselines, metrics, uncertainty"]
    m_scenarios["<b>scenarios</b><br/>empirical support"]
    m_validation["<b>graph.validation</b><br/>integrity rules"]
    m_graph["<b>graph</b><br/>builder, HeteroData, schema"]
    m_data["<b>data</b><br/>loaders, preprocessing, splits"]
    m_synthetic["<b>data.synthetic</b><br/>synthetic cohort"]

    m_demo --> m_simulation
    m_demo --> m_explain
    m_delivery --> m_demo
    m_simulation --> m_api
    m_explain --> m_training
    m_api --> m_training
    m_training --> m_constraints
    m_training --> m_validation
    m_constraints --> m_gnn
    m_gnn --> m_graph
    m_gnn --> m_models
    m_models --> m_scenarios
    m_models --> m_data
    m_validation --> m_synthetic
    m_graph --> m_data
    m_data --> m_synthetic
    m_synthetic -. back-edge .-> m_models

    classDef iface fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef app fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef learn fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef graphl fill:#f3e8ff,stroke:#9333ea,color:#0f172a
    classDef datal fill:#e2e8f0,stroke:#475569,color:#0f172a
    class m_demo,m_delivery iface
    class m_simulation,m_explain,m_api app
    class m_training,m_constraints,m_gnn,m_models,m_scenarios learn
    class m_validation,m_graph graphl
    class m_data,m_synthetic datal
    linkStyle 16 stroke:#dc2626,stroke-width:2px
```

Colour marks the layer: **blue** interface and delivery, **green** application (API, simulation,
explainability), **amber** learning (models, GNNs, constraints), **purple** graph, **grey** data.
The red dotted arrow is a back-edge against the intended direction.

Arrows are drawn top-down: `A --> B` means "A imports B". For readability the diagram omits an
import when another arrow path already reaches the same module (for example `demo` also imports
`api` directly). The complete list of direct imports between subpackages:

| Module | Imports directly |
|---|---|
| `demo` | `api`, `simulation`, `explainability`, `constraints`, `graph`, `graph.validation`, `data` |
| `delivery`, `smoke`, `final_validation` | `api`, `simulation`, `demo` (report helpers), `graph.validation`, `models`, `data.synthetic` |
| `simulation` | `api`, `constraints`, `data.synthetic` |
| `explainability` | `models.training`, `models.gnn`, `models`, `graph`, `data` |
| `api` | `models.training`, `models.gnn`, `models`, `graph`, `graph.validation`, `scenarios`, `data` |
| `models.training` | `models.gnn`, `models`, `constraints`, `graph`, `graph.validation`, `data` |
| `constraints` | `models.gnn` |
| `models.gnn` | `graph`, `models`, `data.synthetic` |
| `models` | `scenarios`, `data`, `data.synthetic` |
| `graph.validation` | `data`, `data.synthetic` |
| `graph` | `data`, `data.synthetic` |
| `data` | `data.synthetic` |
| `data.synthetic` | `data`, `models` (back-edge) |


Known deviations from the intended direction, kept visible on purpose:

- `data.synthetic` imports `models.baselines` (dashed arrow).
- `constraints` imports `models.gnn`, while `models.training` imports `constraints`: the
  penalties are computed on GNN outputs during training.
- The web app (`demo`) reaches into `simulation`, `explainability`, `constraints` and `graph`
  for visualization, besides the `api` contract.
- `delivery` imports report helpers from `demo` (`demo.explanation`, `demo.results`).

What each module receives and returns is in [`modules.md`](modules.md); the ingestion pipeline
has its own diagram in [`data-pipeline-design.md`](data-pipeline-design.md).

## Configuration

Research parameters should be explicit and versionable. Configuration files belong under `configs/` when they become necessary. Avoid hard-coded paths, dataset-specific constants, or experiment parameters inside reusable modules.

## Generated artifacts

Large datasets, checkpoints, experiment runs, and generated artifacts are excluded from Git by default. Reproducibility should rely on documented provenance, scripts, configuration, and metadata rather than committing large generated files.

## External services

No architectural component may require paid cloud compute, paid databases, proprietary hosted experiment trackers, or another billable SaaS service for normal project operation. Local files and open-source tooling are the default baseline.

## Evolution

Architectural decisions with lasting consequences should be documented. If the project reaches a point where alternatives must be formally compared, Architecture Decision Records (ADRs) may be introduced under `docs/architecture/adr/`.
