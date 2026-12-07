# Decisión: cota del total de AGCC para revisar las salidas del simulador (#431)

**Emite:** Investigación. **Estado:** pendiente de emisión (versión 1.0).
**Responde a:** la pregunta de [#431](https://github.com/jvnioo/NutriGraphDT/issues/431), surgida en
la revisión de coherencia de A84 (#418,
[`reports/scenarios/coherence.md`](../../reports/scenarios/coherence.md)).
**Base:** [D-06](<D-06 — Restricciones bioquímicas para D1.md>) §1 y §5,
[cohorte con respuesta](../synthetic-dataset/response-cohort.md) y
[congelamiento de código](../process/code-freeze.md).

**Respuesta corta.** **No se fija una cota del total de AGCC** (acetato + propionato + butirato,
mmol/kg de digesta fresca de ciego). La literatura revisada da medias de grupo, no un rango ni una
cota aplicable a una predicción. El hallazgo «sin fuente» de A84 se mantiene, pero ya no es una
pregunta abierta: es esta decisión. Desarrollo no tiene que agregar ninguna restricción ni repetir
la revisión de A84.

## 1. Qué hay en la literatura revisada

Las fuentes independientes de D-06 (Tabla 6) permiten calcular el total de tres medias de grupo.
Son **cálculo nuestro**: la suma de los tres AGCC publicados.

| Fuente | Día | Total (acetato + propionato + butirato) | Limitación |
|---|---|---|---|
| van der Wielen et al. (2000) | ≥ 15 | ≈ 102 µmol/g | Meseta leída en el texto; no declara si la base es húmeda o seca. |
| Mátis et al. (2022), control | 10 | 87,4 µmol/g | Unidad inconsistente en el artículo (µmol/g en la Tabla 5, nmol/g en los métodos); un corral por grupo. |
| Mátis et al. (2022), control | 21 | 73,5 µmol/g | Ídem. |
| Bautil et al. (2021) | 36 | No calculable | Solo publica porcentajes del total. |

## 2. Por qué no se fija una cota

- **No hay una cota con fuente.** Ninguna de las fuentes publica un rango por animal ni un límite.
  El mínimo y el máximo de tres medias de grupo describen esas medias, no la variación entre
  animales, así que usarlos como límite sería inventar un valor (regla de los
  [`AGENTS.md`](../../AGENTS.md)).
- **Las medias no son comparables entre sí.** El total depende de la edad, la dieta, el momento del
  muestreo, la base (digesta fresca o seca) y el método analítico. Una fuente no declara la base y
  otra tiene la unidad inconsistente.
- **En datos sintéticos la cota revisaría el generador, no la biología.** El total de la cohorte de
  entrega sale de un parámetro declarado: `ln T = ln 80 + Σ βᵀ·u + ε`, con un total de 80 mmol/kg
  cuando todas las entradas están en el centro ([`response-cohort.md`](../synthetic-dataset/response-cohort.md)).
  Comprobar las predicciones contra una cota mediría cuánto se aleja el modelo de ese parámetro, no
  si la cifra es plausible en un ave.
- **No hay a qué asociar la restricción.** El contrato de restricciones solo recibe fracciones
  (D-06 §3.5), y las restricciones en concentración quedaron fuera de alcance (D-06 §1). Agregarla
  cambiaría `src/` después de `v0.1.0`, y no es una corrección P0
  ([`code-freeze.md`](../process/code-freeze.md)).

Como **contexto, no como control**: el total predicho en los escenarios de la plataforma (47 a
142 mmol/kg) está en el mismo orden de magnitud que las medias de la tabla. No se presenta como
evidencia de plausibilidad.

## 3. Qué haría falta para fijarla

Una fuente con valores por animal, o un rango de referencia publicado, del total de AGCC en digesta
fresca de ciego de broiler, con edad y dieta declaradas. Con ella, la cota sería una restricción
versionada en concentraciones (una D-06 v2), lo que también exige que el contrato de restricciones
reciba el total.

## 4. Para Desarrollo

- **Nada que cambiar en el código ni en la revisión de A84.** El estado «sin fuente» del total
  sigue siendo correcto.
- Los documentos que citaban #431 como pregunta abierta citan ahora esta decisión. El texto del
  reporte generado (`scripts/check_scenario_coherence.py`, constante `TOTAL_QUESTION_ISSUE`) puede
  apuntar a este documento después de la entrega, porque cambiar `scripts/` está congelado.

## Emisión y control de versiones

| Versión | Fecha | Cambios | Responsable |
|---|---|---|---|
| 1.0 | 07-12-2026 | Decisión de no fijar una cota del total de AGCC (#431). | Vicente Fuentes Rodríguez (pendiente de emisión) |

## Referencias

Las de [D-06](<D-06 — Restricciones bioquímicas para D1.md>), sección Referencias: Bautil et al.
(2021), Mátis et al. (2022) y van der Wielen et al. (2000).
