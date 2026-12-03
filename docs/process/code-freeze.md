# Congelamiento de código y versión de entrega `v0.1.0` (A127, #365)

- **Versión:** `0.1.0` (`pyproject.toml` y `nutrigraphdt.__version__`; antes `0.1.0.dev0`).
- **Etiqueta:** `v0.1.0`, anotada, sobre el commit de `main` que fusiona este cambio. El hash
  exacto queda en la nota de la etiqueta y en #366, porque no se conoce antes de fusionar.
- **Acuerdo:** registrado en #366 (2026-12-03).

> **Datos sintéticos.** La versión de entrega usa la cohorte y los escenarios sintéticos; D1 es un
> resultado exploratorio fuera de la entrega ([alcance](final-scope.md)).

## Qué contiene la versión

La versión es `main` después de la integración final (A136, #378), de la corrida E2E de entrega
(A125, #362) y de las versiones de despliegue de Streamlit Community Cloud (#409). Entre el commit
verificado en A125 y la etiqueta solo entran:

| Cambio | PR | Toca `src/` | Efecto |
|---|---|---|---|
| Versiones de `scripts/requirements.txt` iguales a `requirements-lock.txt`, con prueba | #410 | No | El despliegue instala las versiones de la entrega. |
| Número de versión `0.1.0` | este | Solo `__version__` | La cohorte sintética exportada y el grafo construido registran `generator_version` `0.1.0`. Ningún fixture versionado guarda ese campo. |

Por eso los checks se repiten sobre el estado final de esta rama, que es el árbol que lleva la
etiqueta (abajo).

**Queda fuera:** #413 (#411, #412: cohorte con respuesta declarada y rediseño de la app como
gemelo interactivo). Es trabajo posterior a la etiqueta de entrega.

## Qué puede entrar después del congelamiento

- **Correcciones P0** ([`workflow.md`](workflow.md)), por PR contra `main` con revisión aprobada
  de otra persona y los checks locales citados. Una corrección P0 no mueve `v0.1.0`: se etiqueta
  `v0.1.1` sobre el nuevo commit verificado.
- **Documentación y material de la demostración y la defensa** (A134, #374; A139, #381) que no
  cambie `src/`, `scripts/`, `configs/` ni las dependencias.
- Lo demás espera a después de la entrega.

Las reglas de protección de la rama `main` son decisión del propietario del repositorio
(`jvnioo`); no se cambian. El congelamiento es un acuerdo del equipo, registrado en #366.

## Checks sobre la versión

Corridos sobre el estado final de la rama `chore/365-a127-code-freeze` (base `main` `b82a161`). Se
repiten sobre la etiqueta una vez creada y el resultado se anota en #367.

| Campo | Valor |
|---|---|
| Fecha | 2026-12-03 |
| Entorno | Windows 11 (10.0.26300), Python 3.12.0, torch 2.14.1+cpu, torch_geometric 2.8.0.post1, streamlit 1.67.0 |

| Comprobación | Resultado |
|---|---|
| `ruff check .` / `ruff format --check .` | sin observaciones |
| `mypy src` | sin errores en 140 archivos |
| `pytest -m e2e` | 18 pasan |
| `pytest` | 3027 pasan, 2 omitidas |
| `NUTRIGRAPHDT_REQUIRE_GRAPH=1 pytest` | 3027 pasan, 2 omitidas |

Las 2 omitidas son las figuras de `tests/integration/test_plot_gnn_runs_script.py`, que requieren
el extra `plots` (matplotlib), no instalado en este entorno.

El entorno no es exactamente el de `requirements-lock.txt` (Python 3.13.17, torch 2.15.0+cpu,
torch_geometric 2.8.1), que fue el de la corrida de A125 ([`e2e-cases.md`](e2e-cases.md)). Las dos
corridas pasan; la diferencia queda anotada.

## Issues abiertas al congelar

| Issue | Estado | Motivo |
|---|---|---|
| #365, #366, #367 (A127) | Se cierran con este PR | Esta actividad. |
| #374–#377 (A134, ambiente de demostración) | Siguen abiertas | Bloqueadas por A127; pasan a `Ready` al cerrarse #365. Entran después del congelamiento como documentación. |
| #381–#384 (A139, ensayo de defensa) | Siguen abiertas | Bloqueadas por A134 (#374). |
| #411, #412 (cohorte con respuesta y rediseño de la app) | Siguen abiertas, PR #413 | Trabajo posterior a la entrega; no entra en `v0.1.0`. |

Ninguna Issue abierta es un defecto P0.

## Ramas

El repositorio no borra las ramas fusionadas automáticamente. El 2026-12-03 se borraron de
`origin` las 38 ramas ya fusionadas en `main` (entre paréntesis, el commit al que apuntaban, por si
hay que restaurar alguna con `git push origin <commit>:refs/heads/<rama>`):

`chore/format-synthetic-nodes-test` (`eab637f`), `docs/119-overfit-figures` (`8eb9a47`),
`docs/135-research-response` (`73b01c9`), `docs/136-data-contract-v2` (`157e706`),
`docs/158-d06-restricciones-bioquimicas` (`312cc74`), `docs/77-gnn-architecture-design` (`3ce1a49`),
`feat/101-d1-full-split` (`8f8b53b`), `feat/102-baselines-d1` (`7e1b705`),
`feat/103-gnn-synthetic-eval` (`5376de4`), `feat/104-gnn-d1-eval` (`86adf1f`),
`feat/105-gnn-hparam-seeds` (`414caf0`), `feat/106-model-comparison` (`db03148`),
`feat/107-gnn-learning-curves` (`29a2b75`), `feat/108-reproduce-run` (`13a2d74`),
`feat/137-evidence-method` (`5c01ff4`), `feat/138-d1-cohort` (`566820f`),
`feat/139-pen-cross-validation` (`b89dd92`), `feat/141-holofood-assemblies` (`c7b893a`),
`feat/146-scfa-compositional-target` (`759e23f`), `feat/147-host-covariates` (`2398da8`),
`feat/151-derived-instances` (`6efa076`), `feat/163-constraints-interface` (`eae0a30`),
`feat/166-composite-loss` (`0f349ad`), `feat/71-train-val-test-split` (`157dc6f`),
`feat/72-evaluation-metrics` (`a75ad9e`), `feat/73-tabular-features` (`26ced5f`),
`feat/74-linear-baselines` (`8cd81f5`), `feat/75-tree-baselines` (`019e5e6`),
`feat/76-compare-baselines` (`d518201`), `feat/78-homo-sage` (`05532a1`),
`feat/79-hetero-sage` (`13e280e`), `feat/80-hetero-gat` (`ba1fb60`),
`feat/83-gnn-overfit-check` (`314823d`), `feat/84-model-config-factory` (`e9fbb9e`),
`feat/95-prepare-dataloaders` (`2da4b11`), `feat/98-training-config-seeds` (`effc5f9`),
`fix/133-split-hash-canonical` (`f030b38`), `test/82-gnn-tensor-tests` (`04787dd`).

Las ramas de #408 y #410 se borraron al fusionarlos. Quedan en `origin` solo `main`, la rama de
#413 (abierto) y la de este PR, que se borra al fusionarlo.

## Crear y verificar la etiqueta

Después de fusionar este PR:

```bash
git switch main
git pull --ff-only
git tag -a v0.1.0 -m "NutriGraphDT 0.1.0: versión de entrega (A127, #365)"
git push origin v0.1.0
git ls-remote --tags origin v0.1.0
```

Luego, sobre `git switch --detach v0.1.0`, los checks de [`CONTRIBUTING.md`](../../CONTRIBUTING.md)
y `pytest -m e2e`, con el resultado en #367.
