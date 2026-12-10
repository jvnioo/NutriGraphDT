# Coherencia bioquímica de las salidas de los escenarios (A84, #418)

> **Revisión de Desarrollo, no aprobación de Investigación.** Comprueba las restricciones activas
> del código (`constraint_catalog`) sobre las predicciones que muestra la plataforma. No valida la
> plausibilidad biológica: los datos son sintéticos.

- **Código:** `nutrigraphdt.simulation.coherence`; script `scripts/check_scenario_coherence.py`.
- **Reporte:** [`reports/scenarios/coherence.md`](../../reports/scenarios/coherence.md) (y
  `coherence.json`), con cada hallazgo, su estado (coherente, a revisar o sin fuente) y su fuente.
- **Prueba:** `tests/integration/test_scenario_coherence.py`.

## Qué se revisa

Las predicciones estimables de dos fuentes:

1. el catálogo de `configs/scenarios/` con la corrida `synthetic`: basal e intervenido de cada
   escenario (las salidas de A83, [`scenario-comparison.md`](scenario-comparison.md) §7);
2. la página Gemelo (`synthetic_response`): cada animal de test en su basal y con cada entrada en
   el mínimo y el máximo de su rango (el barrido de A121, [`final-validation.md`](final-validation.md)).

Sobre ellas se evalúan las restricciones de [`constraints.md`](constraints.md): no negatividad de
fracciones y concentraciones, cierre simplex y la cota de propionato de D-06 v1 (`p_p ≤ 2/3`).

## Resultado (2026-12-06)

- Ninguna restricción se viola en ninguna fuente (VR 0 %). La no negatividad es una garantía de la
  inversa composicional, no evidencia de mejora.
- El propionato máximo es 0,34, lejos de la cota de D-06. D-06 se derivó para el ciego de D1 con
  los supuestos S1–S3: en datos sintéticos la revisión solo comprueba la mecánica.
- Las predicciones no estimables (4) no llevan cifras y quedan fuera, como exige D-06 §7.
- **Sin fuente:** ninguna restricción aprobada acota el total de AGCC (47 a 142 mmol/kg en estas
  predicciones). Investigación decidió no fijar una cota ([decisión de Investigación](../research/decision_total_scfa_bound.md), #431). Lactato y
  succinato no se predicen.
