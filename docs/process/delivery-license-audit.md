# Auditoría de licencias y exclusión de datos/credenciales (A124-P3)

Esta revisión cubre las dependencias de software, la atribución de datos y la ausencia de
datos crudos, artefactos locales, configuración `.claude/` y secretos en el repositorio.

## Dependencias

Las dependencias están declaradas en `pyproject.toml`. El software base usa licencias
compatibles con un proyecto académico sin costo:

| Familia | Declaración | Licencia indicada en el proyecto |
|---|---|---|
| Pydantic | Base | Licencia MIT, pendiente de comprobación de versión instalada |
| Ruff, mypy, pytest | Desarrollo | Proyectos libres con licencias documentadas por sus distribuidores |
| PyTorch / PyG | Extra `graph` | PyTorch BSD-3-Clause; PyG MIT |
| PyYAML | Extra `graph` | MIT |
| scikit-learn / Joblib | Extra `baselines` | BSD-3-Clause |
| Matplotlib | Extra `plots` | PSF, permisiva |
| Captum | Extra `explain` | BSD-3-Clause |
| Streamlit | Extra `demo` | Apache-2.0 |
| Plotly | Extra `demo` | MIT |

Antes de redistribuir una versión empaquetada debe generarse una lista de licencias exacta
contra el entorno congelado. Esta revisión no afirma una compatibilidad de licencia que no
hayamos comprobado frente a los metadatos publicados por cada paquete.

## Datos y atribución

- El dataset sintético fue generado por el proyecto y debe mantenerse identificado como
  sintético.
- D1 HoloFood se considera fuente exploratoria y su procedencia, licencia y cautelas están
  registradas en [D1 HoloFood](../data-sources/holofood-source.md).
- Los resultados de D1 no forman parte del flujo final ni pueden usarse para inferir efectos
  nutricionales o clínicos.
- Los datasets externos deben conservar su atribución, licencia y restricciones de
  redistribución.

## Revisión registrada

Resultado ejecutado el 2026-12-01:

Comandos ejecutados:

```bash
git ls-files 'data/raw/**' 'data/interim/**' 'data/processed/**'
git ls-files 'artifacts/**' 'checkpoints/**' 'runs/**'
git ls-files '.claude/**'
git ls-files '*.pem' '*.key' '.env' '.env.*'
git grep -n -I -E '(BEGIN (RSA|EC|OPENSSH|PRIVATE) PRIVATE KEY|AKIA[0-9A-Z]{16})' -- ':!*.md' || true
git status --short --ignored
```

Resultados esperados:

- Ningún archivo versionado bajo `data/raw/`, `data/interim/` o `data/processed/`.
- Ningún archivo versionado bajo `artifacts/`, `checkpoints/`, `runs/` o `.claude/`.
- Ningún archivo PEM, clave privada o `.env` versionado.
- Sin coincidencias de claves privadas o patrones AWS conocidos.
- Los artefactos locales generados aparecen como ignorados, no como modificados.

El SHA-256 del fixture sintético utilizado por la model card fue:

```text
5765323c7724b98027ff69b90f23e92bfda193a05b2b0f80a5db97403615ccf4
```

Además, [README](../../README.md) registra que el repositorio todavía no tiene licencia de
software asignada. Esta decisión debe tratarse como una pregunta abierta del equipo y no como
una licencia implícita.
