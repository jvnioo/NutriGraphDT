# Manual de usuario

[`manual-de-usuario.pdf`](manual-de-usuario.pdf) es el manual de usuario de la plataforma
NutriGraphDT: cómo abrirla, reconocer la pantalla, simular un escenario en el Gemelo, leer la
predicción y resolver problemas comunes. La página **Guía de uso** de la Web App ofrece este PDF
para descargar.

| Archivo | Qué es |
|---|---|
| `manual-de-usuario.html` | Fuente del manual: 15 páginas tamaño Carta con la identidad visual del proyecto. |
| `manual-de-usuario.pdf` | El manual generado desde el HTML. |
| `img/` | Capturas de la Web App (Animal 0101 de la corrida `synthetic_response`). |

Las cifras de las capturas son las del [guion de la demostración](../process/demo-script.md)
(Animal 0101: total 61,9 mmol/kg; con fibra bruta 60 g/kg, 98,0 mmol/kg y butirato 20,2 %).

## Regenerar el PDF

1. Abra `manual-de-usuario.html` en Chrome o Edge.
2. Imprima (Ctrl + P) como **Guardar como PDF**, con tamaño **Carta**, márgenes **Ninguno** y
   **Gráficos de fondo** activado.

Las tipografías son Source Serif y Source Sans. Si el equipo no las tiene, el navegador usa
Georgia y Segoe UI o Helvetica. El PDF versionado se generó con las de Streamlit 1.67.

Si cambia la interfaz, vuelva a tomar las capturas a 1440 × 900 px con escala 2 y reemplace las de
`img/` con el mismo nombre.
