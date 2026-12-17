from datetime import datetime
from io import BytesIO
from pathlib import Path

import streamlit as st

from ExcelDataManager import ExcelDataManager
from ExcelValidator import ExcelValidator
from FileManager import FileManager


class ConfigView:
    """The workbooks of the app (like the control panel of densurbam3): load a new one and pick the base scenario."""

    REQUESTED_FILE_KEY = "requested_file"

    @staticmethod
    def open_file(path: Path) -> None:
        # the header is drawn before this view, so the choice is applied on the next run
        st.session_state[ConfigView.REQUESTED_FILE_KEY] = str(path)
        st.rerun()

    @staticmethod
    def upload_errors(content: bytes) -> list[str]:
        try:
            sheets = ExcelDataManager.read_sheets(BytesIO(content))
        except Exception:
            return ["No es un Excel válido (.xlsx) o está dañado."]

        return ExcelValidator.validate(sheets)

    @staticmethod
    def upload() -> None:
        st.markdown("**Cargar Excel**")
        st.caption("Se revisa antes de guardarlo.")

        uploaded = st.file_uploader("Hojas: paises, dimensiones, variables y mediciones", type="xlsx")
        if uploaded is None:
            return

        name = st.text_input("Nombre", value=Path(uploaded.name).stem)
        if not st.button("Revisar y guardar", type="primary"):
            return

        content = uploaded.getvalue()
        errors = ConfigView.upload_errors(content)
        if errors:
            st.error("No se guardó:\n- " + "\n- ".join(errors))
            return

        try:
            path = FileManager.save(name, content)
        except (ValueError, FileExistsError) as error:
            st.error(str(error))
            return

        ConfigView.open_file(path)

    @staticmethod
    def scenario_list(active: Path) -> None:
        st.markdown("**Escenarios**")

        files = FileManager.list_files()
        if not files:
            st.caption("No hay escenarios.")

        for path in files:
            name_column, date_column, button_column = st.columns([2, 1.2, 1], vertical_alignment="center")

            name = f"**{FileManager.label(path)}**"
            if path == active:
                name += " :green-badge[:material/check: Seleccionado]"
            name_column.markdown(name)

            date_column.caption(f"{datetime.fromtimestamp(path.stat().st_mtime):%Y-%m-%d %H:%M}")
            if button_column.button("Seleccionar", key=f"open_{path.name}", disabled=path == active):
                ConfigView.open_file(path)

    @staticmethod
    def render(active: Path) -> None:
        load_column, scenarios_column = st.columns([1, 1.6], gap="medium")

        with load_column.container(border=True):
            ConfigView.upload()

        with scenarios_column.container(border=True):
            ConfigView.scenario_list(active)
