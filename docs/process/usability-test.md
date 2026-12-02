# Guion de la prueba de usabilidad con el equipo de Investigación (A100, #325)

- **Qué se prueba:** la Web App (`streamlit run scripts/demo_app.py`) con la corrida sintética
  congelada y los escenarios de referencia de [`configs/scenarios/`](../../configs/scenarios/README.md).
- **Quiénes participan:** integrantes del equipo de Investigación, el usuario experto de la
  plataforma. Desarrollo no modera ni ayuda durante las tareas.
- **Qué sale de la sesión:** un registro por tarea (A100-P2, #327) y una Issue o una decisión por
  cada hallazgo priorizado (A100-P3, #328). Los hallazgos no se corrigen dentro de A100.

> **Datos sintéticos.** Todo lo que muestra la app es la cohorte sintética: una diferencia entre
> escenarios describe al modelo, no un efecto biológico. La prueba evalúa si la interfaz se
> entiende y se usa, no si las predicciones son correctas.

## Privacidad de los participantes

- No se registran nombres, correos, RUT ni otros datos personales. Cada participante es `P1`,
  `P2`, … en el orden de la sesión; la correspondencia con las personas no se escribe en ningún
  archivo.
- No se graba video ni audio. Si el equipo decide grabar la pantalla, se graba solo la app, se
  pide el consentimiento verbal antes y el archivo no se sube al repositorio.
- Las citas textuales se anotan sin datos que identifiquen a quien las dijo.

## Roles

| Rol | Quién | Qué hace |
|---|---|---|
| Moderador | Una persona de Investigación que no participe como usuaria, o de Desarrollo si no hay otra | Lee las consignas tal como están escritas, controla el tiempo y no ayuda. |
| Registrador | Cualquier integrante | Anota en la [plantilla de registro](#plantilla-de-registro): resultado, tiempo, dificultades y citas. |
| Participante | Integrante de Investigación | Hace las tareas en voz alta («pensar en voz alta»). |

Si una misma persona modera y registra, conviene que la sesión dure algo más.

## Preparación (antes de la sesión)

1. Instalar el entorno siguiendo la [guía de reproducibilidad](reproducibility-guide.md) y levantar
   la app:

   ```bash
   pip install -e ".[graph,baselines,demo]"
   streamlit run scripts/demo_app.py
   ```

2. Abrir `http://localhost:8501` y anotar en el registro el commit (`git rev-parse --short HEAD`),
   la fecha y el navegador.
3. Abrir una vez **Escenario**, **Grafo** y **Explicación** para que el motor y el explicador
   queden en caché (la primera carga es lenta y no debe contarse como tiempo del participante).
4. Pulsar **Reiniciar el escenario** en la barra lateral y volver a **Inicio**.
5. Repetir los pasos 3 y 4 entre participantes.

## Instrucciones al participante (leer en voz alta)

> Gracias por participar. Vamos a probar la aplicación, no a usted: si algo no se entiende, es un
> problema de la aplicación. Le voy a leer seis tareas, una por una. Mientras las hace, diga en voz
> alta lo que piensa, lo que busca y lo que espera que pase. No puedo ayudarle durante las tareas;
> si quiere abandonar una, dígalo y pasamos a la siguiente. Los datos de la aplicación son
> sintéticos. No anotamos su nombre.

## Tareas

Cada tarea empieza en la página indicada. El moderador lee la **consigna** sin agregar
explicaciones. Si el participante pregunta, el moderador responde «¿qué haría usted?» y anota la
pregunta como dificultad. Al pasar el **tiempo máximo**, la tarea se registra como «no
completada» y se continúa.

El **criterio de éxito** es lo que el registrador comprueba en pantalla o en la respuesta del
participante. Se registra:

- **Sí:** cumple el criterio sin ayuda.
- **Parcial:** cumple parte del criterio, o lo cumple después de un error del que se recupera solo.
- **No:** no lo cumple, abandona o se acaba el tiempo.

### T1 — Cargar un escenario de referencia

- **Empieza en:** Inicio, sin escenario cargado.
- **Consigna:** «Quiere ver qué predice el modelo si la dieta del animal tiene 270 g/kg de proteína
  bruta. Hay un escenario preparado para eso. Simúlelo.»
- **Criterio de éxito:** en la página **Escenario**, con el modo «Catálogo de referencia», elige
  «Proteína bruta 270 g/kg», pulsa **Simular escenario** y aparece la predicción. Además, al
  preguntarle «¿la app le advierte algo sobre este escenario?», menciona la advertencia de que el
  valor no se observó en la cohorte (extrapolación).
- **Tiempo máximo:** 3 min.
- **Observar:** si encuentra la página Escenario desde Inicio; si nota que el selector no simula
  hasta pulsar el botón.

### T2 — Cambiar una dosis

- **Empieza en:** Escenario, con el resultado de T1.
- **Consigna:** «Ahora quiere armar su propio escenario: tome el animal que propone la app y
  cambie solo la dosis del aditivo a un valor distinto del que tiene. Simúlelo.»
- **Criterio de éxito:** pasa al modo «Formulario», cambia **solo** el campo de dosis del aditivo,
  pulsa **Simular escenario**, y en **Resultados** la línea «intervención» declara `additive.dose`
  con el valor que eligió y ninguna otra variable. Cualquier estado del resultado (estimable o
  no estimable) es válido: la tarea mide el formulario, no la predicción.
- **Tiempo máximo:** 4 min.
- **Observar:** si entiende que los campos vienen prellenados con el animal base; si entiende la
  unidad de la dosis; si un valor inválido le muestra un mensaje que puede corregir.

### T3 — Interpretar un «no estimable»

- **Empieza en:** Escenario.
- **Consigna:** «Simule el escenario de control con dosis 0 del aditivo. ¿Qué le dice la app sobre
  el resultado y por qué?»
- **Criterio de éxito:** simula «Dosis del aditivo 0 (control)» desde el catálogo y explica, con
  sus palabras, que la app **no entrega un número** porque el escenario cae fuera de lo que el
  modelo vio. No es éxito si lee una cifra como si fuera la predicción del escenario.
- **Tiempo máximo:** 3 min.
- **Observar:** si busca cifras en Resultados; si el motivo que da la app le resulta claro.

### T4 — Leer el gráfico basal frente a intervenido

- **Empieza en:** Escenario. Antes de la consigna, el moderador simula «Proteína bruta 270 g/kg»
  desde el catálogo (o lo hace el participante si T1 quedó incompleta) y abre **Resultados**.
- **Consigna:** «Según el modelo, ¿qué ácido graso de cadena corta cambia más entre el basal y el
  escenario, y en qué dirección? ¿Diría que esa diferencia es mayor que la incertidumbre que
  muestra la app? ¿Qué puede concluir de esto sobre el animal real?»
- **Criterio de éxito:** las tres partes:
  1. el AGCC y la dirección que nombra coinciden con la tabla de diferencias en pantalla (el
     registrador la comprueba en el momento; el guion no fija la respuesta porque depende de la
     corrida);
  2. usa las barras de error o el intervalo para responder si la diferencia supera la
     incertidumbre;
  3. dice que la diferencia describe al modelo con datos sintéticos y no es un efecto causal.
- **Tiempo máximo:** 5 min.
- **Observar:** si lee bien el gráfico o necesita la tabla; si entiende qué es el intervalo
  «calibrado»; si nota el aviso causal.

### T5 — Explorar el grafo

- **Empieza en:** Resultados, con el escenario de T4.
- **Consigna:** «Vaya al grafo del escenario. Deje visibles solo los nodos de dieta, aditivo,
  sustrato y taxón, y muestre en la figura una relación hipotética. ¿Cómo la distingue de una
  observada?»
- **Criterio de éxito:** en **Grafo**, deja en «Tipos de nodo» solo esos cuatro tipos (los demás
  desaparecen de la figura), señala una arista aditivo → taxón (`modulates`, la relación
  hipotética del esquema) y, usando la **Leyenda de evidencia**, explica que se dibuja con un
  trazo propio y la leyenda «hipotética».
- **Tiempo máximo:** 4 min.
- **Observar:** si encuentra los filtros; si la figura se puede leer con muchos taxones; si
  entiende el aviso de cuántos taxones se muestran del total.

### T6 — Leer una explicación

- **Empieza en:** Grafo, con el escenario de T4.
- **Consigna:** «La app puede mostrar qué partes del grafo usa el modelo para predecir el total de
  AGCC. ¿Qué tipo de nodo pesa más en esa predicción? ¿Eso significa que ese tipo de nodo causa el
  resultado?»
- **Criterio de éxito:** en **Explicación**, con la salida del total (`ln T`, la opción por
  omisión), nombra el tipo de nodo con la barra más alta en «Importancia por tipo de nodo» y dice
  que la importancia es una asociación que usa el modelo, no una causa.
- **Tiempo máximo:** 4 min.
- **Observar:** si espera a que termine el cálculo; si lee las advertencias de interpretación.

## Cuestionario posterior

Al terminar las tareas, el participante responde solo y por escrito.

### Escala SUS

Se propone la escala SUS (*System Usability Scale*, Brooke, 1996) porque es breve, de uso libre y
comparable entre participantes. El equipo puede reemplazarla por otro cuestionario; si lo hace,
lo anota en el registro.

Cada afirmación se responde de 1 («totalmente en desacuerdo») a 5 («totalmente de acuerdo»):

1. Creo que me gustaría usar esta aplicación con frecuencia.
2. Encontré la aplicación innecesariamente compleja.
3. Pensé que la aplicación era fácil de usar.
4. Creo que necesitaría el apoyo de una persona técnica para usar esta aplicación.
5. Encontré que las distintas funciones de la aplicación estaban bien integradas.
6. Pensé que había demasiada inconsistencia en la aplicación.
7. Imagino que la mayoría de las personas aprendería a usar esta aplicación muy rápido.
8. Encontré la aplicación muy engorrosa de usar.
9. Me sentí con confianza al usar la aplicación.
10. Necesité aprender muchas cosas antes de poder usar la aplicación.

**Puntaje (0 a 100):** a cada ítem impar se le resta 1; a 5 se le resta cada ítem par; la suma se
multiplica por 2,5. Se informa el puntaje de cada participante y la mediana; con pocos
participantes no se calculan promedios ni se comparan con valores de referencia externos.

### Preguntas abiertas

1. ¿Qué fue lo más difícil de entender?
2. ¿Qué información esperaba encontrar y no encontró?
3. ¿Usaría esta app para preparar o discutir un escenario con otras personas del equipo? ¿Qué le
   faltaría?

## Severidad de los hallazgos

El registrador clasifica cada hallazgo al final de la sesión, con esta escala:

| Severidad | Cuándo |
|---|---|
| Crítica | Impide completar una tarea, o lleva a leer mal un resultado (por ejemplo, tomar un «no estimable» como un número o una diferencia como un efecto causal). |
| Alta | La tarea se completa con mucha dificultad, o falla en más de un participante. |
| Media | Causa demora o duda, pero el participante se recupera solo. |
| Baja | Cosmética o de preferencia; no afecta el resultado de la tarea. |

La correspondencia entre severidad y prioridad (P0 a P3 de [`workflow.md`](workflow.md)) se decide
en A100-P3 (#328) con los hallazgos a la vista.

### Hallazgo previo para verificar

- Bajo contraste del botón **Reiniciar el escenario** en la barra lateral (comentario en #325,
  observado al probar el PR #401). En la sesión se anota si algún participante tiene problemas
  para verlo o identificarlo.

## Plantilla de registro

El registro de la sesión (A100-P2) se guarda en `docs/process/usability-test-record.md` con esta
estructura. Si la sesión no puede hacerse por falta de disponibilidad de Investigación, se anota en
#327 y no se completa ningún resultado.

```markdown
# Registro de la prueba de usabilidad (A100-P2, #327)

- **Fecha:** AAAA-MM-DD
- **Versión de la app:** commit `<hash corto>` · corrida «Cohorte sintética (20 animales)»
- **Entorno:** sistema operativo, navegador
- **Participantes:** N (P1 … PN), todos de Investigación
- **Moderador / registrador:** rol de cada uno (sin nombres si no lo autorizan)
- **Cuestionario:** SUS (u otro, indicar cuál)

## Resultados por tarea

| Tarea | Participante | Éxito (sí / parcial / no) | Tiempo (min:s) | Dificultades observadas | Cita textual (anonimizada) |
|---|---|---|---|---|---|
| T1 | P1 | | | | |

## Cuestionario

| Participante | SUS (0–100) | Respuestas abiertas (resumen) |
|---|---|---|
| P1 | | |

## Hallazgos

| ID | Hallazgo | Tareas | Participantes afectados | Severidad |
|---|---|---|---|---|
| H1 | | | | |
```
