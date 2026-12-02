# Prueba de humo del flujo completo (A136-P2, #380)

- **Comando:** `python scripts/smoke_test.py` (sin red ni `data/raw/`; unos segundos en CPU).
- **Reporte:** [`reports/smoke/report.md`](../../reports/smoke/report.md) y `results.json`.
- **Código:** `nutrigraphdt.smoke`; prueba en `tests/integration/test_smoke.py`.

> **Datos sintéticos.** Usa la cohorte sintética de `build_synthetic_cohort` y el catálogo de
> escenarios; D1 queda como resultado exploratorio ([alcance](final-scope.md)). Los targets
> sintéticos no dependen de la dieta ni del aditivo (DS-01): una diferencia entre escenarios
> describe al modelo, no un efecto causal.

## Qué comprueba

1. **Datos.** `build_synthetic_cohort(20, first_seed=1)` y `validate_graph`, sin hallazgos `ERROR`.
2. **Modelo.** Una corrida corta de `homo_sage` con
   [`configs/training/smoke.json`](../../configs/training/smoke.json) (3 épocas; los 4 últimos
   animales como test). La corrida queda en `artifacts/smoke/` (sin versionar).
3. **Simulación.** El escenario de referencia `crude-protein-270` contra la corrida corta, con
   `compare_scenario`: debe dar su `expected_status` y quedar rotulado como sintético.
4. **App.** Ejecuta `scripts/demo_app.py` con `AppTest` (página de inicio, sin excepciones y con
   el rótulo de datos sintéticos) y levanta `streamlit run scripts/demo_app.py` sin navegador
   hasta que `/_stcore/health` responde `ok` y `/` sirve la página. `--no-server` omite este
   último paso (por ejemplo, si el puerto no puede abrirse).

El comando termina con código `0` si todos los pasos pasan y `1` si alguno falla.

## Qué no reemplaza

- La **validación de entrega** (`python scripts/run_delivery.py`, [delivery.md](delivery.md)):
  la corrida corta no se compara con las corridas congeladas.
- La **suite E2E** de la Web App (`pytest -m e2e`, [e2e-cases.md](e2e-cases.md)), que recorre
  todas las páginas.
