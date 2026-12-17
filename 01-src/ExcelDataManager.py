from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import pandas as pd
from openpyxl.styles import Font, PatternFill


class ExcelDataManager:
    """Reads and writes the radar workbook. The only place that knows its Spanish sheet and column names.

    Input sheets (paises, dimensiones, variables, mediciones) are renamed to the names of the code on read and back
    to Spanish on write. Output sheets (radar, configuracion) are written when a scenario is saved and ignored on read:
    the radar is always recalculated from the inputs.
    """

    # sheet of the workbook -> (table of the code, {column of the workbook: column of the code})
    SHEETS = {
        "paises": (
            "countries",
            {
                "PAIS_ID": "country_id",
                "PAIS_NOMBRE": "country_name",
                "IMPORTANCIA": "importance",
                "DESCRIPCION": "description",
            },
        ),
        "dimensiones": (
            "dimensions",
            {
                "DIMENSION_ID": "dimension_id",
                "DIMENSION_NOMBRE": "dimension_name",
                "PESO": "weight",
                "DESCRIPCION": "description",
            },
        ),
        "variables": (
            "variables",
            {
                "DIMENSION_ID": "dimension_id",
                "VARIABLE_ID": "variable_id",
                "VARIABLE_NOMBRE": "variable_name",
                "PESO": "weight",
                "DIRECCION": "direction",
                "FUENTE": "source",
                "DESCRIPCION": "description",
            },
        ),
        "mediciones": (
            "measurements",
            {"PAIS_ID": "country_id", "VARIABLE_ID": "variable_id", "AÑO": "year", "VALOR": "value"},
        ),
    }
    RADAR_SHEET = "radar"
    SETTINGS_SHEET = "configuracion"
    TEXT_COLUMNS = ["country_id", "dimension_id", "variable_id", "country_name", "dimension_name", "variable_name"]
    NUMERIC_COLUMNS = ["importance", "weight", "direction", "year", "value"]
    INTEGER_COLUMNS = ["direction", "year"]
    FREE_TEXT_COLUMNS = ["description", "source"]
    HEADER_FILL = "FDDA24"
    MAX_COLUMN_WIDTH = 70

    @staticmethod
    def read_sheets(source: str | Path | BinaryIO) -> dict[str, pd.DataFrame]:
        """Every sheet of the workbook as it is, for ExcelValidator to check before anything else."""
        return pd.read_excel(source, sheet_name=None)

    @staticmethod
    def to_tables(sheets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        """countries, dimensions, variables and measurements with the names and types of the code."""
        tables = {}
        for sheet, (table, columns) in ExcelDataManager.SHEETS.items():
            frame = sheets[sheet][list(columns)].rename(columns=columns).dropna(how="all").copy()
            for column in frame.columns.intersection(ExcelDataManager.TEXT_COLUMNS):
                frame[column] = frame[column].astype("string").str.strip()
            for column in frame.columns.intersection(ExcelDataManager.NUMERIC_COLUMNS):
                frame[column] = pd.to_numeric(frame[column], errors="coerce")
            for column in frame.columns.intersection(ExcelDataManager.INTEGER_COLUMNS):
                frame[column] = frame[column].round().astype("Int64")
            for column in frame.columns.intersection(ExcelDataManager.FREE_TEXT_COLUMNS):
                frame[column] = frame[column].fillna("").astype("string")
            tables[table] = frame.reset_index(drop=True)
        return tables

    @staticmethod
    def to_bytes(tables: dict[str, pd.DataFrame], extra_sheets: dict[str, pd.DataFrame] | None = None) -> bytes:
        """The workbook with the input sheets back in Spanish, followed by any output sheet."""
        sheets = {
            sheet: tables[table][list(columns.values())].rename(columns={v: k for k, v in columns.items()})
            for sheet, (table, columns) in ExcelDataManager.SHEETS.items()
        }
        sheets.update(extra_sheets or {})
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            for name, frame in sheets.items():
                frame.to_excel(writer, sheet_name=name, index=False)
                ExcelDataManager.style(writer.sheets[name])
        return buffer.getvalue()

    @staticmethod
    def style(sheet) -> None:
        # same look as default.xlsx: yellow bold header, frozen first row, readable widths
        sheet.freeze_panes = "A2"
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor=ExcelDataManager.HEADER_FILL)
        for column in sheet.columns:
            width = max(len(str(cell.value if cell.value is not None else "")) for cell in column)
            sheet.column_dimensions[column[0].column_letter].width = min(
                max(width + 2, 10), ExcelDataManager.MAX_COLUMN_WIDTH
            )
