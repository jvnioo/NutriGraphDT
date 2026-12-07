"""Suite E2E de la Web App (#412): recorrido de la página Gemelo con `streamlit.testing.v1.AppTest`.

Cada prueba es un caso de `docs/process/e2e-cases.md` (`E2E-NN` en el nombre). Recorre la app
como la usaría una persona: elegir un animal, mover entradas, leer la predicción, cambiar de
vista y abrir Modelo y datos, sobre la corrida congelada `synthetic_response`. Corre sin
navegador ni red.

`AppTest.switch_page` solo cambia entre páginas de archivo y las de esta app son funciones: el
script de prueba dibuja la página elegida con el mismo marco que la app (`app.framed`) y la misma
barra lateral, y el estado de sesión es el de una sola sesión durante todo el recorrido.

Uso: `pytest -m e2e`. Requiere los extras `graph`, `baselines` y `demo`.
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
PAGE_KEY = "_e2e_page"
FIBER = "ng_tw_diet_composition_crude_fiber"
FAT = "ng_tw_diet_composition_crude_fat"


def _app() -> None:
    import streamlit as st

    from nutrigraphdt.demo import app, layout

    specs = {spec.url_path: spec for spec in app.PAGES}
    layout.sidebar()
    app.framed(specs[st.session_state.get("_e2e_page", "gemelo")].render)()


class Session:
    """Una sesión de la app: navegar, mover entradas y leer la predicción."""

    def __init__(self) -> None:
        self.at = AppTest.from_function(_app, default_timeout=TIMEOUT)
        self.at.run()
        self.check()

    def check(self) -> None:
        assert not self.at.exception, [str(e.value) for e in self.at.exception]
        assert layout.SYNTHETIC_LABEL in self.text()

    def go(self, page_path: str) -> Session:
        self.at.session_state[PAGE_KEY] = page_path
        self.at.run()
        self.check()
        return self

    def text(self) -> str:
        at = self.at
        parts = [m.value for m in at.markdown] + [c.value for c in at.caption]
        parts += [w.value for w in (*at.info, *at.success, *at.warning, *at.error)]
        return "\n".join(parts)

    def set(self, key: str, value: float) -> Session:
        self.at.slider(key=key).set_value(value).run()
        self.check()
        return self

    def view(self, name: str) -> Session:
        self.at.session_state[page.VIEW_KEY] = name
        self.at.run()
        self.check()
        return self

    def metrics(self) -> dict[str, tuple[str, str]]:
        return {m.label: (m.value, m.delta) for m in self.at.metric}

    def total(self) -> float:
        return float(self.metrics()["AGCC totales (mmol/kg)"][0])


@pytest.fixture(scope="module")
def session() -> Session:
    return Session()


def test_e2e_01_opens_on_the_basal_of_a_test_animal(session: Session) -> None:
    session.go("gemelo")
    metrics = session.metrics()
    assert set(metrics) == {"AGCC totales (mmol/kg)", "Acetato", "Propionato", "Butirato"}
    assert all(delta == "sin cambio" for _, delta in metrics.values())
    assert "Sin cambios: el escenario es el animal base (basal)." in session.text()
    assert len(session.at.slider) == 8


def test_e2e_02_more_fiber_raises_the_total_and_marks_the_input(session: Session) -> None:
    session.go("gemelo")
    basal = session.total()
    session.set(FIBER, 60.0)
    assert session.total() > basal
    assert "+" in session.metrics()["Butirato"][1]
    assert "Modificadas: Fibra bruta" in session.text()
    assert "Intervalo del 80% del total" in session.text()


def test_e2e_03_an_input_without_effect_barely_moves_the_prediction(session: Session) -> None:
    session.go("gemelo")
    before = session.total()
    low = session.at.slider(key=FAT).min
    session.set(FAT, low)
    assert abs(session.total() - before) < 0.05 * before


def test_e2e_04_reset_returns_to_the_animal_values(session: Session) -> None:
    session.go("gemelo")
    session.at.button[
        [b.label for b in session.at.button].index("Restablecer las entradas del animal")
    ].click().run()
    session.check()
    assert all(delta == "sin cambio" for _, delta in session.metrics().values())


def test_e2e_05_changing_the_animal_loads_its_inputs(session: Session) -> None:
    session.go("gemelo")
    animals = session.at.selectbox(key=page.ANIMAL_KEY).options
    first = session.at.slider(key=FIBER).value
    session.at.selectbox(key=page.ANIMAL_KEY).set_value("synthetic:sample:0102").run()
    session.check()
    assert len(animals) == 20
    assert session.at.selectbox(key=page.ANIMAL_KEY).value == "synthetic:sample:0102"
    assert session.at.slider(key=FIBER).value != first
    assert all(delta == "sin cambio" for _, delta in session.metrics().values())


def test_e2e_06_response_curve_view(session: Session) -> None:
    session.go("gemelo").view(page.VIEWS[1])
    assert session.at.selectbox(key=page.CURVE_KEY).value == "diet.composition.crude_fiber"
    assert "a lo largo del rango de entrenamiento" in session.text()


def test_e2e_07_sensitivity_view_names_the_strongest_input(session: Session) -> None:
    session.go("gemelo").view(page.VIEWS[2])
    assert "la entrada que más mueve el total es" in session.text()


def test_e2e_08_graph_view_explains_what_can_be_edited(session: Session) -> None:
    session.go("gemelo").view(page.VIEWS[0])
    assert "El anillo coral marca los nodos con una entrada modificada" in session.text()


def test_e2e_09_model_page_shows_fit_rule_and_limits(session: Session) -> None:
    session.go("modelo")
    assert len(session.at.dataframe) == 2
    subheaders = [s.value for s in session.at.subheader]
    assert "La regla sintética que el modelo aprende" in subheaders
    assert "Qué no se puede afirmar" in subheaders


def test_e2e_10_sidebar_reset_clears_the_twin(session: Session) -> None:
    session.go("gemelo").set(FIBER, 50.0)
    assert "Modificadas" in session.text()
    session.at.button(key="reset_state").click().run()
    session.check()
    assert "Sin cambios" in session.text()


# -- robustez (A129, #425) -------------------------------------------------------


def _all_sliders_to(session: Session, end: str) -> None:
    for slider in list(session.at.slider):
        key = slider.key
        assert key is not None
        session.set(key, getattr(session.at.slider(key=key), end))


def test_e2e_11_all_inputs_at_their_maximum_show_not_estimable(session: Session) -> None:
    session.go("gemelo")
    session.at.selectbox(key=page.ANIMAL_KEY).set_value("synthetic:sample:0101").run()
    session.check()
    _all_sliders_to(session, "max")
    assert "No estimable." in session.text()
    assert session.metrics() == {}


def test_e2e_12_views_survive_a_not_estimable_scenario(session: Session) -> None:
    for name in page.VIEWS:
        session.go("gemelo").view(name)
        assert "No estimable." in session.text()
    session.view(page.VIEWS[0])


def test_e2e_13_all_inputs_at_their_minimum_and_back(session: Session) -> None:
    session.go("gemelo")
    _all_sliders_to(session, "min")
    assert "AGCC totales (mmol/kg)" in session.metrics()
    session.at.button[
        [b.label for b in session.at.button].index("Restablecer las entradas del animal")
    ].click().run()
    session.check()
    assert all(delta == "sin cambio" for _, delta in session.metrics().values())


# -- escenarios precargados (A134-P2, #376) -------------------------------------------


def test_e2e_14_preloaded_scenarios_follow_the_demo_script(session: Session) -> None:
    from nutrigraphdt.demo import twin

    session.go("gemelo")
    totals = {}
    for preset in twin.load_presets():
        session.at.selectbox(key=page.PRESET_KEY).set_value(preset.id).run()
        session.at.button(key="ng_tw_preset_load").click().run()
        session.check()
        if preset.expected_status == "estimable":
            totals[preset.id] = session.total()
        else:
            assert "No estimable." in session.text()
            assert session.metrics() == {}
    assert totals["paso-1-basal"] == pytest.approx(61.9, abs=0.05)
    assert totals["paso-2-fibra"] == pytest.approx(98.0, abs=0.05)
    assert totals["paso-5-grasa"] == pytest.approx(97.7, abs=0.05)
    assert totals["paso-6-probiotico"] == pytest.approx(104.0, abs=0.05)
    session.at.selectbox(key=page.PRESET_KEY).set_value("paso-1-basal").run()
    session.at.button(key="ng_tw_preset_load").click().run()
    session.check()
