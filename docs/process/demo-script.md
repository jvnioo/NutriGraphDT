# Guion de la demostración: página Gemelo (#412)

Recorrido de unos 7 minutos por la plataforma, con las cifras que deben aparecer. Reemplaza al
[guion preliminar](demo-script-preliminary.md) (A123), que recorría las páginas anteriores.
`tests/e2e/test_demo_script.py` lo recorre paso a paso. El ensayo cronometrado queda en A139
(#382).

> **Datos sintéticos.** Todo lo que muestra la plataforma es lo que aprendió el modelo de una
> regla sintética declarada ([`response-cohort.md`](../synthetic-dataset/response-cohort.md)).
> Decirlo al empezar y cada vez que una cifra suene a resultado biológico.

## Antes de empezar

- App publicada: <https://nutrigraphdt-ggfqsfttkb5bdxfmxrp2g5.streamlit.app/>. **Abrirla con
  tiempo**: si se durmió, tarda cerca de un minuto en volver. En local:
  `streamlit run scripts/demo_app.py`.
- Pulsar «Reiniciar el escenario» en la barra lateral. Animal base: **Animal 0101**.

## Escenarios precargados (A134-P2, #376)

Los pasos 1, 2, 5, 6 y 7 están precargados en la página Gemelo: abrir **«Escenarios precargados
del guion de la demostración»**, elegir el paso y pulsar **«Cargar escenario»**. Pone el animal
0101 y las entradas de ese paso, así que la demo puede retomarse desde cualquier punto si algo
falla. Los valores están en [`configs/demo/presets.json`](../../configs/demo/presets.json) y
`tests/e2e/test_web_app_flow.py` (E2E-14) comprueba que dan las cifras de la tabla.

## Guion

| # | Acción | Qué se ve | Qué decir |
|---|---|---|---|
| 1 | Abrir **Gemelo** | Animal 0101 sin cambios: total **61,9 mmol/kg**; acetato 59,0 %, propionato 30,0 %, butirato 11,1 %; todo «sin cambio». | Cada animal es un grafo de dieta, aditivo, microbioma, metabolitos y huésped. El 0101 es del test: el modelo no lo vio al entrenar. |
| 2 | **Fibra bruta** de 29,5 a **60** g/kg | Total **98,0** (+36,1); butirato **20,2 %** (+9,2 pp); propionato 24,2 %; «Modificadas: Fibra bruta». | El modelo predice el escenario y el basal del mismo animal; la diferencia es lo que cambia el modelo, no un efecto causal. |
| 3 | Vista **Curva de respuesta** (Fibra bruta) | El total y el butirato suben a lo largo del rango; líneas «basal» y «actual». | Es la predicción en todo el rango de entrenamiento con el resto fijo. |
| 4 | Vista **¿Qué entrada pesa más?** | Fibra (+46), edad (+26), energía y probiótico (+14), proteína (−13); fósforo, grasa y calcio casi 0. | La regla da efecto a cinco entradas y a tres no: el modelo lo recuperó desde los datos. |
| 5 | **Grasa bruta** al máximo | Total 97,7: casi igual. | Una entrada sin efecto en la regla no mueve la predicción. |
| 6 | **Dosis del probiótico** a 1,5 ×10⁹ UFC/kg | Total 104,0; butirato 22,9 %. | Dos entradas a la vez. |
| 7 | Probiótico al máximo (1,97) | **No estimable**, sin cifras, con el motivo. | Esa combinación queda fuera de lo que la corrida vio: la plataforma no inventa un número. |
| 8 | Vista **Grafo del animal**; clic en el nodo de **Dieta** | Anillo coral en dieta y aditivo; se abre el panel Dieta. | Los nodos del microbioma no se editan a mano: vienen del animal base. |
| 9 | Página **Modelo y datos** | R² de test 0,92 (fracciones y total); la regla y sus coeficientes; «Qué no se puede afirmar». | Cerrar con los límites. |

## Preguntas probables

- **¿Es un resultado biológico?** No. Los coeficientes son una convención para demostrar la
  plataforma; con datos reales el mismo flujo aprendería la relación que haya en ellos.
- **¿Por qué «no estimable»?** La composición predicha cae fuera del soporte empírico de la
  corrida (mínimo y máximo de cada fracción en el train, D-06 §7). Se informa sin cifras.
- **¿Por qué el intervalo dice «sin calibrar»?** La calibración de #391 es la de la cohorte de
  DS-01; esta corrida usa otra cohorte.
