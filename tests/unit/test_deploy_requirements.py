"""Las versiones del despliegue en Community Cloud son las de la entrega (#409).

`scripts/requirements.txt` es lo que instala Streamlit Community Cloud; `requirements-lock.txt`
es el entorno verificado de la entrega (A115-P2, #345). Cada paquete del despliegue debe estar
fijado con `==` a la misma versión que el lockfile.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PIN = re.compile(r"^([A-Za-z0-9_.-]+)==(\S+)$")


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirements(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].split(";", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = PIN.match(line)
        assert match, f"{path.name}: '{line}' no está fijado con =="
        pins[_normalize(match.group(1))] = match.group(2)
    return pins


def test_deploy_requirements_match_the_delivery_lockfile() -> None:
    deploy = _requirements(ROOT / "scripts" / "requirements.txt")
    lock = _requirements(ROOT / "requirements-lock.txt")

    assert {"torch", "torch-geometric", "streamlit"} <= deploy.keys()
    mismatched = {
        name: (version, lock.get(name))
        for name, version in deploy.items()
        if lock.get(name) != version
    }
    assert not mismatched, f"(despliegue, lockfile) distintos: {mismatched}"
