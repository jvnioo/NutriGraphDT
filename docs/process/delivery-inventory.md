# Inventario de entrega (A124)

Este inventario corresponde a la entrega A124 (#358), sus sub-Issues #359, #360 y #361,
y se verifica contra el contenido versionado de la rama `main`.

La entrega pública usa la cohorte y los escenarios **sintéticos**. D1 HoloFood permanece
como resultado exploratorio y no forma parte del flujo de plataforma ni de simulación final.

## Artefactos y ubicación

| Artefacto | Ubicación versionada | Forma de regenerarlo o verificarlo |
|---|---|---|
| Código fuente | `src/nutrigraphdt/` | Instalar el paquete editable y ejecutar los checks locales. |
| Punto de entrada de entrega | `scripts/run_delivery.py` | `python scripts/run_delivery.py`. |
| Prueba de humo del flujo completo | `scripts/smoke_test.py`, `reports/smoke/` | `python scripts/smoke_test.py` ([smoke-test.md](smoke-test.md)). |
| Aplicación de demostración | `scripts/demo_app.py` | `streamlit run scripts/demo_app.py`. |
| Contratos y configuración | `configs/` | Leer o ejecutar la entrega; cada reporte registra sus hashes. |
| Dataset sintético | `src/nutrigraphdt/data/synthetic.py`, `scripts/generate_synthetic_dataset.py` | `python scripts/generate_synthetic_dataset.py --seed 7 --output artifacts/synthetic/v1`. |
| Configuración del modelo | `configs/`, `src/nutrigraphdt/models/` | Cargar el archivo de configuración correspondiente y ejecutar el script de entrenamiento o la entrega. |
| Checkpoint sintético congelado | `tests/fixtures/api/frozen_runs/synthetic/checkpoint.pt` | Reproducir el fixture con la suite E2E/API; no descargar ni consultar `data/raw/`. |
| Reporte final de entrega | `reports/delivery/report.md`, `reports/delivery/results.json` | `python scripts/run_delivery.py`. |
| Figuras de entrega | `reports/delivery/figures/` | `python scripts/run_delivery.py` o el script de figuras documentado. |
| Métricas y resultados | `reports/` | Ejecutar los scripts y suites indicados por cada subdocumento. |
| Guía de reproducibilidad | `docs/process/reproducibility-guide.md` | Revisar y seguir desde un clon limpio. |
| Contrato y arquitectura | `docs/architecture/`, `docs/graph/`, `docs/synthetic-dataset/` | Verificar contra código y tests. |
| Model card | `docs/models/model-card.md` | Verificar arquitectura, configuración, métricas y hash del checkpoint contra los reportes. |
| Revisión de licencias y procedencia | `docs/process/delivery-license-audit.md` | Repetir los comandos documentados en esa revisión. |

## Artefactos no versionados

No forman parte del repositorio ni deben empujarse a Git:

- `data/raw/`, `data/interim/` y `data/processed/`.
- `artifacts/`, `checkpoints/`, `runs/` y otros resultados generados grandes.
- `.env`, claves privadas, tokens y archivos `.pem` o `.key`.
- `.claude/` y otra configuración local de asistentes.

Los archivos pequeños usados por las pruebas quedan en `tests/fixtures/` y deben documentar su
procedencia. La guía de reproducibilidad debe indicar cómo regenerar datos sintéticos sin red.

## Paquete de entrega

El paquete mínimo verificable contiene:

1. Código y configuración versionados.
2. Model card y checkpoint sintético congelado con su SHA-256.
3. Reportes versionados de entrega, simulación y validación.
4. Documentación técnica, guía de reproducibilidad y índice actualizado.
5. Evidencia de checks locales y ausencia de secretos o datos crudos.

## Verificación del inventario

Comandos usados para construir y revisar la lista:

```bash
git ls-files
git ls-files 'src/**' 'scripts/**' 'configs/**' 'docs/**' 'reports/**' 'tests/fixtures/**'
git ls-files 'data/**' 'artifacts/**' 'checkpoints/**' '.claude/**'
sha256sum tests/fixtures/api/frozen_runs/synthetic/checkpoint.pt
```
