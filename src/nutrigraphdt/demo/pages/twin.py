"""Página Gemelo (#412): entradas, predicción, grafo y respuesta del modelo en una sola vista.

Se elige un animal del test de la corrida `synthetic_response` (el modelo no lo vio), se mueven
sus entradas de dieta, aditivo y huésped, y la predicción de AGCC se recalcula y se compara con
la del mismo animal sin cambios. Al hacer clic en un nodo de dieta, aditivo o huésped del grafo se
abren sus entradas. La lógica está en `nutrigraphdt.demo.twin`; las figuras en
`nutrigraphdt.demo.twin_plots`.
"""

from __future__ import annotations

import json
import math
from typing import Any, Final

import streamlit as st

from nutrigraphdt.api.contract import ESTIMABLE
from nutrigraphdt.demo import cache, twin, twin_plots, ui
from nutrigraphdt.demo.graph_viewer import scenario_graph, viewer_view

PREFIX: Final[str] = "ng_tw_"
ANIMAL_KEY: Final[str] = "ng_tw_animal"
FOCUS_KEY: Final[str] = "ng_tw_focus"
LOADED_KEY: Final[str] = "ng_tw_loaded"
MEMO_KEY: Final[str] = "ng_tw_memo"
CURVE_KEY: Final[str] = "ng_tw_curve"
GRAPH_KEY: Final[str] = "ng_tw_graph"
DOSE_SCALE: Final[float] = 1e9
VIEW_KEY: Final[str] = "ng_tw_view"
VIEWS: Final[tuple[str, ...]] = ("Grafo del animal", "Curva de respuesta", "¿Qué entrada pesa más?")
VIEW_ICONS: Final[dict[str, str]] = {
    VIEWS[0]: ":material/hub:",
    VIEWS[1]: ":material/show_chart:",
    VIEWS[2]: ":material/bar_chart:",
}
GROUP_ICONS: Final[dict[str, str]] = {
    "diet": ":material/grass:",
    "additive": ":material/science:",
    "host": ":material/pets:",
}
STEPS: Final[tuple[tuple[str, str], ...]] = (
    ("Elija un animal", "Uno del test: el modelo no lo vio al entrenar."),
    ("Mueva sus entradas", "Dieta, aditivo o huésped, con los deslizadores o desde el grafo."),
    ("Lea la predicción", "AGCC totales y composición, frente al mismo animal sin cambios."),
)

MICROBIOME_NOTE: Final[str] = (
    "Los nodos del microbioma (sustratos, taxones, funciones) y los metabolitos no se editan a "
    "mano: el modelo los recibe del animal base. Haga clic en un nodo de dieta, aditivo o huésped "
    "para editar sus entradas."
)


def widget_key(control: twin.Control) -> str:
    return PREFIX + control.variable.replace(".", "_")


def scale(control: twin.Control) -> float:
    """Factor de la interfaz: la dosis se muestra en 10⁹ UFC/kg."""
    return DOSE_SCALE if control.variable == "additive.dose" else 1.0


def unit_label(control: twin.Control) -> str:
    return "×10⁹ UFC/kg" if scale(control) != 1.0 else control.unit


def _display(control: twin.Control, value: float) -> float:
    return round(control.clamp(value) / scale(control), max(control.decimals, 2))


def _load(controls: list[twin.Control], base: dict[str, float]) -> None:
    """Pone cada control en el valor del animal base."""
    for control in controls:
        if control.variable in base:
            st.session_state[widget_key(control)] = _display(control, base[control.variable])


def _memo(name: str, key: Any, compute: Any) -> Any:
    """Memoria de la sesión para cálculos repetidos con las mismas entradas."""
    memo: dict[str, Any] = st.session_state.setdefault(MEMO_KEY, {})
    full = name + json.dumps(key, sort_keys=True, default=str)
    if full not in memo:
        if len(memo) > 64:
            memo.clear()
        memo[full] = compute()
    return memo[full]


def _reason(reason: str) -> str:
    """Motivo de «no estimable» con el nombre del AGCC en español y la fracción en %."""
    for key, label in twin.COMPONENT_LABELS.items():
        reason = reason.replace(key, f"la fracción de {label.lower()}")
    return reason


def _short(sample_id: str) -> str:
    return "Animal " + sample_id.rsplit(":", 1)[-1]


def _inputs(controls: list[twin.Control], focus: str | None) -> dict[str, float]:
    """Controles por grupo; devuelve los valores en la unidad del contrato."""
    values: dict[str, float] = {}
    for group, title in twin.GROUPS.items():
        members = [c for c in controls if c.group == group]
        if not members:
            continue
        with st.expander(title, expanded=focus in (None, group), icon=GROUP_ICONS.get(group)):
            for control in members:
                factor = scale(control)
                step = control.step / factor if factor != 1.0 else control.step
                st.slider(
                    f"{control.label} ({unit_label(control)})",
                    min_value=_display(control, control.low),
                    max_value=_display(control, control.high),
                    step=max(step, 0.01) if factor != 1.0 else step,
                    key=widget_key(control),
                    format="%.2f" if factor != 1.0 or control.decimals >= 2 else "%.1f",
                )
    for control in controls:
        raw = st.session_state.get(widget_key(control))
        if raw is not None:
            values[control.variable] = float(raw) * scale(control)
    return values


METRIC_HELP: Final[dict[str, str]] = {
    "total": "Suma de acetato, propionato y butirato predicha en el ciego, en mmol/kg.",
    "share": "Fracción del total de AGCC. El cambio está en puntos porcentuales (pp).",
}


def _metrics(pair: twin.Pair, engine: Any) -> None:
    rows = twin.summary_rows(pair)
    # El total lleva la etiqueta más larga: su tarjeta es más ancha para que no se corte.
    columns = st.columns([1.45] + [1.0] * (len(rows) - 1))
    for column, row in zip(columns, rows, strict=True):
        if row["key"] == "total":
            delta = row["scenario"] - row["basal"]
            moved = abs(delta) >= 0.05
            column.metric(
                "AGCC totales (mmol/kg)",
                f"{row['scenario']:.1f}",
                f"{delta:+.1f} frente al basal" if moved else "sin cambio",
                delta_color="normal" if moved else "off",
                delta_arrow="auto" if moved else "off",
                help=METRIC_HELP["total"],
                border=True,
            )
        else:
            change = 100 * (row["share_scenario"] - row["share_basal"])
            moved = abs(change) >= 0.05
            column.metric(
                row["label"],
                f"{row['share_scenario']:.1%}",
                f"{change:+.1f} pp" if moved else "sin cambio",
                delta_color="normal" if moved else "off",
                delta_arrow="auto" if moved else "off",
                help=METRIC_HELP["share"],
                border=True,
            )
    interval = pair.scenario.interval
    if interval is not None:
        low, high = math.exp(interval.log_total.lower), math.exp(interval.log_total.upper)
        calibrated = engine.calibration is not None
        st.caption(
            f"Intervalo del {interval.level:.0%} del total: {low:.1f} a {high:.1f} mmol/kg "
            f"(MC-dropout, {'calibrado' if calibrated else 'sin calibrar para esta cohorte'})."
        )
    with st.container(border=True):
        ui.panel_title("Composición de AGCC · basal frente a escenario")
        st.plotly_chart(
            twin_plots.comparison_figure(rows),
            width="stretch",
            key="ng_tw_bars",
            config=ui.CHART_CONFIG,
        )


def _graph(engine: Any, request: Any, changed_types: set[str], focus: str | None) -> None:
    records = scenario_graph(engine, request)
    view = viewer_view(records).view
    figure = twin_plots.twin_graph_figure(view, changed_types=changed_types, focus=focus)
    event = st.plotly_chart(
        figure,
        width="stretch",
        on_select="rerun",
        selection_mode="points",
        key=GRAPH_KEY,
        config=ui.CHART_CONFIG,
    )
    selection: Any = event.get("selection", {}) if event else {}
    points: list[dict[str, Any]] = list(selection.get("points", []))
    picked: list[Any] = [p["customdata"] for p in points if p.get("customdata")]
    if picked:
        node_type = str(picked[0][0])
        if node_type in twin.GROUPS and node_type != focus:
            st.session_state[FOCUS_KEY] = node_type
            st.rerun()
        elif node_type not in twin.GROUPS:
            st.info(MICROBIOME_NOTE)
    st.caption(
        "Columnas por tipo de nodo. El anillo coral marca los nodos con una entrada modificada. "
        + MICROBIOME_NOTE
    )


def _curve(engine: Any, animal: str, values: dict[str, float], base: dict[str, float]) -> None:
    controls = twin.controls(engine)
    labels = {c.variable: c.label for c in controls}
    focus = st.session_state.get(FOCUS_KEY)
    default = next((c.variable for c in controls if c.group == focus), controls[1].variable)
    if st.session_state.get(CURVE_KEY) not in labels:
        st.session_state[CURVE_KEY] = default
    variable = st.selectbox(
        "Entrada a recorrer", list(labels), format_func=labels.__getitem__, key=CURVE_KEY
    )
    control = next(c for c in controls if c.variable == variable)
    rows = _memo(
        "curve",
        [animal, values, variable],
        lambda: twin.response_curve(engine, animal, values, base, control),
    )
    if not any("total" in r for r in rows):
        st.warning("Ningún punto de la curva es estimable con las demás entradas actuales.")
        return
    st.plotly_chart(
        twin_plots.curve_figure(
            rows,
            control,
            current=values[variable],
            basal=base[variable],
            scale=scale(control),
        ),
        width="stretch",
        key="ng_tw_curve_chart",
        config=ui.CHART_CONFIG,
    )
    st.caption(
        "La predicción del modelo a lo largo del rango de entrenamiento de la entrada, con las "
        "demás en sus valores actuales. Describe al modelo, no un efecto biológico."
    )


def _sensitivity(
    engine: Any, animal: str, values: dict[str, float], base: dict[str, float]
) -> None:
    rows = _memo(
        "sens",
        [animal, values],
        lambda: twin.sensitivity(engine, animal, values, base, twin.controls(engine)),
    )
    st.plotly_chart(
        twin_plots.sensitivity_figure(rows),
        width="stretch",
        key="ng_tw_sens",
        config=ui.CHART_CONFIG,
    )
    top = next((r for r in rows if r["estimable"]), None)
    if top is not None:
        st.caption(
            f"Para este animal, la entrada que más mueve el total es **{top['label']}**. Cada "
            "barra es la diferencia de la predicción entre el mínimo y el máximo de esa entrada, "
            "con las "
            "demás fijas. Las entradas sin barra visible casi no cambian la predicción."
        )


def render() -> None:
    engine = cache.engine(twin.TWIN_RUN)
    controls = twin.controls(engine)
    animals = twin.test_animals(engine)

    ui.hero(
        "Gemelo digital",
        "Simule un cambio de dieta y vea la respuesta del ciego.",
        "Elija un animal que el modelo no vio al entrenar, mueva sus entradas de dieta, aditivo "
        "o huésped y compare la composición de ácidos grasos de cadena corta (AGCC) predicha con "
        "la del mismo animal sin cambios. También puede hacer clic en un nodo del grafo para "
        "editar sus entradas.",
        badges=[("Datos sintéticos", "synthetic"), ("Predicción en vivo", "real")],
    )
    ui.steps(STEPS)

    if st.session_state.get(ANIMAL_KEY) not in animals:
        st.session_state[ANIMAL_KEY] = animals[0]
    top = st.columns([2, 1], vertical_alignment="bottom")
    animal = top[0].selectbox(
        "Animal base (del test de la corrida)",
        animals,
        format_func=_short,
        key=ANIMAL_KEY,
        help=f"{len(animals)} animales que el modelo no vio al entrenar.",
    )
    # El animal base tal como lo muestran los controles: con la dosis en 10⁹ UFC/kg redondeada,
    # dejar un control sin tocar no debe contar como intervención.
    base = {
        c.variable: _display(c, value) * scale(c)
        for c in controls
        if (value := twin.base_values(engine, animal, [c]).get(c.variable)) is not None
    }
    if st.session_state.get(LOADED_KEY) != animal:
        _load(controls, base)
        st.session_state[LOADED_KEY] = animal
    top[1].button(
        "Restablecer las entradas del animal",
        on_click=_load,
        args=(controls, base),
        width="stretch",
        icon=":material/undo:",
        help="Vuelve a poner cada entrada en el valor del animal base.",
    )

    focus = st.session_state.get(FOCUS_KEY)
    left, right = st.columns([1, 2.3], gap="large")
    with left:
        # La etiqueta del panel se dibuja después de los controles, cuando ya se sabe cuántas
        # entradas cambiaron; el contenedor vacío la deja arriba.
        heading = st.empty()
        values = _inputs(controls, focus)
        modified = twin.changed(values, base)
        if modified:
            names = {c.variable: c.label for c in controls}
            st.caption("Modificadas: " + ", ".join(names[v] for v in modified))
        else:
            st.caption("Sin cambios: el escenario es el animal base (basal).")
        with heading.container():
            ui.panel_title(
                "Entradas del escenario",
                f"{len(modified)} modificada{'s' if len(modified) != 1 else ''}"
                if modified
                else "basal",
                chip_ok=not modified,
            )

    request = twin.build_request(animal, values, base)
    pair: twin.Pair = _memo(
        "pair", request.model_dump(mode="json"), lambda: twin.predict_pair(engine, request)
    )

    with right:
        ui.panel_title("Predicción del modelo")
        if pair.scenario.status != ESTIMABLE:
            st.warning(
                "**No estimable.** La predicción cae fuera de lo que la corrida vio en su "
                "entrenamiento, así que no se informa como número: "
                + "; ".join(_reason(r) for r in pair.scenario.reasons)
                + ". Acerque alguna entrada a su valor original o pulse «Restablecer las "
                "entradas del animal».",
                icon=":material/block:",
            )
        else:
            _metrics(pair, engine)
        # Solo se calcula la vista elegida: la curva y la sensibilidad hacen varias predicciones.
        view = st.segmented_control(
            "Vista",
            list(VIEWS),
            default=VIEWS[0],
            key=VIEW_KEY,
            label_visibility="collapsed",
            format_func=lambda name: f"{VIEW_ICONS[name]} {name}",
            width="stretch",
        )
        with st.container(border=True):
            if view == VIEWS[1]:
                _curve(engine, animal, values, base)
            elif view == VIEWS[2]:
                _sensitivity(engine, animal, values, base)
            else:
                changed_types = {v.partition(".")[0] for v in modified}
                _graph(engine, request, changed_types, focus)

    with st.expander("Advertencias de la predicción", icon=":material/info:"):
        for note in pair.scenario.warnings:
            st.markdown(f"- {note}")


__all__ = ["render"]
