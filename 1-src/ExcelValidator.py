from __future__ import annotations

import pandas as pd

from ExcelDataManager import ExcelDataManager


class ExcelValidator:
    """Checks a workbook before the app uses or saves it. Returns every problem at once, in Spanish, so the team can fix
    the file in one pass; an empty list means the workbook is valid."""

    @staticmethod
    def structure_errors(sheets: dict[str, pd.DataFrame]) -> list[str]:
        errors = []
        for sheet, (_, columns) in ExcelDataManager.SHEETS.items():
            if sheet not in sheets:
                errors.append(f"Falta la hoja '{sheet}'.")
                continue
            missing = [column for column in columns if column not in sheets[sheet].columns]
            if missing:
                errors.append(f"A la hoja '{sheet}' le faltan las columnas: {', '.join(missing)}.")
        return errors

    @staticmethod
    def content_errors(tables: dict[str, pd.DataFrame]) -> list[str]:
        countries, dimensions = tables["countries"], tables["dimensions"]
        variables, measurements = tables["variables"], tables["measurements"]
        errors = []

        for sheet, table, key in [
            ("paises", countries, "country_id"),
            ("dimensiones", dimensions, "dimension_id"),
            ("variables", variables, "variable_id"),
        ]:
            if table[key].isna().any():
                errors.append(f"En '{sheet}' hay filas sin ID.")
            repeated = table.loc[table[key].duplicated() & table[key].notna(), key].tolist()
            if repeated:
                errors.append(f"IDs repetidos en '{sheet}': {', '.join(repeated)}.")

        for sheet, table, column, label in [
            ("paises", countries, "importance", "IMPORTANCIA"),
            ("dimensiones", dimensions, "weight", "PESO"),
            ("variables", variables, "weight", "PESO"),
        ]:
            if table[column].isna().any() or (table[column] < 0).any():
                errors.append(f"En '{sheet}' la columna {label} tiene valores vacíos, no numéricos o negativos.")

        if not variables["direction"].isin([1, -1]).all():
            errors.append("En 'variables' la DIRECCION debe ser 1 (mayor es mejor) o -1 (menor es mejor).")

        for message, values, known in [
            (
                "Variables con DIMENSION_ID que no existe en 'dimensiones'",
                variables["dimension_id"],
                dimensions["dimension_id"],
            ),
            ("Mediciones con PAIS_ID que no existe en 'paises'", measurements["country_id"], countries["country_id"]),
            (
                "Mediciones con VARIABLE_ID que no existe en 'variables'",
                measurements["variable_id"],
                variables["variable_id"],
            ),
        ]:
            orphans = sorted(set(values.dropna()) - set(known.dropna()))
            if orphans:
                errors.append(f"{message}: {', '.join(orphans)}.")

        if measurements[["country_id", "variable_id", "year", "value"]].isna().any().any():
            errors.append("En 'mediciones' hay filas con PAIS_ID, VARIABLE_ID, AÑO o VALOR vacío o no numérico.")
        repeated = measurements.duplicated(["country_id", "variable_id", "year"]).sum()
        if repeated:
            errors.append(f"En 'mediciones' hay {repeated} filas repetidas para el mismo país, variable y año.")
        return errors

    @staticmethod
    def validate(sheets: dict[str, pd.DataFrame]) -> list[str]:
        errors = ExcelValidator.structure_errors(sheets)
        if errors:
            return errors
        return ExcelValidator.content_errors(ExcelDataManager.to_tables(sheets))
