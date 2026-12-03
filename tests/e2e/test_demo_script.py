"""Recorrido del guion de la demostración (#412), paso a paso con `AppTest`.

Cada bloque corresponde a un paso de `docs/process/demo-script.md` y comprueba las cifras que la
persona que presenta debería ver. Sin red ni navegador. Requiere los extras `graph`, `baselines`
y `demo`.
"""

from __future__ import annotations

import pytest

pytest.importorskip("torch")
pytest.importorskip("torch_geometric")
pytest.importorskip("sklearn")
pytest.importorskip("streamlit")
pytest.importorskip("plotly")

from streamlit.testing.v1 import AppTest  # noqa: E402

from nutrigraphdt.demo import layout  # noqa: E402
from nutrigraphdt.demo.pages import twin as page  # noqa: E402

pytestmark = pytest.mark.e2e
TIMEOUT = 300
FIBER = "ng_tw_diet_composition_crude_fiber"
FAT = "ng_tw_diet_composition_crude_fat"
DOSE = "ng_tw_additive_dose"


def _app() -> None:
    import streamlit as st

    from nutrigraphdt.demo import app, layout

    specs = {spec.url_path: spec for spec in app.PAGES}
    layout.sidebar()
    app.framed(specs[st.session_state.get("_demo_page", "gemelo")].render)()


def _text(at: AppTest) -> str:
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption]
    parts += [w.value for w in (*at.info, *at.success, *at.warning, *at.error)]
    return "\n".join(parts)


def _ok(at: AppTest) -> str:
    assert not at.exception, [str(e.value) for e in at.exception]
    text = _text(at)
    assert layout.SYNTHETIC_LABEL in text
    return text


def _metrics(at: AppTest) -> dict[str, str]:
    return {m.label: m.value for m in at.metric}


def test_demo_script_runs_step_by_step() -> None:
    at = AppTest.from_function(_app, default_timeout=TIMEOUT)
    at.run()
    at.button(key="reset_state").click().run()

    # 1. Gemelo: Animal 0101 sin cambios.
    _ok(at)
    assert at.selectbox(key=page.ANIMAL_KEY).value == "synthetic:sample:0101"
    assert _metrics(at) == {
        "AGCC totales (mmol/kg)": "61.9",
        "Acetato": "59.0%",
        "Propionato": "30.0%",
        "Butirato": "11.1%",
    }

    # 2. Fibra bruta a 60 g/kg.
    at.slider(key=FIBER).set_value(60.0).run()
    assert "Modificadas: Fibra bruta" in _ok(at)
    assert _metrics(at)["AGCC totales (mmol/kg)"] == "98.0"
    assert _metrics(at)["Butirato"] == "20.2%"

    # 3. Curva de respuesta.
    at.session_state[page.VIEW_KEY] = page.VIEWS[1]
    at.run()
    assert "a lo largo del rango de entrenamiento" in _ok(at)

    # 4. ¿Qué entrada pesa más?
    at.session_state[page.VIEW_KEY] = page.VIEWS[2]
    at.run()
    assert "la entrada que más mueve el total es **Fibra bruta**" in _ok(at)

    # 5. Grasa al máximo: casi igual.
    at.slider(key=FAT).set_value(at.slider(key=FAT).max).run()
    _ok(at)
    assert abs(float(_metrics(at)["AGCC totales (mmol/kg)"]) - 98.0) < 1.0

    # 6. Probiótico a 1,5 ×10⁹ UFC/kg.
    at.slider(key=DOSE).set_value(1.5).run()
    _ok(at)
    assert float(_metrics(at)["AGCC totales (mmol/kg)"]) > 100.0

    # 7. Probiótico al máximo: no estimable, sin cifras.
    at.slider(key=DOSE).set_value(at.slider(key=DOSE).max).run()
    _ok(at)
    assert at.warning and "No estimable" in at.warning[0].value
    assert not at.metric

    # 8. Grafo del animal.
    at.session_state[page.VIEW_KEY] = page.VIEWS[0]
    at.run()
    assert "anillo coral" in _ok(at)

    # 9. Modelo y datos.
    at.session_state["_demo_page"] = "modelo"
    at.run()
    assert "Qué no se puede afirmar" in [s.value for s in at.subheader]
    _ok(at)
