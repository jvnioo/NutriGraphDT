# Congelamiento de código y versión de entrega `v0.1.0` (A127, #365)

- **Versión:** `0.1.0` (`pyproject.toml` y `nutrigraphdt.__version__`; antes `0.1.0.dev0`).
- **Etiqueta:** `v0.1.0`, anotada, sobre el commit de `main` que fusiona este cambio. El hash
  exacto queda en la nota de la etiqueta y en #366, porque no se conoce antes de fusionar.
- **Acuerdo:** registrado en #366 (2026-12-03); alcance actualizado el 2026-12-06 (abajo).

> **Datos sintéticos.** La versión de entrega usa la cohorte y los escenarios sintéticos; D1 es un
> resultado exploratorio fuera de la entrega ([alcance](final-scope.md)).

## Qué contiene la versión

La versión es `main` después de la integración final (A136, #378), de la corrida E2E de entrega
(A125, #362) y de las versiones de despliegue de Streamlit Community Cloud (#409). Entre el commit
verificado en A125 y la etiqueta entran:

| Cambio | PR | Toca `src/` | Efecto |
|---|---|---|---|
| Versiones de `scripts/requirements.txt` iguales a `requirements-lock.txt`, con prueba | #410 | No | El despliegue instala las versiones de la entrega. |
| Cohorte sintética con respuesta declarada (`synthetic_response`, fixtures congelados) y página Gemelo interactiva (#411, #412) | #413 | Sí (`demo/`, `api/`, `data/`) | La app de la entrega es el gemelo interactivo sobre `synthetic_response`. Agrega [`demo-script.md`](demo-script.md). |
| Uso del modelo serializado en el motor compartido (#412) | #415 | Sí (`api/engine.py`) | Predicciones concurrentes de la app no se mezclan. |
| Pruebas de robustez y rechazo de entradas fuera de `float32` y salidas no finitas (A129, #425) | #427 | Sí (`api/engine.py`) | La API responde con error del contrato o `no_estimable` en vez de caerse. |
| Número de versión `0.1.0` | este | Solo `__version__` | La cohorte sintética exportada y el grafo construido registran `generator_version` `0.1.0`. Ningún fixture versionado guarda ese campo. |

Por eso los checks se repiten sobre el estado final de esta rama, que es el árbol que lleva la
etiqueta (abajo).

**Cambio de alcance (2026-12-06).** El acuerdo inicial dejaba fuera #413. #413 y #415 se fusionaron
en `main` el 2026-12-03, antes de etiquetar, y #427 (A129) el 2026-12-06; la etiqueta se crea sobre
`main`, así que `v0.1.0` los incluye. Queda registrado en #366.

## Qué puede entrar después del congelamiento

- **Correcciones P0** ([`workflow.md`](workflow.md)), por PR contra `main` con revisión aprobada
  de otra persona y los checks locales citados. Una corrección P0 no mueve `v0.1.0`: se etiqueta
  `v0.1.1` sobre el nuevo commit verificado.
- **Documentación y material de la demostración y la defensa** (A134, #374; A139, #381) que no
  cambie `src/`, `scripts/`, `configs/` ni las dependencias. A134 parte del guion que agregó #413,
  [`demo-script.md`](demo-script.md).
- Lo demás espera a después de la entrega.

Las reglas de protección de la rama `main` son decisión del propietario del repositorio
(`jvnioo`); no se cambian. El congelamiento es un acuerdo del equipo, registrado en #366.

## Checks sobre la versión

Corridos sobre el estado final de la rama `chore/365-a127-code-freeze`, actualizada con `main`
`b72f645` (incluye #413, #415 y #427). Se repiten sobre la etiqueta una vez creada y el resultado
se anota en #367.

| Campo | Valor |
|---|---|
| Fecha | 2026-12-06 |
| Entorno | Windows 11 (10.0.26300), Python 3.13.17, torch 2.15.0+cpu, torch_geometric 2.8.1 (el de `requirements-lock.txt`) |

| Comprobación | Resultado |
|---|---|
| `ruff check .` / `ruff format --check .` | sin observaciones (509 archivos) |
| `mypy src` | sin errores en 145 archivos |
| `pytest -m e2e` | 14 pasan |
| `NUTRIGRAPHDT_REQUIRE_GRAPH=1 pytest` | 3131 pasan, 2 omitidas |

Las 2 omitidas son las pruebas de `tests/integration/test_holofood_source.py` que requieren la
descarga completa de HoloFood (`scripts/fetch_holofood.py`), que no se versiona.

La primera corrida de este registro (2026-12-03, base `b82a161`, Python 3.12.0 y torch 2.14.1)
dio 3027 pasan y 2 omitidas; se rehízo porque el árbol cambió con #413, #415 y #427.

## Issues abiertas al congelar

| Issue | Estado | Motivo |
|---|---|---|
| #365, #366, #367 (A127) | Se cierran con este PR | Esta actividad. |
| #374–#377 (A134, ambiente de demostración) | Siguen abiertas | Bloqueadas por A127; pasan a `Ready` al cerrarse #365. Entran después del congelamiento como documentación. |
| #381–#384 (A139, ensayo de defensa) | Siguen abiertas | Bloqueadas por A134 (#374). |
| #416–#424, #426 (A82–A86, A112–A114, A121, A131: escenarios, resultados y redacción científica) | Siguen abiertas | Análisis y documentación sobre la versión etiquetada; no cambian `src/`. |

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

Las ramas de #408, #410, #413, #415 y #427 se borraron al fusionarlos. Quedan en `origin` solo
`main` y la rama de este PR, que se borra al fusionarlo.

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
