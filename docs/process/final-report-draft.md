# Borrador técnico del informe final (A133-P1)

**Estado:** borrador versionado para revisión técnica. Las cifras de este documento se toman
de reportes presentes en el repositorio y no sustituyen el informe académico completo.

## 1. Resumen ejecutivo

NutriGraphDT implementa un prototipo académico de gemelo nutricional digital basado en
grafos heterogéneos. El sistema cubre ingesta y contratos de datos, construcción y validación
de grafos, modelos GNN y baselines, restricciones bioquímicas, comparación de escenarios,
incertidumbre, explicabilidad, API y una interfaz experimental.

La entrega final usa una cohorte sintética reproducible. Con ella se puede demostrar el
flujo completo de punta a punta y la validez técnica de los contratos. No demuestra efectos
nutricionales, estimación de desempeño en animales ni causalidad.

## 2. Alcance de datos

D1 HoloFood reconstruye 3 de las 11 relaciones del esquema y no contiene el tramo
`dieta → sustrato → taxón` ni aristas de aditivos. Por ello no permite simular una dieta o
un aditivo a través del microbioma. La decisión y sus límites están documentados en
[Alcance de la etapa final](final-scope.md), donde se establece que plataforma, simulación,
validación y entrega usan datos sintéticos. D1 permanece como fuente de resultados
exploratorios.

El dataset sintético contiene 8 tipos de nodo y 11 relaciones. Los targets no dependen de
dieta ni aditivo: una diferencia entre escenarios es una salida del modelo, no un efecto
causal. Toda interpretación debe conservar estos límites.

## 3. Arquitectura

La arquitectura separa cinco responsabilidades principales:

```text
datos -> grafo -> modelos
                 -> restricciones
modelos + restricciones -> simulación -> explicabilidad
                                    |
                                    v
                                   API
```

- `data` y `graph`: contratos, carga, normalización, esquema, validación y representación.
- `models`: baselines, GNN, entrenamiento y métricas.
- `constraints`: restricciones bioquímicas independientes del modelo.
- `simulation`: escenarios basales/intervenidos, incertidumbre y comparación.
- `explainability`: importancia y subgrafos explicativos.
- `api` y `demo`: contratos versionados y interfaz experimental.

Las fronteras están detalladas en [Arquitectura](../architecture/architecture.md) y
[Módulos](../architecture/modules.md). El sistema no requiere una infraestructura de pago
para su línea base local.

## 4. Modelo y restricciones

La corrida de entrega usa `homo_sage` sin restricciones y con la restricción
`d06.hydrogen.propionate_bound`, con λ = 0,1. Los resultados usan 20 animales sintéticos,
12 para entrenamiento, 4 para validación interna y 4 para test.

La corrida sin restricciones y la restringida producen exactamente las mismas métricas:

| Métrica | Entrega sintética |
|---|---:|
| MAE fracciones | 6,2093 puntos porcentuales |
| R² fracciones | -0,1433 |
| MAE ln T | 0,1101 |
| MAE reconstruido | 6,5285 |
| Tasa de violación D-06 | 0 % |

Las restricciones no modifican esta corrida porque ninguna predicción viola la cota
`p_p <= 2/3`. La penalización y su gradiente son cero. Fuente:
[Reporte de entrega](../../reports/delivery/report.md), secciones 3 a 5.

## 5. Simulación y explicabilidad

Las dos corridas de entrega reproducen exactamente sus predicciones congeladas:
diferencia absoluta máxima `0,0e+00`. Los seis escenarios dan el estado esperado.
La explicación de `crude-protein-270` asigna importancia a 32 nodos.

Las explicaciones son asociaciones usadas por el modelo. No se interpretan como mecanismos
biológicos ni efectos causales. Las predicciones fuera del soporte empírico se devuelven como
«no estimable». Estas reglas están documentadas en
[Comparación de escenarios](../models/scenario-comparison.md) y
[Preguntas técnicas previsibles](technical-qa.md).

## 6. Validación

La validación completa confirma:

- 20 grafos `HeteroData`, con 8 tipos de nodo y 11 tipos de arista en la representación sintética;
- 640 nodos y 1602 aristas en la cohorte de entrega;
- reproducción exacta de las corridas congeladas;
- seis escenarios con estado esperado;
- 17 pruebas E2E aprobadas en el reporte versionado;
- ausencia de dependencias obligatorias de pago.

Fuente principal: [Validación del sistema completo](delivery.md),
[Reporte de entrega](../../reports/delivery/report.md) y
[Registro E2E](../../reports/e2e/report.md).

## 7. Limitaciones

La lista completa y trazable, con la evidencia de cada limitación y las fuentes de
incertidumbre, está en [`limitations.md`](../models/limitations.md) (A113, #422).

- Los datos sintéticos no representan animales reales ni validan efectos biológicos.
- D1 no puede validar el flujo completo de dieta o aditivo.
- El tamaño de test de la entrega es pequeño: 4 animales.
- Las métricas sintéticas no estiman capacidad predictiva en producción.
- Los intervalos MC-dropout de la corrida `synthetic` están calibrados (#391); los de
  `synthetic_response` (página Gemelo) no lo están para esa cohorte.
- La estabilidad y utilidad biológica de las explicaciones no están validadas.
- El repositorio todavía no tiene una licencia de software asignada.

## 8. Conclusión

Las conclusiones con su evidencia enlazada están en [`conclusions.md`](../models/conclusions.md)
(A114, #423); los resultados, en [`scientific-results.md`](../models/scientific-results.md) (A112).

El prototipo demuestra viabilidad técnica de integrar datos sintéticos, grafos heterogéneos,
GNN, restricciones, simulación, explicabilidad y una interfaz local. La contribución principal
es reproducibilidad y trazabilidad del pipeline. Cualquier afirmación clínica, nutricional o
causal requiere datos reales con cobertura del grafo completo y validación independiente.
