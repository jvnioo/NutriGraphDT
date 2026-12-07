# Validación final del modelo de entrega (A121, #424)

- **Código:** `nutrigraphdt.final_validation`; script `scripts/validate_final_model.py`.
- **Reporte versionado:** [`reports/validation/final_model.md`](../../reports/validation/final_model.md)
  (y `final_model.json`). Se regenera con `python scripts/validate_final_model.py`, que sale con
  error si una comprobación falla.
- **Prueba:** `tests/integration/test_final_validation.py` exige que se cumplan y que el registro
  versionado coincida con la ejecución.

El reporte junta tres evaluaciones, cada una rotulada por su fuente de datos:

| Sección | Fuente | Qué se evalúa |
|---|---|---|
| 1. Modelo de entrega | Sintética (`synthetic_response`, página Gemelo, #411) | Reproducción de las predicciones congeladas, ajuste en test y recuperación de la regla declarada: para cada entrada, efecto del mínimo al máximo del rango frente a `2·β`. |
| 2. Escenarios del catálogo | Sintética (`synthetic`, `configs/scenarios/`) | Estado obtenido frente al esperado y diferencias por AGCC con `compare_scenario`. |
| 3. D1 (HoloFood) | Pública, **exploratoria** | Métricas de la validación cruzada por corral (#139) de los reportes versionados de #142 y de los baselines composicionales. No se reentrena: D1 no es fuente de la entrega (#296) y la corrida tarda horas (`scripts/evaluate_gnn_d1_composition.py`). |

## Resultado (2026-12-06)

- El motor reproduce las predicciones congeladas de los 20 animales de test (diferencia máxima
  ~1e-7).
- En test, R² 0,92 en las fracciones y en `ln T`, como publicó #411.
- Las ocho entradas tienen la dirección de la regla; las tres sin efecto (grasa, calcio, fósforo)
  mueven `ln T` y los logits menos de 0,04.
- Los seis escenarios del catálogo dan el estado esperado.
- En D1 la mejor GNN (`homo_sage`, R² de fracciones 0,07 ± 0,31) no alcanza al mejor baseline
  (`random_forest`, 0,15 ± 0,27), como ya registró #142.

Las desviaciones respecto de los avances previos están en la sección 4 del reporte, cada una con su
explicación: un efecto atenuado (energía metabolizable, 75 % del declarado), algunos extremos no
estimables y el resultado de D1. Ninguna es un defecto, así que no se abre una Issue nueva.

> **Datos sintéticos.** La regla de `synthetic_response` es una convención para demostrar la
> plataforma; recuperarla muestra que el modelo aprende lo que hay en los datos, no un efecto
> biológico.
