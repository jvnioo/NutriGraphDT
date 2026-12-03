# Casos de prueba E2E de la Web App (A105, #338)

- **Suite:** `tests/e2e/test_web_app_flow.py`, marcador `e2e` (`pytest -m e2e`).
- **Reporte:** `python scripts/report_e2e.py` → [`reports/e2e/report.md`](../../reports/e2e/report.md).
- **Datos:** cohorte sintética y corridas sintéticas congeladas (`tests/fixtures/api/frozen_runs/`);
  escenarios del catálogo [`configs/scenarios/`](../../configs/scenarios/README.md). Sin red ni
  navegador.

Cada caso es una prueba cuyo nombre empieza por su identificador (`test_e2e_NN_…`). El recorrido
usa una sola sesión de Streamlit: lo que una página guarda lo leen las siguientes.

| Caso | Escenario | Pasos | Resultado esperado |
|---|---|---|---|
| E2E-01 | `crude-protein-270` | Inicio → Escenario (catálogo, simular) → Resultados → exportar JSON y CSV → Grafo → Explicación | Estimable; resultados con intervalo «calibrado» (#391) y advertencias; JSON vuelve a cargarse sin pérdida; CSV con 8 filas rotuladas; el grafo es el del escenario y dice «N de 10 taxones»; la explicación se muestra con sus advertencias. |
| E2E-02 | Todo el catálogo | Escenario (catálogo, simular) → Resultados | Cada escenario da su `expected_status`; uno no estimable lo dice en Resultados. |
| E2E-03 | Dosis 0 (formulario) | Escenario (formulario, dosis 0, simular) → Resultados | No estimable; sin cifras del intervenido ni «Total T». |
| E2E-04 | Proteína 195 y 270 g/kg (extremos del diccionario sintético) | Escenario (formulario) | Estimable, con la advertencia de que el valor no se observó en el train. |
| E2E-05 | `additive-dose-control` (fuera de soporte) | Escenario (catálogo) | No estimable, sin diferencias numéricas; motivos del lado intervenido. |
| E2E-06 | Entrada inválida (dosis −1) después de un basal | Escenario (catálogo basal) → formulario con dosis −1 | Error que nombra «Dosis del aditivo», sin traza; el resultado anterior no cambia. |
| E2E-07 | Intervención vacía | Escenario (formulario sin cambios) | Basal: intervención vacía y diferencia cero exacta. |
| E2E-08 | `crude-protein-195` | Simular → Resultados → recargar → volver a Escenario | El escenario y el resultado se conservan. |
| E2E-09 | `crude-protein-270` | Simular → cambiar a la corrida con restricciones | Se vuelve a calcular con `synthetic_constrained` y da el estado esperado. |
| E2E-10 | `crude-protein-270` | Simular → Reiniciar → Resultados | La sesión queda vacía y Resultados dice que no hay resultado. |
| E2E-11 | Sin escenario | Abrir cada página | Ninguna falla; todas llevan el rótulo de datos sintéticos. |

Además, `tests/e2e/test_demo_script.py` recorre paso a paso el [guion preliminar de la demo](demo-script-preliminary.md) (A123); en el reporte aparece con el nombre de su prueba.

## Defectos encontrados (A105-P3)

| Defecto | Severidad | Caso | Corrección |
|---|---|---|---|
| Al volver a la página Escenario, Streamlit reinicia el selector del catálogo y la página simulaba el primer escenario, pisando el de la sesión. Resultados y Grafo pasaban a mostrar otro escenario. | P0: muestra datos erróneos | E2E-08 | El catálogo simula solo al enviar («Simular escenario») y el selector y el modo se inicializan con el escenario de la sesión. |
| «Reiniciar el escenario» no dejaba la sesión vacía: la página Escenario volvía a simular el escenario por omisión. | P1 | E2E-10 | Igual que el anterior: sin envío no se simula. |

No quedan defectos pendientes de la suite.

## Corrida de entrega (A125, #362)

Verificación previa al congelamiento (A127) sobre `main` integrado después de A136 (#378).

- **Commit de `main`:** `1ed648b` (merge de #407). La rama `fix/362-a125-e2e-delivery` solo
  agrega la corrección de la etiqueta del reporte (abajo); el código de la app es el de `main`.
- **Entorno:** Windows 11 (10.0.26300), Python 3.13.17, torch 2.15.0+cpu, torch_geometric 2.8.1,
  streamlit 1.67.0, plotly 7.2.0, pydantic 2.14.4; dependencias de `requirements-lock.txt`.
- **Datos:** cohorte y escenarios sintéticos (#296); D1 no interviene.

| Comprobación | Resultado |
|---|---|
| `pytest -m e2e` | 18 pasan, 0 fallan ([`reports/e2e/report.md`](../../reports/e2e/report.md)) |
| `pytest` (suite completa) | 3026 pasan, 2 omitidas (descarga completa de HoloFood ausente) |
| `NUTRIGRAPHDT_REQUIRE_GRAPH=1 pytest` | 3026 pasan, 2 omitidas (las mismas) |
| `ruff check .` / `ruff format --check .` | sin observaciones |
| `mypy src` | sin errores en 140 archivos (ver nota) |

**Nota sobre `mypy`.** En el equipo de la corrida, Smart App Control de Windows bloquea la DLL de
`librt` (runtime de mypyc), y `mypy` no arranca. Se corrió `mypy 2.4.1` en un contenedor
`python:3.13-slim` con `requirements-lock.txt` instalado. Es un problema del equipo, no del código.

### Defectos (A125-P2, #364)

| Defecto | Severidad | Corrección |
|---|---|---|
| El reporte E2E mostraba como caso «?» la prueba del guion de demo, que no sigue `test_e2e_NN_`. | P2: registro confuso | `scripts/report_e2e.py` usa el nombre de la prueba; prueba de regresión en `tests/unit/test_report_e2e_script.py`. |

No se encontraron defectos P0: la suite E2E y la suite completa pasan en `main` integrado.
