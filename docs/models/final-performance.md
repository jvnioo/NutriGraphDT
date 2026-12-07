# Análisis final de desempeño, coherencia e incertidumbre (A131, #426)

- **Código:** `nutrigraphdt.performance`; script `scripts/analyze_final_performance.py`.
- **Reporte:** [`reports/performance/final.md`](../../reports/performance/final.md) (y
  `final.json`). Cada cifra enlaza el reporte versionado del que sale.
- **Prueba:** `tests/integration/test_final_performance.py`.

El reporte junta, rotulado por fuente: el modelo de entrega (`synthetic_response`) frente a
baselines en el mismo test y en validación cruzada, la GNN de la cohorte de DS-01 en CV (A68-P2), D1
en CV por corral (exploratorio), la coherencia bioquímica de A84 y la calibración de #391.

## Lectura (2026-12-06)

- **Modelo de entrega.** La GNN recupera la regla sintética (R² de fracciones 0,92 en test), pero
  un ridge sobre las ocho entradas da 0,93 en el mismo test y 0,97 ± 0,01 en CV. Es lo esperable:
  la regla es lineal en las entradas y el microbioma no responde a la dieta, así que el grafo no
  aporta información que el ridge no tenga. La GNN demuestra el flujo de la plataforma, no una
  ventaja del grafo.
- **DS-01.** R² negativo en todas las GNN: los AGCC no dependen de las entradas.
- **D1 (exploratorio).** La mejor GNN no alcanza al mejor baseline y la dispersión entre folds es
  mayor que la diferencia (#142).
- **Coherencia.** Ninguna restricción activa se viola (A84).
- **Incertidumbre.** Cobertura al 80 % en test entre 72 % y 79 %, compatible con el nominal en las
  seis salidas (#391). El intervalo de `synthetic_response` no está calibrado para esa cohorte.

Límites de estas cifras: [`limitations.md`](limitations.md); cómo leerlas:
[`interpretation-criteria.md`](interpretation-criteria.md).
