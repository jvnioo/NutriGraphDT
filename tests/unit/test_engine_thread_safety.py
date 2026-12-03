"""El motor compartido entre sesiones de la Web App da la misma predicción en paralelo (#412).

En Streamlit Cloud el `ScenarioEngine` se comparte entre sesiones (`st.cache_resource`). Sin
serializar, el MC-dropout de una sesión podía dejar el dropout activo durante la predicción
puntual de otra, y el animal sin cambios aparecía distinto de su basal.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")

from nutrigraphdt.api import DEMO_RUNS  # noqa: E402
from nutrigraphdt.demo.twin import build_request  # noqa: E402

BASE = "synthetic:sample:0101"


def test_parallel_predictions_match_the_serial_one() -> None:
    engine = DEMO_RUNS["synthetic_response"].engine()
    request = build_request(BASE, {}, {})
    expected = engine.predict(request).log_total

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(
            pool.map(lambda i: engine.predict(request, with_interval=i % 2 == 0), range(24))
        )

    assert {r.log_total for r in results} == {expected}
    assert all(not m.training for m in engine.loaded.model.modules())
