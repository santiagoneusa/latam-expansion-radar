import pandas as pd

from ExcelDataManager import ExcelDataManager


class ExcelValidator:
    """Checks a workbook before it is used or saved; the codes VG, VE, VM and AV are in docs/Excel-Validations.md."""

    # sheet -> (table, id column) of the sheets whose rows have an id and a weight
    WEIGHTED_SHEETS = {
        "paises": ("countries", "country_id"),
        "dimensiones": ("dimensions", "dimension_id"),
        "variables": ("variables", "variable_id"),
    }

    DIRECTIONS = [1, -1]

    @staticmethod
    def validate(sheets: dict[str, pd.DataFrame]) -> list[str]:
        # without a sheet or a column (VG) the rest cannot be checked
        errors = ExcelValidator.structure_errors(sheets)
        if errors:
            return errors

        return ExcelValidator.content_errors(ExcelDataManager.to_tables(sheets))

    @staticmethod
    def structure_errors(sheets: dict[str, pd.DataFrame]) -> list[str]:
        errors = []
        for sheet, (_, columns) in ExcelDataManager.SHEETS.items():
            if sheet not in sheets:
                errors.append(f"Falta la hoja '{sheet}'.")
                continue

            missing = []
            for column in columns:
                if column not in sheets[sheet].columns:
                    missing.append(column)

            if missing:
                errors.append(f"A la hoja '{sheet}' le faltan las columnas: {', '.join(missing)}.")

        return errors

    @staticmethod
    def content_errors(tables: dict[str, pd.DataFrame]) -> list[str]:
        errors = []
        errors += ExcelValidator.id_and_weight_errors(tables)
        errors += ExcelValidator.relation_errors(tables)
        errors += ExcelValidator.measurement_errors(tables["measurements"])
        return errors

    @staticmethod
    def id_and_weight_errors(tables: dict[str, pd.DataFrame]) -> list[str]:
        errors = []
        for sheet, (table, key) in ExcelValidator.WEIGHTED_SHEETS.items():
            frame = tables[table]

            # VE.1 and VE.2
            if frame[key].isna().any():
                errors.append(f"En '{sheet}' hay filas sin ID.")

            repeated = frame.loc[frame[key].duplicated() & frame[key].notna(), key].tolist()
            if repeated:
                errors.append(f"IDs repetidos en '{sheet}': {', '.join(repeated)}.")

        # VE.3: every weight of the workbook is the same concept, a number from 0 to 1
        for sheet, (table, _) in ExcelValidator.WEIGHTED_SHEETS.items():
            if not tables[table]["weight"].between(0, 1).all():
                errors.append(f"En '{sheet}' la columna PESO debe tener un número de 0 a 1 en cada fila.")

        # VE.4 and VE.5
        if not (tables["dimensions"]["weight"] > 0).any():
            errors.append("En 'dimensiones' todos los PESO son 0: el índice no se puede calcular.")

        if not (tables["countries"]["weight"] > 0).any():
            errors.append("En 'paises' todos los PESO son 0: ningún país queda en el ranking.")

        # VE.6
        if not tables["variables"]["direction"].isin(ExcelValidator.DIRECTIONS).all():
            errors.append("En 'variables' la DIRECCION debe ser 1 (mayor es mejor) o -1 (menor es mejor).")

        return errors

    @staticmethod
    def relation_errors(tables: dict[str, pd.DataFrame]) -> list[str]:
        countries, dimensions = tables["countries"], tables["dimensions"]
        variables, measurements = tables["variables"], tables["measurements"]

        # VE.7, VM.1 and VM.2: (message, ids used, ids that exist)
        checks = [
            (
                "Variables con DIMENSION_ID que no existe en 'dimensiones'",
                variables["dimension_id"],
                dimensions["dimension_id"],
            ),
            (
                "Mediciones con PAIS_ID que no existe en 'paises'",
                measurements["country_id"],
                countries["country_id"],
            ),
            (
                "Mediciones con VARIABLE_ID que no existe en 'variables'",
                measurements["variable_id"],
                variables["variable_id"],
            ),
        ]

        errors = []
        for message, used, existing in checks:
            orphans = sorted(set(used.dropna()) - set(existing.dropna()))
            if orphans:
                errors.append(f"{message}: {', '.join(orphans)}.")

        return errors

    @staticmethod
    def measurement_errors(measurements: pd.DataFrame) -> list[str]:
        errors = []

        # VM.3
        if measurements[["country_id", "variable_id", "year", "value"]].isna().any().any():
            errors.append("En 'mediciones' hay filas con PAIS_ID, VARIABLE_ID, AÑO o VALOR vacío o no numérico.")

        # VM.4
        repeated = measurements.duplicated(["country_id", "variable_id", "year"]).sum()
        if repeated:
            errors.append(f"En 'mediciones' hay {repeated} filas repetidas para el mismo país, variable y año.")

        return errors

    @staticmethod
    def warnings(tables: dict[str, pd.DataFrame]) -> list[str]:
        countries, dimensions = tables["countries"], tables["dimensions"]
        variables, measurements = tables["variables"], tables["measurements"]

        dimension_names = dimensions.set_index("dimension_id")["dimension_name"]
        variable_names = variables.set_index("variable_id")["variable_name"]
        country_names = countries.set_index("country_id")["country_name"]

        warnings = []

        # AV.1
        has_variables = dimensions["dimension_id"].isin(variables["dimension_id"])
        empty = dimensions.loc[~has_variables, "dimension_id"]
        if not empty.empty:
            names = ", ".join(dimension_names[empty])
            warnings.append(f"Dimensiones sin variables (su peso pasa a las demás): {names}.")

        # AV.2
        weighted = variables.loc[variables["weight"] > 0, "dimension_id"]
        unweighted = dimensions.loc[has_variables & ~dimensions["dimension_id"].isin(weighted), "dimension_id"]
        if not unweighted.empty:
            names = ", ".join(dimension_names[unweighted])
            warnings.append(f"Dimensiones con todas sus variables en peso 0 (no cuentan): {names}.")

        # AV.3
        unmeasured = variables.loc[~variables["variable_id"].isin(measurements["variable_id"]), "variable_id"]
        if not unmeasured.empty:
            names = ", ".join(variable_names[unmeasured])
            warnings.append(f"Variables sin ninguna medición (no cuentan): {names}.")

        # AV.4
        competing = countries[countries["weight"] > 0]
        missing = competing.loc[~competing["country_id"].isin(measurements["country_id"]), "country_id"]
        if not missing.empty:
            names = ", ".join(country_names[missing])
            warnings.append(f"Países sin ninguna medición (quedan fuera del ranking): {names}.")

        return warnings
