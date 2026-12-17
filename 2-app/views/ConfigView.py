from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

import streamlit as st

from ExcelDataManager import ExcelDataManager
from ExcelValidator import ExcelValidator
from FileManager import FileManager


class ConfigView:
    """The files of the app: load a workbook as a scenario or as validated (checked first), open any file and promote
    a scenario to validated. Like the control panel of densurbam3."""

    REQUESTED_FILE_KEY = "requested_file"
    DESTINATIONS = {"Escenario": FileManager.SCENARIOS, "Validado": FileManager.VALIDATED}

    @staticmethod
    def open_file(path: Path) -> None:
        # the file selector is drawn before this view, so the choice is applied on the next run
        st.session_state[ConfigView.REQUESTED_FILE_KEY] = str(path)
        st.rerun()

    @staticmethod
    def upload() -> None:
        st.markdown("**Cargar archivo**")
        st.caption("Se revisa la estructura antes de guardarlo; si tiene errores, se listan y no se guarda.")
        destination = st.radio("Guardar como", list(ConfigView.DESTINATIONS), horizontal=True)
        uploaded = st.file_uploader("Excel con las hojas paises, dimensiones, variables y mediciones", type="xlsx")
        if uploaded is None:
            return
        name = st.text_input("Nombre", value=Path(uploaded.name).stem)
        if not st.button("Validar y guardar", type="primary"):
            return

        content = uploaded.getvalue()
        try:
            errors = ExcelValidator.validate(ExcelDataManager.read_sheets(BytesIO(content)))
        except Exception:
            errors = ["El archivo no se pudo leer como Excel (.xlsx)."]
        if errors:
            st.error("El archivo tiene problemas y no se guardó:\n- " + "\n- ".join(errors))
            return
        try:
            path = FileManager.save(ConfigView.DESTINATIONS[destination], name, content)
        except (ValueError, FileExistsError) as error:
            st.error(str(error))
            return
        ConfigView.open_file(path)

    @staticmethod
    def file_list(folder: str, title: str, active: Path, can_promote: bool) -> None:
        st.markdown(f"**{title}**")
        files = FileManager.list_files(folder)
        if not files:
            st.caption("No hay archivos.")
        for path in files:
            name, modified, actions = st.columns([1.4, 1, 2.6], vertical_alignment="center")
            name.markdown(
                f"**{path.stem}**" + (" :green-badge[:material/check: Seleccionado]" if path == active else "")
            )
            modified.caption(f"{datetime.fromtimestamp(path.stat().st_mtime):%Y-%m-%d %H:%M}")
            open_button, promote_button = actions.columns(2)
            if open_button.button("Seleccionar", key=f"open_{folder}_{path.name}", disabled=path == active):
                ConfigView.open_file(path)
            if can_promote:
                with promote_button.popover("Validar"):
                    st.write(f"Se copia **{path.name}** a Validados; el escenario se conserva.")
                    if st.button("Confirmar", key=f"promote_{path.name}", type="primary"):
                        try:
                            ConfigView.open_file(FileManager.promote(path))
                        except FileExistsError as error:
                            st.error(str(error))

    @staticmethod
    def render(active: Path) -> None:
        load, scenarios, validated = (
            column.container(border=True) for column in st.columns([1, 1.5, 1.5], gap="medium")
        )
        with load:
            ConfigView.upload()
        with scenarios:
            ConfigView.file_list(FileManager.SCENARIOS, "Escenarios", active, can_promote=True)
        with validated:
            ConfigView.file_list(FileManager.VALIDATED, "Validados", active, can_promote=False)
