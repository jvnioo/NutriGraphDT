# Casos de prueba E2E de la Web App (#412; antes A105, #338)

- **Suite:** `tests/e2e/test_web_app_flow.py`, marcador `e2e` (`pytest -m e2e`).
- **Reporte:** `python scripts/report_e2e.py` → [`reports/e2e/report.md`](../../reports/e2e/report.md).
- **Datos:** cohorte sintética con respuesta declarada y su corrida congelada
  (`tests/fixtures/api/frozen_runs/synthetic_response/`, #411). Sin red ni navegador.

Cada caso es una prueba cuyo nombre empieza por su identificador (`test_e2e_NN_…`). El recorrido
usa una sola sesión de Streamlit sobre la página Gemelo y la página Modelo y datos (#412).

| Caso | Pasos | Resultado esperado |
|---|---|---|
| E2E-01 | Abrir Gemelo | Animal del test sin cambios: cuatro cifras (total y tres AGCC) «sin cambio», ocho entradas. |
| E2E-02 | Fibra bruta a 60 g/kg | Sube el total y el butirato; «Modificadas: Fibra bruta»; intervalo del total. |
| E2E-03 | Grasa bruta al mínimo | El total cambia menos de 5 %: la regla no da efecto a la grasa. |
| E2E-04 | «Restablecer las entradas del animal» | Todo vuelve a «sin cambio». |
| E2E-05 | Elegir otro animal | Se cargan sus entradas; 20 animales de test; sin cambios. |
| E2E-06 | Vista Curva de respuesta | Selector en Fibra bruta y la curva con su nota. |
| E2E-07 | Vista ¿Qué entrada pesa más? | Nombra la entrada que más mueve el total. |
| E2E-08 | Vista Grafo del animal | Grafo con la nota de qué se edita. |
| E2E-09 | Página Modelo y datos | R² de test, la regla y los límites. |
| E2E-10 | Mover una entrada y «Reiniciar el escenario» (barra lateral) | La página Gemelo vuelve al animal base. |

`tests/e2e/test_demo_script.py` recorre paso a paso el [guion de la demostración](demo-script.md)
y comprueba sus cifras; en el reporte aparece con el nombre de su prueba.

## Suite anterior (A105)

La suite de A105 recorría las páginas Escenario, Resultados, Grafo y Explicación, que salieron del
menú en #412. Sus casos E2E-01 a E2E-11 se reemplazaron por los de arriba; sus defectos:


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
