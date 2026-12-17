from datetime import datetime

import pandas as pd

from ExcelDataManager import ExcelDataManager
from RadarIndex import RadarIndex


class ScenarioManager:
    """Applies the weights of a simulation and builds the workbook of a new scenario."""

    # table -> (id column, weight column) of the weights a simulation can change
    WEIGHT_COLUMNS = {
        "countries": ("country_id", "weight"),
        "dimensions": ("dimension_id", "weight"),
        "variables": ("variable_id", "weight"),
    }

    LATEST_YEAR = "Último disponible"

    # columns of the ranking in the radar sheet
    RADAR_COLUMNS = {
        "country_id": "PAIS_ID",
        "country_name": "PAIS_NOMBRE",
        "position": "PUESTO",
        "index": "INDICE",
        "weight": "PESO",
        "coverage": "COBERTURA",
    }

    @staticmethod
    def apply_weights(
        tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]] | None
    ) -> dict[str, pd.DataFrame]:
        tables = dict(tables)
        if not weights:
            return tables

        for table, (key, column) in ScenarioManager.WEIGHT_COLUMNS.items():
            overrides = weights.get(table)
            if not overrides:
                continue

            frame = tables[table]
            new_weights = frame[key].map(overrides).fillna(frame[column])
            tables[table] = frame.assign(**{column: new_weights})

        return tables

    @staticmethod
    def radar_sheet(result: dict[str, pd.DataFrame]) -> pd.DataFrame:
        # one row per country: position, index and the 0-100 score of every dimension and variable
        columns = ScenarioManager.RADAR_COLUMNS
        ranking = result["ranking"].rename(columns=columns)[list(columns.values())].round(2)

        dimensions = result["dimension_scores"].pivot(index="country_id", columns="dimension_id", values="score")
        variables = result["variable_scores"].pivot(index="country_id", columns="variable_id", values="score")
        scores = dimensions.join(variables).round(2)

        return ranking.merge(scores, left_on="PAIS_ID", right_index=True, how="left")

    @staticmethod
    def settings_sheet(origin: str, year: int | None) -> pd.DataFrame:
        if year is None:
            year = ScenarioManager.LATEST_YEAR

        return pd.DataFrame(
            {
                "ID": ["ORIGEN", "AÑO", "FECHA_GUARDADO"],
                "VALOR": [origin, year, f"{datetime.now():%Y-%m-%d %H:%M}"],
            }
        )

    @staticmethod
    def build(
        tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]], year: int | None, origin: str
    ) -> bytes:
        # the input sheets carry the weights of the simulation, so the workbook reopens exactly as simulated
        scenario = ScenarioManager.apply_weights(tables, weights)
        result = RadarIndex.calculate(scenario, year)

        report = {
            ExcelDataManager.RADAR_SHEET: ScenarioManager.radar_sheet(result),
            ExcelDataManager.SETTINGS_SHEET: ScenarioManager.settings_sheet(origin, year),
        }
        return ExcelDataManager.to_bytes(scenario, report)
