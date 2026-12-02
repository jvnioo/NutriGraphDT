"""Prueba de humo del flujo completo (A136-P2, #380).

`run_smoke` comprueba en pocos segundos que las piezas de la entrega funcionan juntas, con la
cohorte **sintética**:

1. **Datos.** Genera la cohorte (`build_synthetic_cohort`) y la valida con `validate_graph`: no
   debe haber hallazgos `ERROR`.
2. **Modelo.** Entrena una corrida corta de `homo_sage` (`configs/training/smoke.json`, pocas
   épocas) con `train_fixture_run`, en un directorio de trabajo.
3. **Simulación.** Corre un escenario de referencia del catálogo (`crude-protein-270`) contra la
   corrida nueva con `compare_scenario` y contrasta el estado con el esperado.
4. **App.** Abre la Web App: levanta `streamlit run scripts/demo_app.py` sin navegador y espera a
   que responda `/_stcore/health`, y ejecuta el script de la app con `AppTest` (página de
   inicio) sin excepciones.

No reemplaza la suite E2E (A105, `pytest -m e2e`) ni la validación de entrega
(`scripts/run_delivery.py`): la corrida corta no se compara con las congeladas, solo se comprueba
que el flujo corre de punta a punta.

**Datos sintéticos.** Los targets no dependen de la dieta ni del aditivo (DS-01): una diferencia
entre escenarios describe al modelo, no un efecto biológico.
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from nutrigraphdt.delivery import REPO_ROOT, environment

SMOKE_REPORT_VERSION: Final[str] = "1.0.0"
SMOKE_TRAINING_CONFIG: Final[Path] = REPO_ROOT / "configs" / "training" / "smoke.json"
MODEL_CONFIG: Final[Path] = REPO_ROOT / "configs" / "models" / "homo_sage.yaml"
SCENARIOS_DIR: Final[Path] = REPO_ROOT / "configs" / "scenarios"
APP_SCRIPT: Final[Path] = REPO_ROOT / "scripts" / "demo_app.py"
N_ANIMALS: Final[int] = 20
FIRST_SEED: Final[int] = 1
TEST_ANIMALS: Final[int] = 4
REFERENCE_SCENARIO: Final[str] = "crude-protein-270"
SYNTHETIC_NOTE: Final[str] = (
    "Datos sintéticos: los targets no dependen de la dieta ni del aditivo (DS-01). Una "
    "diferencia entre escenarios describe al modelo, no un efecto causal."
)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port: int = sock.getsockname()[1]
        return port


def _get(url: str) -> tuple[int, str]:
    with urllib.request.urlopen(url, timeout=5) as response:  # noqa: S310 (localhost)
        status: int = response.status
        return status, response.read().decode("utf-8", errors="replace")


def check_app_server(timeout: float = 90.0) -> dict[str, Any]:
    """Levanta la Web App con `streamlit run` sin navegador y espera a que responda.

    Devuelve el puerto, el estado de `/_stcore/health`, si `/` sirve la página y los segundos
    hasta que respondió. El proceso se detiene al terminar.
    """
    port = _free_port()
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(APP_SCRIPT),
        "--server.headless=true",
        f"--server.port={port}",
        "--server.address=127.0.0.1",
        "--browser.gatherUsageStats=false",
    ]
    start = time.perf_counter()
    process = subprocess.Popen(  # noqa: S603 (comando fijo)
        command, cwd=REPO_ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    health = ""
    page_ok = False
    try:
        while time.perf_counter() - start < timeout:
            if process.poll() is not None:
                break
            try:
                _, health = _get(f"http://127.0.0.1:{port}/_stcore/health")
                _, page = _get(f"http://127.0.0.1:{port}/")
                page_ok = "<html" in page.lower()
                break
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                time.sleep(0.5)
    finally:
        process.terminate()
        try:
            output, _ = process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            output, _ = process.communicate()
    return {
        "command": "streamlit run scripts/demo_app.py --server.headless=true",
        "port": port,
        "health": health.strip(),
        "page_served": page_ok,
        "seconds": round(time.perf_counter() - start, 2),
        "ok": health.strip() == "ok" and page_ok,
        "log_tail": output.strip().splitlines()[-5:] if output else [],
    }


def check_app_script(timeout: float = 300.0) -> dict[str, Any]:
    """Ejecuta `scripts/demo_app.py` con `AppTest` (página de inicio) y busca excepciones."""
    from streamlit.testing.v1 import AppTest

    start = time.perf_counter()
    app = AppTest.from_file(str(APP_SCRIPT), default_timeout=timeout)
    app.run()
    exceptions = [str(e.value) for e in app.exception]
    text = " ".join(str(m.value) for m in app.markdown)
    return {
        "exceptions": exceptions,
        "synthetic_label": "sintétic" in text.lower(),
        "seconds": round(time.perf_counter() - start, 2),
        "ok": not exceptions,
    }


def run_smoke(
    *,
    work_dir: str | Path,
    with_server: bool = True,
    log: Callable[[str], None] = print,
) -> dict[str, Any]:
    """Ejecuta la prueba de humo y devuelve su registro (ver el docstring del módulo)."""
    from nutrigraphdt.api.engine import ScenarioEngine, synthetic_cohort_base
    from nutrigraphdt.api.fixtures import train_fixture_run
    from nutrigraphdt.graph.validation.pipeline import validate_graph
    from nutrigraphdt.models.baselines import build_synthetic_cohort
    from nutrigraphdt.simulation import compare_scenario, scenario_by_id

    work = Path(work_dir)
    steps: dict[str, dict[str, Any]] = {}

    log("1/4 datos: cohorte sintética y validación")
    start = time.perf_counter()
    dataset = build_synthetic_cohort(N_ANIMALS, first_seed=FIRST_SEED)
    severities = Counter(f.severity.name for f in validate_graph(dataset).findings)
    steps["datos"] = {
        "n_animals": len(dataset.instances),
        "nodes": len(dataset.nodes),
        "edges": len(dataset.edges),
        "findings": dict(severities),
        "seconds": round(time.perf_counter() - start, 2),
        "ok": len(dataset.instances) == N_ANIMALS and severities.get("ERROR", 0) == 0,
    }

    log("2/4 modelo: corrida corta de homo_sage")
    start = time.perf_counter()
    base = synthetic_cohort_base(N_ANIMALS, first_seed=FIRST_SEED)
    ids = base.sample_ids
    run_dir = train_fixture_run(
        base,
        test_ids=ids[-TEST_ANIMALS:],
        pens={s: s for s in ids},
        diets={s: "synthetic" for s in ids},
        days={s: "synthetic" for s in ids},
        output_dir=work / "run",
        training_config=SMOKE_TRAINING_CONFIG,
        model_config=MODEL_CONFIG,
    )
    info = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    steps["modelo"] = {
        "training_config": SMOKE_TRAINING_CONFIG.relative_to(REPO_ROOT).as_posix(),
        "run_id": info["run_id"],
        "n_animals": {k: len(v) for k, v in info["sample_ids"].items()},
        "checkpoint": (run_dir / "checkpoint.pt").is_file(),
        "seconds": round(time.perf_counter() - start, 2),
        "ok": (run_dir / "predictions.csv").is_file(),
    }

    log(f"3/4 simulación: {REFERENCE_SCENARIO}")
    start = time.perf_counter()
    scenario = scenario_by_id(REFERENCE_SCENARIO, SCENARIOS_DIR)
    comparison = compare_scenario(ScenarioEngine(run_dir, base), scenario.request())
    steps["simulación"] = {
        "scenario": scenario.id,
        "expected": scenario.expected_status,
        "status": comparison.status,
        "is_synthetic": comparison.is_synthetic,
        "differences": len(comparison.differences),
        "seconds": round(time.perf_counter() - start, 2),
        "ok": comparison.status == scenario.expected_status and comparison.is_synthetic,
    }

    log("4/4 app: abrir la Web App")
    app: dict[str, Any] = {"script": check_app_script()}
    if with_server:
        app["server"] = check_app_server()
    app["ok"] = all(part["ok"] for part in app.values() if isinstance(part, dict))
    steps["app"] = app

    return {
        "format_version": SMOKE_REPORT_VERSION,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "command": "python scripts/smoke_test.py",
        "environment": environment(),
        "steps": steps,
        "passed": all(step["ok"] for step in steps.values()),
        "note": SYNTHETIC_NOTE,
    }


def _counts(values: dict[str, int]) -> str:
    return ", ".join(f"{k} {v}" for k, v in values.items()) or "ninguno"


def _mark(ok: bool) -> str:
    return "pasa" if ok else "**falla**"


def render_smoke_report(record: dict[str, Any]) -> str:
    """Reporte en Markdown del registro de `run_smoke`."""
    steps = record["steps"]
    data, model, sim, app = steps["datos"], steps["modelo"], steps["simulación"], steps["app"]
    env = record["environment"]
    lines = [
        "# Prueba de humo del flujo completo (A136-P2, #380)",
        "",
        f"> **{record['note']}**",
        "",
        f"- **Comando:** `{record['command']}`",
        f"- **Fecha:** {record['created_at']}",
        "- **Entorno:** "
        + ", ".join(f"{k} {v}" for k, v in env.items() if k != "platform")
        + f" ({env.get('platform', '?')})",
        f"- **Resultado:** {'pasa' if record['passed'] else '**falla**'}",
        "",
        "| Paso | Qué se comprobó | Resultado | Segundos |",
        "|---|---|---|---|",
        f"| Datos | Cohorte de {data['n_animals']} animales ({data['nodes']} nodos, "
        f"{data['edges']} aristas); hallazgos: {_counts(data['findings'])} | "
        f"{_mark(data['ok'])} | {data['seconds']} |",
        f"| Modelo | Corrida corta `{model['run_id']}` con `{model['training_config']}`; "
        f"animales: {_counts(model['n_animals'])} | {_mark(model['ok'])} | {model['seconds']} |",
        f"| Simulación | `{sim['scenario']}`: estado `{sim['status']}` (esperado "
        f"`{sim['expected']}`), {sim['differences']} diferencias, sintético = "
        f"{sim['is_synthetic']} | {_mark(sim['ok'])} | {sim['seconds']} |",
        f"| App (script) | `AppTest` de `scripts/demo_app.py`: excepciones "
        f"{len(app['script']['exceptions'])}, rótulo sintético = "
        f"{app['script']['synthetic_label']} | {_mark(app['script']['ok'])} | "
        f"{app['script']['seconds']} |",
    ]
    if "server" in app:
        server = app["server"]
        lines.append(
            f"| App (servidor) | `{server['command']}`: `/_stcore/health` = "
            f"`{server['health'] or 'sin respuesta'}`, `/` sirve la página = "
            f"{server['page_served']} | {_mark(server['ok'])} | {server['seconds']} |"
        )
    lines += [
        "",
        "La corrida corta no se compara con las corridas congeladas: eso lo hace "
        "`python scripts/run_delivery.py` ([delivery.md](../../docs/process/delivery.md)). El "
        "recorrido completo de la app es la suite E2E (`pytest -m e2e`).",
        "",
    ]
    return "\n".join(lines)


def write_smoke_report(record: dict[str, Any], output: str | Path) -> None:
    """Escribe `results.json` y `report.md` en `output`."""
    target = Path(output)
    target.mkdir(parents=True, exist_ok=True)
    (target / "results.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (target / "report.md").write_text(render_smoke_report(record), encoding="utf-8")


__all__ = [
    "REFERENCE_SCENARIO",
    "SMOKE_TRAINING_CONFIG",
    "check_app_script",
    "check_app_server",
    "render_smoke_report",
    "run_smoke",
    "write_smoke_report",
]
