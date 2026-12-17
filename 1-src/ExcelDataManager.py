from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import pandas as pd
from openpyxl.styles import Font, PatternFill


class ExcelDataManager:
    """Reads and writes the workbook: the only place that knows its Spanish sheet and column names."""

    # sheet of the workbook -> (table of the code, {column of the workbook: column of the code})
    SHEETS = {
        "paises": (
            "countries",
            {
                "PAIS_ID": "country_id",
                "PAIS_NOMBRE": "country_name",
                "PESO": "weight",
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
            {
                "PAIS_ID": "country_id",
                "VARIABLE_ID": "variable_id",
                "AÑO": "year",
                "VALOR": "value",
            },
        ),
    }

    # sheets written when a scenario is saved; never read back
    RADAR_SHEET = "radar"
    SETTINGS_SHEET = "configuracion"

    ID_COLUMNS = ["country_id", "dimension_id", "variable_id", "country_name", "dimension_name", "variable_name"]
    NUMBER_COLUMNS = ["weight", "direction", "year", "value"]
    INTEGER_COLUMNS = ["direction", "year"]
    FREE_TEXT_COLUMNS = ["description", "source"]

    HEADER_FILL = "FDDA24"
    MIN_COLUMN_WIDTH = 10
    MAX_COLUMN_WIDTH = 70

    @staticmethod
    def read_sheets(source: str | Path | BinaryIO) -> dict[str, pd.DataFrame]:
        return pd.read_excel(source, sheet_name=None)

    @staticmethod
    def to_tables(sheets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        tables = {}
        for sheet, (table, columns) in ExcelDataManager.SHEETS.items():
            frame = sheets[sheet][list(columns)].rename(columns=columns).dropna(how="all").copy()

            for column in frame.columns.intersection(ExcelDataManager.ID_COLUMNS):
                frame[column] = frame[column].astype("string").str.strip()

            for column in frame.columns.intersection(ExcelDataManager.NUMBER_COLUMNS):
                frame[column] = pd.to_numeric(frame[column], errors="coerce")

            for column in frame.columns.intersection(ExcelDataManager.INTEGER_COLUMNS):
                frame[column] = frame[column].round().astype("Int64")

            for column in frame.columns.intersection(ExcelDataManager.FREE_TEXT_COLUMNS):
                frame[column] = frame[column].fillna("").astype("string")

            tables[table] = frame.reset_index(drop=True)

        return tables

    @staticmethod
    def to_bytes(tables: dict[str, pd.DataFrame], extra_sheets: dict[str, pd.DataFrame] | None = None) -> bytes:
        sheets = {}
        for sheet, (table, columns) in ExcelDataManager.SHEETS.items():
            spanish_names = {}
            for spanish, english in columns.items():
                spanish_names[english] = spanish
            sheets[sheet] = tables[table][list(spanish_names)].rename(columns=spanish_names)

        if extra_sheets:
            sheets.update(extra_sheets)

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
            width = 0
            for cell in column:
                if cell.value is not None:
                    width = max(width, len(str(cell.value)))

            width = min(max(width + 2, ExcelDataManager.MIN_COLUMN_WIDTH), ExcelDataManager.MAX_COLUMN_WIDTH)
            sheet.column_dimensions[column[0].column_letter].width = width
