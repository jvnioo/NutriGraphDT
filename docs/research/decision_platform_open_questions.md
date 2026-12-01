# Decisión: tres preguntas abiertas de la plataforma de escenarios

**Emite:** Investigación. **Estado:** emitido el 29-11-2026 (versión 1.0).
**Responde a:** las preguntas que Desarrollo dejó para Investigación en
[`api-contract.md`](../architecture/api-contract.md) §5 y §8,
[`scenario-comparison.md`](../models/scenario-comparison.md) §6 y
[`technical-qa.md`](../process/technical-qa.md) §8.
**Base:** [D-06](<D-06 — Restricciones bioquímicas para D1.md>) §7,
[grafo mínimo de D1](decision_minimal_graph_D1.md) (#256) y
[alcance final](../process/final-scope.md) (#296).

**Respuesta corta.** Las tres respuestas confirman el comportamiento actual o piden un ajuste
pequeño, sin bloquear la entrega:

1. No se fija un umbral de «diferencia relevante». La diferencia se informa con su intervalo,
   sin calificarla. **Sin cambios.**
2. Una entrada fuera de lo observado en el train sigue siendo **advertencia** y no
   `no_estimable`. **Sin cambios.**
3. `trial_code` y `sampling_day` **salen del vocabulario intervenible**, aunque siguen siendo
   entradas del modelo. Es un cambio pequeño de prioridad P3, que solo afecta a la corrida
   `d1_fixture`.

## 1. Umbral de «diferencia relevante» entre escenarios

**Decisión: no se fija.** La plataforma informa la diferencia entre el escenario y su basal con
el intervalo calibrado de cada predicción (#391), sin rotularla como «relevante» o «no
relevante».

- **No hay fuente.** Ninguna decisión de `docs/research/` ni la literatura revisada para D-03 y
  D-06 da un umbral de cambio en la composición de AGCC con significado biológico. Fijarlo
  sería inventar un valor.
- **En datos sintéticos el umbral no tendría sentido.** Los targets sintéticos no dependen de la
  dieta ni del aditivo (DS-01). Una diferencia describe al modelo, no un efecto, así que ningún
  umbral la convertiría en un resultado biológico.
- **Ya hay una medida de incertidumbre.** El intervalo calibrado (A101-P1b) muestra cuánto puede
  variar cada predicción. Si las barras del basal y del escenario se superponen, el usuario lo ve
  sin que la plataforma lo califique.

**Para Desarrollo:** nada que cambiar. `scenario-comparison.md` §6 y `technical-qa.md` §8 pueden
citar esta decisión en vez de «pregunta abierta».

## 2. Entrada fuera de lo observado en el train

**Decisión: se mantiene `COVERAGE_WARNING` como advertencia y no cambia el estado.** El
`no_estimable` sigue definido por el soporte de las fracciones predichas (D-06 §7).

- **D-06 §7 protege las salidas, que es lo que se informa.** Si la predicción del escenario cae
  fuera de lo que la corrida vio, ya es `no_estimable` (por ejemplo, `additive-dose-control`).
- **Volverlo `no_estimable` anularía la simulación de dieta.** En la cohorte sintética toda la
  dieta es constante en el train (proteína bruta 215 g/kg). Con esa regla, todo escenario de dieta
  sería `no_estimable`, incluidos `crude-protein-195` y `crude-protein-270`. Habría que rehacer el
  catálogo, las pruebas E2E, el reporte de entrega y el guion de la demostración, y la plataforma
  ya no podría mostrar lo que debe demostrar.
- **La extrapolación ya se declara.** La advertencia dice qué entrada no se observó y qué valores
  vio la corrida, y todo resultado lleva el rótulo de datos sintéticos.

**Para Desarrollo:** nada que cambiar. La advertencia actual cumple esta decisión.

## 3. `trial_code` y `sampling_day` como variables intervenibles

**Decisión: salen del vocabulario de variables intervenibles y siguen siendo entradas del
modelo.**

- **No son intervenciones nutricionales.** `trial_code` identifica el ensayo, un lote con su
  estación y su manejo. `sampling_day` es la edad del animal al muestreo. Ninguna de las dos es
  algo que se cambie en la dieta o el aditivo. «Mover» a un animal de ensayo o de día no describe
  un escenario nutricional, y su diferencia mezclaría efectos de lote y de edad (D-03, D-07).
- **Siguen en `x` del huésped** como covariables de ajuste (contrato v2 §3). Excluirlas solo del
  vocabulario intervenible no cambia el modelo ni sus predicciones.
- **Alcance.** Solo afecta a la corrida `d1_fixture`. Las corridas sintéticas de la plataforma no
  tienen esas covariables, y D1 no es fuente de la plataforma (#296).

**Para Desarrollo (P3, no bloquea la entrega):** en `ScenarioEngine.variables`
(`api/engine.py`), omitir las covariables `trial_code` y `sampling_day` del huésped, y rechazar
una intervención sobre ellas con un mensaje que cite esta decisión. `sex`, `breed` y la dieta
siguen siendo intervenibles.

## 4. Supuestos y limitaciones

1. Las decisiones 1 y 2 valen para la plataforma con datos sintéticos. Si la plataforma se
   conecta algún día a datos reales con dietas variadas, la pregunta 2 se reabre con la cobertura
   real del train.
2. La decisión 3 se apoya en el diseño de D1 (ensayos por estación, muestreo a los días 7, 21 y
   35). Otro conjunto de datos puede tener otras covariables de lote.
3. No se usó ningún servicio de pago.

## Emisión y control de versiones

Yo, **Vicente Fuentes Rodríguez**, sublíder del Área de Investigación del proyecto Microbioma
Digital, confirmo la emisión de este documento a la Célula de Desarrollo.

| Campo | Detalle |
|---|---|
| Documento | Decisión: tres preguntas abiertas de la plataforma de escenarios |
| Emitido por | Célula de Investigación · Proyecto NutriGraphDT |
| Responsable de la emisión | Vicente Fuentes Rodríguez, sublíder del Área de Investigación |
| Destinatario | Célula de Desarrollo · sublíder Julio Provoste Palacios |
| Versión | 1.0 |
| Fecha de emisión | 29-11-2026 |
| Estado | Emitido |
