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
flowchart TD
    demo["demo<br/>Streamlit web app"]
    delivery["delivery, smoke, final_validation"]
    simulation["simulation<br/>basal vs intervened"]
    explainability["explainability"]
    api["api<br/>versioned contract and engine"]
    scenarios["scenarios<br/>empirical support"]
    training["models.training"]
    constraints["constraints<br/>D-06"]
    gnn["models.gnn"]
    models["models<br/>baselines, metrics, uncertainty"]
    validation["graph.validation"]
    graph["graph<br/>builder, heterodata, schema"]
    synthetic["data.synthetic"]
    data["data<br/>loaders, preprocessing, splits"]

    demo --> api
    demo --> simulation
    demo --> explainability
    demo --> constraints
    demo --> graph
    delivery --> api
    delivery --> simulation
    delivery --> validation
    simulation --> api
    simulation --> constraints
    simulation --> synthetic
    explainability --> training
    explainability --> gnn
    api --> training
    api --> gnn
    api --> models
    api --> validation
    api --> scenarios
    api --> data
    training --> gnn
    training --> constraints
    training --> validation
    training --> models
    training --> data
    constraints --> gnn
    gnn --> graph
    gnn --> models
    models --> scenarios
    models --> data
    validation --> synthetic
    graph --> data
    graph --> synthetic
    data --> synthetic
    synthetic -.->|"back-edge"| models
```

Known deviations from the intended direction, kept visible on purpose:

- `data.synthetic` imports `models.baselines` (dashed arrow).
- `constraints` imports `models.gnn`, while `models.training` imports `constraints`: the
  penalties are computed on GNN outputs during training.
- The web app (`demo`) reaches into `simulation`, `explainability`, `constraints` and `graph`
  for visualization, besides the `api` contract.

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
