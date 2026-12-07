# Comparación de escenarios y criterios de resultado (A93, #308)

- **Issues:** A93-P1 (#309), A93-P2 (#310), A93-P3 (#311), A93-P4 (#312).
- **Código:** `nutrigraphdt.simulation` (`catalog.py`, `compare.py`).
- **Catálogo:** [`configs/scenarios/`](../../configs/scenarios/README.md).
- **Pruebas:** `tests/unit/test_simulation_catalog.py`, `tests/unit/test_simulation_compare.py`
  y `tests/integration/test_simulation_scenarios.py`.

> **Datos sintéticos.** Todos los escenarios derivan de la cohorte sintética
> (`build_synthetic_cohort`) y los responde la corrida sintética congelada de
> `tests/fixtures/api/frozen_runs/synthetic`. Los targets sintéticos son independientes de la
> dieta y del aditivo (DS-01): una diferencia entre un escenario y su basal **describe al
> modelo, no un efecto biológico**. Ver [alcance de la etapa final](../process/final-scope.md).

## 1. Qué se compara

Un escenario es una petición del contrato de `nutrigraphdt.api` (`ScenarioRequest`): un animal
base y las variables que cambian. Su **basal** es la misma petición sin intervención, sobre el
mismo animal.

`compare_scenario(engine, request)` predice los dos con **el mismo** `ScenarioEngine`: la corrida
se carga una vez y no se entrena nada. La comparación (`ScenarioComparison`) registra la corrida
(`ModelRef`) y el SHA-256 de su `checkpoint.pt`, y se niega a construirse si las dos respuestas
informan corridas distintas. Si basal e intervenido usaran modelos distintos, la diferencia
mezclaría el cambio del escenario con el del modelo.

## 2. Diferencia por AGCC

El modelo predice la composición de AGCC con el contrato de datos v2 (`z1`, `z2` y `ln T`); el
contrato de la API la devuelve como fracciones molares y `ln T`. La comparación informa, para
cada cantidad, el valor basal, el intervenido y la diferencia `intervenido − basal`:

| Cantidad | Unidad del valor | Unidad de la diferencia |
|---|---|---|
| `acetate`, `propionate`, `butyrate` | fracción molar (adimensional; las tres suman 1) | fracción molar (adimensional; las tres diferencias suman 0) |
| `log_total` | `ln(mmol/kg de digesta fresca)` | `ln(T_int / T_basal)` (adimensional) |

La diferencia de `ln T` es el logaritmo del cociente de los totales: `0` es el mismo total y
`ln 2 ≈ 0,69` es el doble. Se informa así porque el modelo predice `ln T`, no `T`.

## 3. «No estimable»

Una predicción fuera del soporte empírico del train de la corrida es `no_estimable` y no lleva
números (D-06 §7; `nutrigraphdt.scenarios.support`). En una comparación:

- si el basal **o** el intervenido es `no_estimable`, la comparación es `no_estimable`;
- una comparación `no_estimable` no lleva ninguna diferencia numérica (`differences` vacío) y
  declara los motivos de cada lado, con el prefijo `basal:` o `intervenido:`;
- `ScenarioComparison` lo exige al validarse, así que no se puede construir una comparación que
  informe un número cuando un lado no es estimable.

## 4. Advertencias

Toda comparación lleva `CAUSAL_WARNING` (un escenario no es un efecto causal) y
`DIFFERENCE_WARNING` (la diferencia es la de dos predicciones del mismo modelo). Si la corrida es
sintética, también `SYNTHETIC_WARNING`. Las advertencias del escenario intervenido (por ejemplo,
una entrada fuera de lo observado en el train) se conservan.

## 5. Invariancia

La regla de DS-04 llevada a la simulación: el escenario intervenido difiere de su basal **solo en
las variables declaradas**. Las pruebas recorren todo el catálogo y comparan la instancia derivada
de cada escenario con la del basal del mismo animal: los nodos, las aristas, las máscaras de
faltantes y las evidencias son iguales salvo el atributo intervenido. Una intervención nula (fijar
una variable en el valor que ya tiene el animal) da la misma predicción que el basal y una
diferencia exactamente cero.

## 6. Lo que no se define

- **Umbral de «diferencia relevante».** No se define: Investigación decidió no fijarlo, porque
  no hay fuente y con datos sintéticos no tendría significado biológico. La diferencia se informa
  con su intervalo, sin calificarla ([decisión de Investigación](../research/decision_platform_open_questions.md), sección 1).
- **Intervalo de la diferencia.** El contrato v1 no calcula intervalos predictivos (campo
  reservado para A75); la incertidumbre de la cohorte sintética es A101-P1 (#330).
- **Efecto esperado en las pruebas.** El alcance final (#296, sección 8) dejó para A93 decidir si
  se agrega al generador una ruta plantada con efecto conocido. **No se agrega**: cambiaría el
  contrato sintético DS-01 y exige una decisión de Investigación. Las pruebas verifican el flujo y
  los contratos (estado esperado, invariancia, mismo modelo, intervención nula), no un efecto.

## 7. Comprobación de las salidas (A83, #417)

`nutrigraphdt.simulation.reference_check` corre cada escenario del catálogo con la corrida
sintética congelada y contrasta su comparación con los criterios de este documento: estado
esperado (C1), mismo checkpoint (C2), sin números si no es estimable (C3), diferencias completas,
con sus unidades y coherentes (C4), intervención nula exacta (C5), advertencias (C6) y advertencia
de extrapolación solo para entradas que el train no vio (C7). Se regenera con
`python scripts/check_reference_scenarios.py`, que escribe la tabla escenario → salida → criterio
→ resultado en [`reports/scenarios/reference_check.md`](../../reports/scenarios/reference_check.md)
y sale con error si un criterio falla. `tests/integration/test_reference_check.py` exige que todos
se cumplan y que el registro versionado coincida con la ejecución.

Resultado: los seis escenarios cumplen los siete criterios; no hay discrepancias ni defectos
nuevos. Dos observaciones, que no son defectos:

- Los cambios de proteína bruta mueven las fracciones menos de 1 punto porcentual y `ln T` menos
  de 0,03. Es lo esperable: los targets sintéticos no dependen de la dieta (DS-01) y el train solo
  tiene 215 g/kg.
- Con la dosis 0 (`additive-dose-control`) el modelo predice una composición degenerada (acetato y
  propionato 0, butirato 1). El soporte la marca `no_estimable` y no se informa ningún número, como
  exige D-06 §7.

## 8. Comparación entre escenarios (A85, #419)

`nutrigraphdt.simulation.between` compara escenarios del catálogo entre sí (por ejemplo, proteína
195 frente a 270 g/kg, o dosis 0 frente a 1 × 10⁹ UFC/kg), no solo con su basal. Cada predicción
lleva su intervalo MC-dropout calibrado (#391) y su estado de soporte (#245); una comparación con
un lado `no_estimable` no lleva cifras. No se califica ninguna diferencia como relevante (§6): se
informa la diferencia puntual y si los intervalos se superponen.

Se regenera con `python scripts/compare_scenarios.py` (extras `graph`, `baselines` y `plots`):
tabla, figura y lectura en [`reports/scenarios/between.md`](../../reports/scenarios/between.md).
Prueba: `tests/integration/test_scenario_between.py`.

Resultado (2026-12-06): entre 195 y 270 g/kg las fracciones cambian menos de 1,2 puntos
porcentuales y el total un 3,6 %, con intervalos que se superponen en todo: el modelo casi no
distingue los escenarios, como se espera con un train de 215 g/kg y targets que no dependen de la
dieta. La comparación de dosis 0 es `no_estimable`.
