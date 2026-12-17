from __future__ import annotations

import pandas as pd

from ExcelDataManager import ExcelDataManager


class ExcelValidator:
    """Checks a workbook before the app uses or saves it. Returns every problem at once, in Spanish, so the team can fix
    the file in one pass; an empty list means the workbook is valid.

    Errors block the workbook (wrong shape, or a ranking that cannot exist). Warnings do not: they name the data that is
    missing, because the formula would otherwise spread its weight over the rest without saying so.
    """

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

        for sheet, table in [
            ("paises", countries),
            ("dimensiones", dimensions),
            ("variables", variables),
        ]:
            # every weight of the workbook is the same concept: a number from 0 to 1
            if not table["weight"].between(0, 1).all():
                errors.append(f"En '{sheet}' la columna PESO debe tener un número de 0 a 1 en cada fila.")

        if not (dimensions["weight"] > 0).any():
            errors.append("En 'dimensiones' todos los PESO son 0: el índice no se puede calcular.")
        if not (countries["weight"] > 0).any():
            errors.append("En 'paises' todos los PESO son 0: ningún país queda en el ranking.")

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
    def warnings(tables: dict[str, pd.DataFrame]) -> list[str]:
        countries, dimensions = tables["countries"], tables["dimensions"]
        variables, measurements = tables["variables"], tables["measurements"]
        names = {
            "dimension": dimensions.set_index("dimension_id")["dimension_name"],
            "variable": variables.set_index("variable_id")["variable_name"],
            "country": countries.set_index("country_id")["country_name"],
        }
        warnings = []

        empty = dimensions.loc[~dimensions["dimension_id"].isin(variables["dimension_id"]), "dimension_id"]
        if not empty.empty:
            warnings.append(
                f"Dimensiones sin variables (su peso pasa a las demás): {', '.join(names['dimension'][empty])}."
            )
        weighted = variables[variables["weight"] > 0]["dimension_id"]
        unweighted = dimensions.loc[
            dimensions["dimension_id"].isin(variables["dimension_id"]) & ~dimensions["dimension_id"].isin(weighted),
            "dimension_id",
        ]
        if not unweighted.empty:
            warnings.append(
                f"Dimensiones con todas sus variables en peso 0 (no cuentan): {', '.join(names['dimension'][unweighted])}."
            )
        unmeasured = variables.loc[~variables["variable_id"].isin(measurements["variable_id"]), "variable_id"]
        if not unmeasured.empty:
            warnings.append(f"Variables sin ninguna medición (no cuentan): {', '.join(names['variable'][unmeasured])}.")
        competing = countries[countries["weight"] > 0]
        missing = competing.loc[~competing["country_id"].isin(measurements["country_id"]), "country_id"]
        if not missing.empty:
            warnings.append(
                f"Países sin ninguna medición (quedan fuera del ranking): {', '.join(names['country'][missing])}."
            )
        return warnings

    @staticmethod
    def validate(sheets: dict[str, pd.DataFrame]) -> list[str]:
        errors = ExcelValidator.structure_errors(sheets)
        if errors:
            return errors
        return ExcelValidator.content_errors(ExcelDataManager.to_tables(sheets))
