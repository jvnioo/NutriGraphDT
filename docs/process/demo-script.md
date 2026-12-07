# Guion de la demostración: página Gemelo (#412)

Recorrido de unos 7 minutos por la plataforma, con las cifras que deben aparecer. Reemplaza al
[guion preliminar](demo-script-preliminary.md) (A123), que recorría las páginas anteriores.
`tests/e2e/test_demo_script.py` lo recorre paso a paso. Tiempos y escenarios del guion: A134-P2
(#376). El ensayo cronometrado es A139 (#382); el ambiente y el plan de contingencia, en
[`demo-environment.md`](demo-environment.md).

> **Datos sintéticos.** Todo lo que muestra la plataforma es lo que aprendió el modelo de una
> regla sintética declarada ([`response-cohort.md`](../synthetic-dataset/response-cohort.md)).
> Decirlo al empezar y cada vez que una cifra suene a resultado biológico.

## Antes de empezar

- **Plan principal: la app local** en el equipo de presentación, instalada desde `v0.1.0` y
  probada sin red ([`demo-environment.md`](demo-environment.md), con su lista previa):
  `streamlit run scripts/demo_app.py`.
- Respaldo: app publicada <https://nutrigraphdt-ggfqsfttkb5bdxfmxrp2g5.streamlit.app/>. **Abrirla
  con tiempo**: si se durmió, tarda cerca de un minuto en volver. Si nada abre, video y capturas
  (plan de contingencia).
- Pulsar «Reiniciar el escenario» en la barra lateral. Animal base: **Animal 0101**.

## Guion

| # | Tiempo | Acción | Qué se ve | Qué decir |
|---|---|---|---|---|
| 1 | 0:00–1:00 | Abrir **Gemelo** | Animal 0101 sin cambios: total **61,9 mmol/kg**; acetato 59,0 %, propionato 30,0 %, butirato 11,1 %; todo «sin cambio». | Cada animal es un grafo de dieta, aditivo, microbioma, metabolitos y huésped. El 0101 es del test: el modelo no lo vio al entrenar. |
| 2 | 1:00–2:00 | **Fibra bruta** de 29,5 a **60** g/kg | Total **98,0** (+36,1); butirato **20,2 %** (+9,2 pp); propionato 24,2 %; «Modificadas: Fibra bruta». | El modelo predice el escenario y el basal del mismo animal; la diferencia es lo que cambia el modelo, no un efecto causal. |
| 3 | 2:00–2:45 | Vista **Curva de respuesta** (Fibra bruta) | El total y el butirato suben a lo largo del rango; líneas «basal» y «actual». | Es la predicción en todo el rango de entrenamiento con el resto fijo. |
| 4 | 2:45–3:45 | Vista **¿Qué entrada pesa más?** | Fibra (+46), edad (+26), energía y probiótico (+14), proteína (−13); fósforo, grasa y calcio casi 0. | La regla da efecto a cinco entradas y a tres no: el modelo lo recuperó desde los datos. |
| 5 | 3:45–4:15 | **Grasa bruta** al máximo | Total 97,7: casi igual. | Una entrada sin efecto en la regla no mueve la predicción. |
| 6 | 4:15–4:45 | **Dosis del probiótico** a 1,5 ×10⁹ UFC/kg | Total 104,0; butirato 22,9 %. | Dos entradas a la vez. |
| 7 | 4:45–5:30 | Probiótico al máximo (1,97) | **No estimable**, sin cifras, con el motivo. | Esa combinación queda fuera de lo que la corrida vio: la plataforma no inventa un número. |
| 8 | 5:30–6:15 | Vista **Grafo del animal**; clic en el nodo de **Dieta** | Anillo coral en dieta y aditivo; se abre el panel Dieta. | Los nodos del microbioma no se editan a mano: vienen del animal base. |
| 9 | 6:15–7:00 | Página **Modelo y datos** | R² de test 0,92 (fracciones y total); la regla y sus coeficientes; «Qué no se puede afirmar». | Cerrar con los límites. |

Los tiempos suman 7 minutos de habla. La app tarda de 2 a 8 s en cada paso y unos 13 s en la
primera carga (medido sin red, [`demo-environment.md`](demo-environment.md) §2): abrirla y hacer
el paso 1 antes de empezar. El ensayo cronometrado (A139, #382) ajusta estos tiempos.

## Escenarios del guion

Cada escenario parte del **Animal 0101** recién reiniciado y se arma moviendo los controles en el
orden del guion; el valor de cada control queda a la vista en la página. Son los mismos que
recorre `tests/e2e/test_demo_script.py`, así que las cifras de arriba están comprobadas.

| Paso | Entradas que cambian respecto del animal base | Estado |
|---|---|---|
| 1 | Ninguna (basal) | estimable |
| 2–4 | Fibra bruta 60 g/kg | estimable |
| 5 | + Grasa bruta 69,6 g/kg (máximo) | estimable |
| 6 | + Dosis del probiótico 1,5 × 10⁹ UFC/kg | estimable |
| 7 | + Dosis del probiótico 1,97 × 10⁹ UFC/kg (máximo) | no estimable |

**Por qué no se usan los escenarios de `configs/scenarios/`.** Ese catálogo (A93) lo responde la
corrida `synthetic` sobre el animal `synthetic:sample:0017`, cuya dieta y aditivo no varían en el
entrenamiento. La página Gemelo usa otra corrida, `synthetic_response`, con otros animales; además,
270 g/kg de proteína queda fuera de su control (183,2 a 260 g/kg). Cargar escenarios con un botón
en la app requiere cambiar `src/`, que el congelamiento de `v0.1.0` no permite
([`code-freeze.md`](code-freeze.md)): queda como propuesta para después de la entrega.

## Preguntas probables

- **¿Es un resultado biológico?** No. Los coeficientes son una convención para demostrar la
  plataforma; con datos reales el mismo flujo aprendería la relación que haya en ellos.
- **¿Por qué «no estimable»?** La composición predicha cae fuera del soporte empírico de la
  corrida (mínimo y máximo de cada fracción en el train, D-06 §7). Se informa sin cifras.
- **¿Por qué el intervalo dice «sin calibrar»?** La calibración de #391 es la de la cohorte de
  DS-01; esta corrida usa otra cohorte.
