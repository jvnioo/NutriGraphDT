"""Entrena la corrida congelada `synthetic_response` de la plataforma (#411).

Cohorte **sintética** con respuesta declarada (`build_response_cohort`, 120 animales, semillas 1
a 120); test = los 20 últimos. Configuración: `configs/training/api_response.json`. La corrida
queda en `tests/fixtures/api/frozen_runs/synthetic_response/`. No usa red. Requiere los extras
`graph` y `baselines`. Las predicciones describen al modelo entrenado con la regla sintética de
`nutrigraphdt.data.synthetic.response`, no un efecto biológico.

Uso:
    python scripts/build_response_run.py
"""

from __future__ import annotations

import sys

from nutrigraphdt.api.demo import FROZEN_RUNS_DIR, RESPONSE_ANIMALS, RESPONSE_FIRST_SEED
from nutrigraphdt.api.engine import REPO_ROOT, response_cohort_base
from nutrigraphdt.api.fixtures import train_fixture_run

RESPONSE_TEST = 20
CONFIG = REPO_ROOT / "configs" / "training" / "api_response.json"


def main() -> int:
    base = response_cohort_base(RESPONSE_ANIMALS, first_seed=RESPONSE_FIRST_SEED)
    ids = base.sample_ids
    run = train_fixture_run(
        base,
        test_ids=ids[-RESPONSE_TEST:],
        pens={s: s for s in ids},
        diets={s: "synthetic" for s in ids},
        days={s: "synthetic" for s in ids},
        output_dir=FROZEN_RUNS_DIR / "synthetic_response",
        training_config=CONFIG,
    )
    print(f"Corrida con respuesta declarada: {run.relative_to(REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
