from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "1-src"))

from components.HtmlUtil import HtmlUtil
from components.ScenarioSummary import ScenarioSummary
from components.VariablesPanel import VariablesPanel
from ExcelDataManager import ExcelDataManager
from ExcelValidator import ExcelValidator
from FileManager import FileManager
from RadarIndex import RadarIndex
from ScenarioManager import ScenarioManager
from views.CompareView import CompareView
from views.ConfigView import ConfigView
from views.CountryView import CountryView
from views.RankingView import RankingView
from views.SimulationView import SimulationView
from views.VariableView import VariableView

# the base is the scenario the simulation starts from; the analysis tabs show the base, another scenario or the
# simulation, so a simulation in progress is never lost by looking at a saved scenario
BASE_FILE_KEY = "active_file"
SHOWN_KEY = "shown_scenario"
FILE_PICKER_KEY = "file_picker"
BASE_PICKER_KEY = "base_picker"
SIMULATION = VariablesPanel.SIMULATION
# filled by main() before the chosen page runs; the pages only read it
context: dict = {}


@st.cache_data
def load_workbook(path: str, modified: float) -> tuple[dict[str, pd.DataFrame] | None, list[str], list[str]]:
    # the modification time is part of the cache key, so a workbook edited outside the app is read and checked again
    try:
        sheets = ExcelDataManager.read_sheets(path)
    except Exception:
        return None, ["No es un Excel válido (.xlsx) o está dañado."], []
    errors = ExcelValidator.validate(sheets)
    if errors:
        return None, errors, []
    tables = ExcelDataManager.to_tables(sheets)
    return tables, [], ExcelValidator.warnings(tables)


def calculate(path: Path, year: int | None, weights: dict | None = None) -> dict[str, pd.DataFrame] | None:
    tables, errors, _ = load_workbook(str(path), path.stat().st_mtime)
    return None if errors else RadarIndex.calculate(ScenarioManager.apply_weights(tables, weights), year)


def file_years(path: Path) -> list[int]:
    tables, errors, _ = load_workbook(str(path), path.stat().st_mtime)
    return [] if errors else sorted(tables["measurements"]["year"].unique().tolist(), reverse=True)


def usable_tables(path: Path) -> dict[str, pd.DataFrame]:
    tables, errors, _ = load_workbook(str(path), path.stat().st_mtime)
    if errors:
        st.error(f"**{FileManager.label(path)}** tiene errores:\n- " + "\n- ".join(errors))
        st.info("Escoge otro escenario o corrígelo y cárgalo en Configuración.")
        st.stop()
    return tables


def base_file(files: list[Path]) -> Path:
    # kept apart from the picker widgets, which lose their state in the tabs that do not draw them
    paths = [str(path) for path in files]
    requested = st.session_state.pop(ConfigView.REQUESTED_FILE_KEY, None)
    picked = st.session_state.get(BASE_PICKER_KEY)
    if requested in paths:
        st.session_state[BASE_FILE_KEY] = st.session_state[SHOWN_KEY] = requested
    elif picked in paths:
        st.session_state[BASE_FILE_KEY] = picked
    if st.session_state.get(BASE_FILE_KEY) not in paths:
        st.session_state[BASE_FILE_KEY] = str(FileManager.default_file())
    # a widget value is changed by assigning it before the widget is drawn, never by deleting it
    st.session_state[BASE_PICKER_KEY] = st.session_state[BASE_FILE_KEY]
    return Path(st.session_state[BASE_FILE_KEY])


def shown_scenario(files: list[Path], base: Path, simulating: bool) -> str:
    options = [str(path) for path in files] + ([SIMULATION] if simulating else [])
    picked = st.session_state.get(FILE_PICKER_KEY)
    shown = picked if picked in options else st.session_state.get(SHOWN_KEY)
    if shown not in options:
        shown = str(base)
    st.session_state[SHOWN_KEY] = st.session_state[FILE_PICKER_KEY] = shown
    return shown


def scenario_label(item: str) -> str:
    return item if item == SIMULATION else FileManager.label(Path(item))


def pick_scenario(files: list[Path], simulating: bool) -> None:
    options = ([SIMULATION] if simulating else []) + [str(path) for path in files]
    # the simulation is yellow (app.css): it is in no workbook
    box = "simulation_box" if st.session_state[FILE_PICKER_KEY] == SIMULATION else "scenario_box"
    st.container(key=box).selectbox("Escenario", options, key=FILE_PICKER_KEY, format_func=scenario_label)


def pick_base(files: list[Path]) -> None:
    st.selectbox(
        "Escenario base",
        [str(path) for path in files],
        key=BASE_PICKER_KEY,
        format_func=scenario_label,
        help="La simulación parte de aquí. Cambiarlo empieza una simulación nueva.",
    )


def save_scenario(tables: dict[str, pd.DataFrame], weights: dict, year: int | None, origin: Path) -> None:
    with st.form("save_scenario", clear_on_submit=True, border=False):
        name = st.text_input("Nombre", placeholder="Ej.: más peso a banca")
        if st.form_submit_button("Guardar", type="primary", width="stretch"):
            try:
                path = FileManager.save(name, ScenarioManager.build(tables, weights, year, origin.name))
                st.success(f"Guardado: {FileManager.label(path)}")
            except (ValueError, FileExistsError) as error:
                st.error(str(error))


def ranking_page() -> None:
    ScenarioSummary.render(context["result"], context["baseline"])
    RankingView.render(context["result"], context["baseline"], context["tables"])


def variable_page() -> None:
    VariableView.render(context["result"], context["baseline"], context["tables"])


def country_page() -> None:
    CountryView.render(context["result"], context["baseline"], context["tables"])


def simulation_page() -> None:
    SimulationView.render(
        context["result"],
        context["baseline"],
        context["tables"],
        context["changed"],
        lambda: save_scenario(context["tables"], context["weights"], context["year"], context["workbook"]),
    )


def compare_page() -> None:
    CompareView.render(
        context["weights"] if context["changed"] else None, context["files"], context["base"], calculate, file_years
    )


def config_page() -> None:
    ConfigView.render(context["base"])


def main() -> None:
    st.set_page_config(page_title="Latam Expansion Radar", page_icon=":material/radar:", layout="wide")
    HtmlUtil.styles()
    simulation = st.Page(simulation_page, title="Simulación", icon=":material/tune:")
    page = st.navigation(
        [
            st.Page(ranking_page, title="Ranking", icon=":material/leaderboard:", default=True),
            st.Page(variable_page, title="Por variable", icon=":material/map:"),
            st.Page(country_page, title="Por país", icon=":material/flag:"),
            simulation,
            st.Page(compare_page, title="Comparar", icon=":material/compare_arrows:"),
            st.Page(config_page, title="Configuración", icon=":material/settings:"),
        ],
        position="top",
    )
    files = FileManager.list_files()
    context.update(files=files)
    if not files:
        st.markdown(f"## {page.title}")
        st.warning("No hay escenarios. Carga un Excel en Configuración.")
        if page.title == "Configuración":
            ConfigView.render(Path())
        return

    # header like densurbam3: title on the left, the selectors of every view in one row on the right
    title, file_column, year_column, status_column = st.columns([2.2, 1.6, 1, 1.4], vertical_alignment="bottom")
    title.markdown(f"## {page.title}")
    base = base_file(files)
    context.update(base=base)
    if page.title == "Configuración":
        page.run()
        return

    base_tables = usable_tables(base)
    # the weights are edited in the Simulación tab; every tab can show them as the simulation in progress
    weights = VariablesPanel.current(base_tables, f"{base}:{base.stat().st_mtime}")
    changed = VariablesPanel.changed(base_tables, weights)
    on_simulation, on_compare = page.title == "Simulación", page.title == "Comparar"
    if on_simulation:
        with file_column:
            pick_base(files)
        # the other tabs open on the simulation while there is one, otherwise on its base
        st.session_state[SHOWN_KEY] = SIMULATION if changed else str(base)
        shown = SIMULATION
    elif on_compare:
        # Comparar picks a scenario and a year for each side, so the header does not draw them
        shown = SIMULATION
    else:
        shown = shown_scenario(files, base, changed)
        if shown != SIMULATION and shown != str(base) and not changed:
            # with no simulation to keep, the scenario on screen becomes the base of the next one
            st.session_state[BASE_FILE_KEY] = shown
            base = Path(shown)
            base_tables = usable_tables(base)
            weights = VariablesPanel.current(base_tables, f"{base}:{base.stat().st_mtime}")
            context.update(base=base)
        with file_column:
            pick_scenario(files, changed)

    workbook = base if shown in (SIMULATION, str(base)) else Path(shown)
    tables = base_tables if workbook == base else usable_tables(workbook)
    applied = weights if shown == SIMULATION else None
    _, _, warnings = load_workbook(str(workbook), workbook.stat().st_mtime)
    year = None
    if not on_compare:
        year_label = year_column.selectbox("Año", [ScenarioManager.LATEST_YEAR, *file_years(workbook)])
        year = None if year_label == ScenarioManager.LATEST_YEAR else year_label

    if not on_simulation and status_column.button(
        "Simulación sin guardar" if changed else "Simular",
        icon=":material/edit:" if changed else ":material/tune:",
        type="primary",
        width="stretch",
        help="Ir a Simulación",
        # yellow while there is a simulation in progress (app.css)
        key="simulation_button" if changed else "weights_button",
    ):
        st.switch_page(simulation)

    if warnings:
        st.warning(f"**Faltan datos en {scenario_label(shown)}:**\n- " + "\n- ".join(warnings))

    result = RadarIndex.calculate(ScenarioManager.apply_weights(tables, applied), year)
    if result["ranking"]["index"].isna().all():
        st.warning("Ningún país queda en el ranking: sube algún peso en Simulación.")
    context.update(
        workbook=workbook,
        tables=tables,
        year=year,
        weights=weights,
        changed=changed,
        result=result,
        baseline=RadarIndex.calculate(tables, year),
    )
    page.run()


main()
