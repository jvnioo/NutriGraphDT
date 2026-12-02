# Prueba de humo del flujo completo (A136-P2, #380)

> **Datos sintéticos: los targets no dependen de la dieta ni del aditivo (DS-01). Una diferencia entre escenarios describe al modelo, no un efecto causal.**

- **Comando:** `python scripts/smoke_test.py`
- **Fecha:** 2026-12-01T21:29:53+0000
- **Entorno:** python 3.13.18, torch 2.15.0+cu132, torch_geometric 2.8.1, sklearn 1.9.1, pydantic 2.14.4, streamlit 1.67.0 (Linux-6.18.44-fc-v1098-x86_64-with-glibc2.39)
- **Resultado:** pasa

| Paso | Qué se comprobó | Resultado | Segundos |
|---|---|---|---|
| Datos | Cohorte de 20 animales (640 nodos, 1602 aristas); hallazgos: WARNING 3 | pasa | 0.04 |
| Modelo | Corrida corta `20261201-212951_homo_sage_with_inferred_s0_f0` con `configs/training/smoke.json`; animales: train 12, inner_val 4, test 4 | pasa | 2.33 |
| Simulación | `crude-protein-270`: estado `estimable` (esperado `estimable`), 4 diferencias, sintético = True | pasa | 0.11 |
| App (script) | `AppTest` de `scripts/demo_app.py`: excepciones 0, rótulo sintético = True | pasa | 0.24 |
| App (servidor) | `streamlit run scripts/demo_app.py --server.headless=true`: `/_stcore/health` = `ok`, `/` sirve la página = True | pasa | 0.79 |

La corrida corta no se compara con las corridas congeladas: eso lo hace `python scripts/run_delivery.py` ([delivery.md](../../docs/process/delivery.md)). El recorrido completo de la app es la suite E2E (`pytest -m e2e`).
