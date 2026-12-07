# Ambiente de la demostración y plan de contingencia (A134, #374)

Cómo dejar la app lista en el equipo de presentación, sin depender de la red, y qué mostrar si
falla. El recorrido está en el [guion](demo-script.md). Cubre A134-P1 (#375, entorno) y A134-P3
(#377, contingencia); el guion con tiempos es A134-P2 (#376).

> **Datos sintéticos.** La demostración usa la corrida `synthetic_response` sobre la cohorte
> sintética con respuesta declarada. D1 queda fuera de la entrega ([alcance](final-scope.md)).

## 1. Instalar desde la versión etiquetada (#375)

La demostración corre la versión de entrega `v0.1.0` ([`code-freeze.md`](code-freeze.md)) con las
versiones fijadas de A115 (`requirements-lock.txt`). Python 3.13, como en la verificación de
A125 y A127.

```bash
git clone https://github.com/jvnioo/NutriGraphDT.git
cd NutriGraphDT
git switch --detach v0.1.0
python -m venv .venv
.venv\Scripts\activate            # Windows; en Linux o macOS: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pytest tests/e2e -q     # 14 pruebas, incluido el guion paso a paso
```

**Sin red el día de la presentación.** La instalación necesita red; la app no. Si el equipo de
presentación no tendrá red al instalar, prepare antes los paquetes en un equipo con el mismo
sistema operativo y la misma versión de Python:

```bash
python -m pip download -r requirements-lock.txt -d wheelhouse
# copie wheelhouse/ y el repositorio al equipo de presentación
python -m pip install --no-index --find-links wheelhouse -r requirements-lock.txt
python -m pip install -e . --no-deps
```

## 2. Abrir la app sin red

```bash
streamlit run scripts/demo_app.py
```

Abra <http://localhost:8501>. `.streamlit/config.toml` ya deja la app sin navegador automático
(`headless`) y sin estadísticas de uso (`gatherUsageStats = false`), así que no intenta salir a
internet.

### Verificación sin red (2026-12-07)

Se comprobó en un contenedor Linux sin acceso a la red: un espacio de nombres de red con solo la
interfaz de bucle local (`unshare -rn`), donde `https://pypi.org` no responde.

| Campo | Valor |
|---|---|
| Commit | `main` `c5ee290` (merge de #414, A127). Es el árbol que se etiqueta `v0.1.0`; la etiqueta aún no existe. |
| Entorno | Linux, Python 3.13.18, `requirements-lock.txt` con torch 2.15.0 de PyPI, Chrome sin interfaz |
| Arranque | `/_stcore/health` responde `ok` a los 2 s |
| Recorrido | Los 9 pasos del guion en Chrome, con las cifras del guion (61,9 → 98,0 → 97,7 → 104,0 → «No estimable») |
| Tiempo de la app | Primera carga con predicción: 13 s; cada paso: 2 a 8 s (el paso 2 incluye mover el control) |

Queda pendiente repetirlo **en el equipo de presentación** desde la etiqueta, con la lista de abajo.

## 3. Lista previa a la presentación

El día anterior:

- [ ] La etiqueta `v0.1.0` existe y el equipo tiene ese commit (`git describe --tags`).
- [ ] `python -m pytest tests/e2e -q` pasa en el equipo de presentación.
- [ ] Con el Wi-Fi apagado, `streamlit run scripts/demo_app.py` abre la app y el paso 1 del
      guion muestra 61,9 mmol/kg.
- [ ] El video y las capturas (§4) están copiados en el equipo y en un pendrive.
- [ ] La app publicada en Streamlit Community Cloud abre (respaldo, no plan principal).

Una hora antes:

- [ ] Equipo enchufado; suspensión y notificaciones desactivadas.
- [ ] App abierta en local y en el paso 1, con «Reiniciar el escenario» pulsado.
- [ ] Zoom del navegador en un nivel que se lea desde el fondo de la sala (probar con el proyector).
- [ ] Video y carpeta de capturas abiertos en otra ventana.

## 4. Plan de contingencia (#377)

Si algo falla, se pasa al siguiente nivel sin intentar arreglarlo frente al público:

| Nivel | Cuándo | Qué se muestra |
|---|---|---|
| 1 | Normal | App local en el equipo de presentación. |
| 2 | La app local no abre o se cuelga | App publicada en Streamlit Community Cloud (requiere red; puede tardar un minuto en despertar). |
| 3 | Sin red o la app publicada no responde | Video del flujo completo. |
| 4 | El video no se reproduce | Capturas de cada paso, en orden. |

### Material

Generado el 2026-12-07 desde `main` `c5ee290`, sin red (§2), recorriendo el guion en Chrome con
una ventana de 1600 × 1000. El video es el recorrido completo sin narración (61 s): se pausa en
cada paso mientras se habla. Los archivos pesados no van a Git; su ubicación final y estos
SHA-256 se registran en #377.

| Archivo | Paso del guion | SHA-256 |
|---|---|---|
| `demo-gemelo.mp4` | 1 a 9 | `6e93430667f6ac56d834969eed54a5f455112e8eb94d70c692d09cb72a66894d` |
| `01-gemelo-basal.png` | 1 | `9d499acb921ddc006467fd6decae96949fc86f6edddb3a9315e4f970f515b00e` |
| `02-fibra-60.png` | 2 | `474c483c213cd24f7111897675aa587d0cbbba9e96696633e4f034f1a9bb4be2` |
| `03-curva-respuesta.png` | 3 | `848c9ae65d9fd81c4988e8d5d3c5d5df7339cfbf7eefc7717cf3aa6dd2c8566d` |
| `04-que-entrada-pesa-mas.png` | 4 | `c15c7f3734314a8dfb863b4c0f919fdb81844fc62e2076cbdbe378d97ea19daa` |
| `05-grasa-maximo.png` | 5 | `e32e6663365bb1bd4fd43e0ace89a297b186efe76cc395272bc3662e87fd5d5e` |
| `06-probiotico-1-5.png` | 6 | `c7b31ba04d0ace3391b52a61e34893ed9684be521fbd395a742fabcbb8053a6a` |
| `07-probiotico-maximo-no-estimable.png` | 7 | `97023538b66bcccd64b1de151418909ed2293a3b61e3f2dc5a416285fefaad1b` |
| `08-grafo-del-animal.png` | 8 | `3014438c0fcfa969eeb9020ee1695cbcf7a4d4bf267716c237d6cb46d5f29f53` |
| `09-modelo-y-datos.png` | 9 | `828062d9011c18b7b5173b0f60b5a5c6b1b80aff471d1172c03eb14864c4fdda` |

Para comprobar una copia: `sha256sum <archivo>` (Linux), `shasum -a 256 <archivo>` (macOS) o
`Get-FileHash <archivo>` (PowerShell).

**Correspondencia con la etiqueta.** El material se hizo sobre `c5ee290`. Si `v0.1.0` se crea
sobre ese commit, corresponde a la versión etiquetada. Si se crea sobre otro, hay que regenerarlo
y actualizar esta tabla.
