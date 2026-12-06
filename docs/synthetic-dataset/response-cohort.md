# Cohorte sintética con respuesta declarada (#411)

> **Datos sintéticos.** Los AGCC de esta cohorte siguen una regla inventada para demostrar la
> plataforma. Una predicción hecha con ella describe al modelo entrenado con esa regla, no un
> efecto biológico de la dieta, el aditivo o la edad.

## Para qué existe

En la cohorte de DS-01 (`build_synthetic_cohort`) todos los animales comen la misma dieta, reciben
la misma dosis de aditivo y tienen la misma edad, y los AGCC no dependen de esas entradas
([`final-scope.md`](../process/final-scope.md) §5). Un modelo entrenado con ella no puede mostrar
cómo cambia la predicción al cambiar un input: casi todo cambio cae fuera de soporte
(«no estimable») y, dentro de él, la predicción casi no se mueve.

Esta cohorte da a la plataforma algo que mostrar: entradas que varían entre animales y una salida
que depende de ellas de una forma **conocida**, para comprobar que el modelo la recupera.

## Cómo se construye

`nutrigraphdt.data.synthetic.response.build_response_cohort(n, first_seed)` parte de
`build_synthetic_cohort` (mismo esquema, microbioma, aristas, sexo y peso) y a cada animal le
asigna:

1. **Entradas** uniformes en su rango, con semilla propia del animal (`sample_inputs`):

   | Variable | Rango | Unidad |
   |---|---|---|
   | `diet.composition.crude_protein` | 180 a 260 | g/kg |
   | `diet.composition.crude_fiber` | 25 a 65 | g/kg |
   | `diet.composition.crude_fat` | 35 a 70 | g/kg |
   | `diet.composition.metabolizable_energy` | 11,5 a 13,5 | MJ/kg |
   | `diet.composition.calcium` | 8 a 11 | g/kg |
   | `diet.composition.total_phosphorus` | 5,5 a 7,5 | g/kg |
   | `additive.dose` (probiótico) | 0 a 2·10⁹ | UFC/kg |
   | `host.covariates.age_days` | 21 a 49 | d |

   Los rangos rodean los valores del catálogo de dietas de DS-01 y la dosis del probiótico
   (10⁹ UFC/kg).

2. **AGCC** de la regla `scfa_response`. Cada entrada se estandariza a `u ∈ [-1, 1]` sobre su
   rango (0 en el centro). Con acetato como referencia:

   - `ln T = ln 80 + Σ βᵀ·u + ε`
   - `ln(propionato/acetato) = ln(0,24/0,60) + Σ βᴾ·u + ε`
   - `ln(butirato/acetato) = ln(0,16/0,60) + Σ βᴮ·u + ε`

   con `ε ~ N(0; 0,04)` independiente en cada línea. Con todo en el centro, el total es 80 mmol/kg
   y la composición 60 / 24 / 16 %. Lactato y succinato no cambian.

   | Entrada | βᵀ (total) | βᴾ (propionato) | βᴮ (butirato) |
   |---|---:|---:|---:|
   | Fibra bruta | +0,30 | −0,10 | +0,45 |
   | Proteína bruta | −0,12 | +0,30 | 0 |
   | Energía metabolizable | +0,15 | 0 | 0 |
   | Dosis del probiótico | +0,12 | 0 | +0,30 |
   | Edad | +0,20 | −0,15 | 0 |
   | Grasa, calcio, fósforo | 0 | 0 | 0 |

**Los coeficientes no son valores científicos.** Son una convención sintética, como el +25 % de
proteína de DS-05. La dirección se eligió para que sea fácil de leer en una demostración (más
fibra, más butirato), no a partir de bibliografía; la magnitud, para que el efecto se distinga
del ruido con 120 animales. Grasa, calcio y fósforo varían sin efecto, para ver que el modelo
aprende a ignorarlos. **Pregunta abierta para Investigación:** si se quiere ajustar la dirección o
la magnitud de algún efecto con bibliografía, se cambia `RESPONSE_EFFECTS` y se vuelve a entrenar.

## Corrida congelada

`tests/fixtures/api/frozen_runs/synthetic_response/` (`DEMO_RUNS["synthetic_response"]`):
`homo_sage`, `with_inferred`, semilla 0, fold 0, 120 animales (semillas 1 a 120; train 80, val
interno 20, test los 20 últimos), `configs/training/api_response.json`. Se regenera con
`python scripts/build_response_run.py`.

En el test (animales que el modelo no vio):

| Métrica | R² |
|---|---:|
| Fracciones (promedio de los tres AGCC) | 0,92 |
| `ln T` | 0,92 |
| Concentraciones reconstruidas (promedio) | 0,88 |

Con el motor, mover cada entrada de un extremo al otro de su rango sobre un animal de test cambia
la predicción en la dirección de la tabla, y las entradas sin efecto casi no la mueven
(`tests/integration/test_response_run.py`). Las predicciones dentro de los rangos son
«estimables».

## Límites

- La regla es lineal en escala logarítmica y sin interacciones: el modelo no puede mostrar
  efectos que la regla no tiene.
- El microbioma no responde a la dieta: los taxones y funciones son los de DS-01. La respuesta
  pasa de la dieta a los AGCC sin cambiar el microbioma.
- El intervalo de la corrida no está calibrado para esta cohorte (la calibración de #391 es la de
  la cohorte de DS-01); el motor lo dice en su nota.
