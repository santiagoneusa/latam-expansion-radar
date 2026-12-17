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

ACTIVE_FILE_KEY = "active_file"
FILE_PICKER_KEY = "file_picker"
# filled by main() before the chosen page runs; the pages only read it
context: dict = {}


@st.cache_data
def load_workbook(path: str, modified: float) -> tuple[dict[str, pd.DataFrame] | None, list[str], list[str]]:
    # the modification time is part of the cache key, so a workbook edited outside the app is read and checked again
    try:
        sheets = ExcelDataManager.read_sheets(path)
    except Exception:
        return None, ["El archivo no se pudo leer como Excel (.xlsx): puede estar dañado o no ser un Excel."], []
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


def active_file(files: list[Path]) -> Path:
    # kept apart from the picker widget, so it survives the tabs that do not draw the picker (Comparar)
    paths = [str(path) for path in files]
    requested = st.session_state.pop(ConfigView.REQUESTED_FILE_KEY, None)
    picked = st.session_state.get(FILE_PICKER_KEY)
    if requested in paths:
        st.session_state[ACTIVE_FILE_KEY] = requested
    elif picked in paths:
        st.session_state[ACTIVE_FILE_KEY] = picked
    if st.session_state.get(ACTIVE_FILE_KEY) not in paths:
        st.session_state[ACTIVE_FILE_KEY] = str(FileManager.default_file())
    # a widget value is changed by assigning it before the widget is drawn, never by deleting it
    st.session_state[FILE_PICKER_KEY] = st.session_state[ACTIVE_FILE_KEY]
    return Path(st.session_state[ACTIVE_FILE_KEY])


def pick_file(files: list[Path]) -> Path:
    paths = [str(path) for path in files]
    chosen = st.selectbox("Archivo", paths, key=FILE_PICKER_KEY, format_func=lambda item: FileManager.label(Path(item)))
    return Path(chosen)


def save_scenario(tables: dict[str, pd.DataFrame], weights: dict, year: int | None, origin: Path) -> None:
    with st.form("save_scenario", clear_on_submit=True, border=False):
        name = st.text_input("Nombre del escenario", placeholder="Por ejemplo: más peso a banca")
        if st.form_submit_button("Guardar", type="primary", width="stretch"):
            try:
                path = FileManager.save(
                    FileManager.SCENARIOS, name, ScenarioManager.build(tables, weights, year, origin.name)
                )
                st.success(f"Guardado en Escenarios: {path.name}")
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
        context["weights"] if context["changed"] else None, context["files"], context["workbook"], calculate, file_years
    )


def config_page() -> None:
    ConfigView.render(context["workbook"])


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
    files = FileManager.list_files(FileManager.VALIDATED) + FileManager.list_files(FileManager.SCENARIOS)
    context.update(files=files)
    if not files:
        st.markdown(f"## {page.title}")
        st.warning("No hay ningún Excel en Validados ni en Escenarios. Carga uno en Configuración.")
        if page.title == "Configuración":
            ConfigView.render(Path())
        return

    # header like densurbam3: title on the left, the selectors of every view in one row on the right
    title, file_column, year_column, status_column = st.columns([2.2, 1.6, 1, 1.4], vertical_alignment="bottom")
    title.markdown(f"## {page.title}")
    # Comparar picks a file and a year for each scenario, so the header does not draw them
    own_selectors = page.title == "Comparar"
    workbook = active_file(files)
    if not own_selectors:
        with file_column:
            workbook = pick_file(files)
    context.update(workbook=workbook)
    if page.title == "Configuración":
        page.run()
        return

    tables, errors, warnings = load_workbook(str(workbook), workbook.stat().st_mtime)
    if errors:
        st.error(f"{workbook.name} no se puede usar:\n- " + "\n- ".join(errors))
        st.info("Abre otro archivo arriba o corrígelo y cárgalo de nuevo en Configuración.")
        st.stop()
    year = None
    if not own_selectors:
        year_label = year_column.selectbox("Año", [ScenarioManager.LATEST_YEAR, *file_years(workbook)])
        year = None if year_label == ScenarioManager.LATEST_YEAR else year_label

    # the weights are edited in the Simulación tab; every tab reads them, so the header says whether they changed
    weights = VariablesPanel.current(tables, f"{workbook}:{workbook.stat().st_mtime}")
    changed = VariablesPanel.changed(tables, weights)
    if page.title != "Simulación" and status_column.button(
        "Escenario temporal sin guardar" if changed else "Ajustar pesos",
        icon=":material/edit:" if changed else ":material/tune:",
        type="primary",
        width="stretch",
        help="Abre la pestaña Simulación, donde se mueven los pesos",
    ):
        st.switch_page(simulation)

    if warnings:
        st.warning(f"**Faltan datos en {FileManager.label(workbook)}.**\n- " + "\n- ".join(warnings))

    result = RadarIndex.calculate(ScenarioManager.apply_weights(tables, weights), year)
    if result["ranking"]["index"].isna().all():
        st.warning(
            "Con estos pesos ningún país queda en el ranking: sube el peso de alguna dimensión o país en Simulación."
        )
    context.update(
        tables=tables,
        year=year,
        weights=weights,
        changed=changed,
        result=result,
        baseline=RadarIndex.calculate(tables, year),
    )
    page.run()


main()
