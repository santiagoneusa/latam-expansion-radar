import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# the classes of 1-src are imported by their name
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "1-src"))

from ExcelDataManager import ExcelDataManager
from ExcelValidator import ExcelValidator
from FileManager import FileManager
from RadarIndex import RadarIndex
from ScenarioManager import ScenarioManager

from components.HtmlUtil import HtmlUtil
from components.ScenarioSummary import ScenarioSummary
from components.VariablesPanel import VariablesPanel
from views.CompareView import CompareView
from views.ConfigView import ConfigView
from views.CountryView import CountryView
from views.RankingView import RankingView
from views.SimulationView import SimulationView
from views.VariableView import VariableView

# keys of the session: the base is the scenario the simulation starts from, the shown one is what the analysis tabs
# draw (a scenario or the simulation), so looking at a saved scenario never loses a simulation in progress
BASE_FILE_KEY = "active_file"
SHOWN_KEY = "shown_scenario"
FILE_PICKER_KEY = "file_picker"
BASE_PICKER_KEY = "base_picker"

SIMULATION = VariablesPanel.SIMULATION

# filled by main() before the chosen page runs; the pages only read it
context: dict = {}


@st.cache_data
def load_workbook(path: str, modified: float) -> tuple[dict[str, pd.DataFrame] | None, list[str], list[str]]:
    # the modification time is part of the cache key, so a workbook edited outside the app is read again
    try:
        sheets = ExcelDataManager.read_sheets(path)
    except Exception:
        return None, ["No es un Excel válido (.xlsx) o está dañado."], []

    errors = ExcelValidator.validate(sheets)
    if errors:
        return None, errors, []

    tables = ExcelDataManager.to_tables(sheets)
    return tables, [], ExcelValidator.warnings(tables)


def workbook_data(path: Path) -> tuple[dict[str, pd.DataFrame] | None, list[str], list[str]]:
    return load_workbook(str(path), path.stat().st_mtime)


def calculate(path: Path, year: int | None, weights: dict | None = None) -> dict[str, pd.DataFrame] | None:
    tables, errors, _ = workbook_data(path)
    if errors:
        return None

    return RadarIndex.calculate(ScenarioManager.apply_weights(tables, weights), year)


def file_years(path: Path) -> list[int]:
    tables, errors, _ = workbook_data(path)
    if errors:
        return []

    return sorted(tables["measurements"]["year"].unique().tolist(), reverse=True)


def usable_tables(path: Path) -> dict[str, pd.DataFrame]:
    tables, errors, _ = workbook_data(path)
    if errors:
        st.error(f"**{FileManager.label(path)}** tiene errores:\n- " + "\n- ".join(errors))
        st.info("Escoge otro escenario o corrígelo y cárgalo en Configuración.")
        st.stop()

    return tables


def simulation_weights(base: Path, tables: dict[str, pd.DataFrame]) -> dict:
    # a new or edited base starts the simulation again from its own weights
    return VariablesPanel.current(tables, f"{base}:{base.stat().st_mtime}")


def scenario_label(item: str) -> str:
    if item == SIMULATION:
        return item

    return FileManager.label(Path(item))


def base_file(files: list[Path]) -> Path:
    # kept apart from the picker widgets, which lose their state in the tabs that do not draw them
    paths = [str(path) for path in files]
    requested = st.session_state.pop(ConfigView.REQUESTED_FILE_KEY, None)
    picked = st.session_state.get(BASE_PICKER_KEY)

    if requested in paths:
        st.session_state[BASE_FILE_KEY] = requested
        st.session_state[SHOWN_KEY] = requested
    elif picked in paths:
        st.session_state[BASE_FILE_KEY] = picked

    if st.session_state.get(BASE_FILE_KEY) not in paths:
        st.session_state[BASE_FILE_KEY] = str(FileManager.default_file())

    # a widget value is changed by assigning it before the widget is drawn, never by deleting it
    st.session_state[BASE_PICKER_KEY] = st.session_state[BASE_FILE_KEY]
    return Path(st.session_state[BASE_FILE_KEY])


def shown_scenario(files: list[Path], base: Path, simulating: bool) -> str:
    options = [str(path) for path in files]
    if simulating:
        options.append(SIMULATION)

    shown = st.session_state.get(FILE_PICKER_KEY)
    if shown not in options:
        shown = st.session_state.get(SHOWN_KEY)
    if shown not in options:
        shown = str(base)

    st.session_state[SHOWN_KEY] = shown
    st.session_state[FILE_PICKER_KEY] = shown
    return shown


def pick_scenario(files: list[Path], simulating: bool) -> None:
    options = [str(path) for path in files]
    if simulating:
        options.insert(0, SIMULATION)

    # the simulation is yellow (app.css): it is in no workbook
    box = "scenario_box"
    if st.session_state[FILE_PICKER_KEY] == SIMULATION:
        box = "simulation_box"

    st.container(key=box).selectbox("Escenario", options, key=FILE_PICKER_KEY, format_func=scenario_label)


def pick_base(files: list[Path]) -> None:
    st.selectbox(
        "Escenario base",
        [str(path) for path in files],
        key=BASE_PICKER_KEY,
        format_func=scenario_label,
        help="La simulación parte de aquí. Cambiarlo empieza una simulación nueva.",
    )


def pick_year(column, workbook: Path) -> int | None:
    year = column.selectbox("Año", [ScenarioManager.LATEST_YEAR, *file_years(workbook)])
    if year == ScenarioManager.LATEST_YEAR:
        return None

    return year


def simulation_button(column, simulating: bool, simulation: st.Page) -> None:
    # yellow while there is a simulation in progress (app.css)
    if simulating:
        clicked = column.button(
            "Simulación sin guardar",
            icon=":material/edit:",
            type="primary",
            width="stretch",
            help="Ir a Simulación",
            key="simulation_button",
        )
    else:
        clicked = column.button(
            "Simular",
            icon=":material/tune:",
            type="primary",
            width="stretch",
            help="Ir a Simulación",
            key="weights_button",
        )

    if clicked:
        st.switch_page(simulation)


def save_scenario(tables: dict[str, pd.DataFrame], weights: dict, year: int | None, origin: Path) -> None:
    with st.form("save_scenario", clear_on_submit=True, border=False):
        name = st.text_input("Nombre", placeholder="Ej.: más peso a banca")
        if not st.form_submit_button("Guardar", type="primary", width="stretch"):
            return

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
    weights = None
    if context["changed"]:
        weights = context["weights"]

    CompareView.render(weights, context["files"], context["base"], calculate, file_years)


def config_page() -> None:
    ConfigView.render(context["base"])


def main() -> None:
    st.set_page_config(page_title="Latam Expansion Radar", page_icon=":material/radar:", layout="wide")
    HtmlUtil.styles()

    # tabs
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
    context["files"] = files
    if not files:
        st.markdown(f"## {page.title}")
        st.warning("No hay escenarios. Carga un Excel en Configuración.")
        if page.title == "Configuración":
            ConfigView.render(Path())
        return

    # header (densurbam3): the title on the left, the selectors in one row on the right
    title_column, file_column, year_column, button_column = st.columns([2.2, 1.6, 1, 1.4], vertical_alignment="bottom")
    title_column.markdown(f"## {page.title}")

    base = base_file(files)
    context["base"] = base
    if page.title == "Configuración":
        page.run()
        return

    # weights of the simulation, the same in every tab
    base_tables = usable_tables(base)
    weights = simulation_weights(base, base_tables)
    changed = VariablesPanel.changed(base_tables, weights)

    # scenario shown by the tab
    if page.title == "Simulación":
        with file_column:
            pick_base(files)

        # the other tabs open on the simulation while there is one, otherwise on its base
        if changed:
            st.session_state[SHOWN_KEY] = SIMULATION
        else:
            st.session_state[SHOWN_KEY] = str(base)
        shown = SIMULATION

    elif page.title == "Comparar":
        # Comparar picks a scenario and a year for each side, so the header does not draw them
        shown = SIMULATION

    else:
        shown = shown_scenario(files, base, changed)

        # with no simulation to keep, the scenario on screen becomes the base of the next one
        if shown not in (SIMULATION, str(base)) and not changed:
            st.session_state[BASE_FILE_KEY] = shown
            base = Path(shown)
            base_tables = usable_tables(base)
            weights = simulation_weights(base, base_tables)
            context["base"] = base

        with file_column:
            pick_scenario(files, changed)

    # workbook and year of the tab
    if shown in (SIMULATION, str(base)):
        workbook = base
        tables = base_tables
    else:
        workbook = Path(shown)
        tables = usable_tables(workbook)

    year = None
    if page.title != "Comparar":
        year = pick_year(year_column, workbook)

    if page.title != "Simulación":
        simulation_button(button_column, changed, simulation)

    _, _, warnings = workbook_data(workbook)
    if warnings:
        st.warning(f"**Faltan datos en {scenario_label(shown)}:**\n- " + "\n- ".join(warnings))

    # calculate
    applied = None
    if shown == SIMULATION:
        applied = weights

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
