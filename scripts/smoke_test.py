"""Prueba de humo del flujo completo (A136-P2, #380).

Genera la cohorte sintética, entrena una corrida corta, simula un escenario de referencia y abre
la Web App. Escribe `results.json` y `report.md` en `--output` (por defecto `reports/smoke/`). La
corrida queda en `--work-dir` (por defecto `artifacts/smoke/`, sin versionar).

No usa red ni `data/raw/`. Requiere los extras `graph`, `baselines` y `demo`. Uso:

    python scripts/smoke_test.py
    python scripts/smoke_test.py --no-server   # sin levantar `streamlit run`

Código de salida: `0` si todos los pasos pasan; `1` si alguno falla.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from nutrigraphdt.delivery import REPO_ROOT
from nutrigraphdt.smoke import run_smoke, write_smoke_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--work-dir", type=Path, default=REPO_ROOT / "artifacts" / "smoke")
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "reports" / "smoke")
    parser.add_argument(
        "--no-server", action="store_true", help="no levantar `streamlit run` (solo AppTest)"
    )
    args = parser.parse_args(argv)
    record = run_smoke(work_dir=args.work_dir, with_server=not args.no_server)
    write_smoke_report(record, args.output)
    print(f"Reporte: {args.output / 'report.md'}")
    for name, step in record["steps"].items():
        print(f"{name}: {'pasa' if step['ok'] else 'FALLA'}")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
