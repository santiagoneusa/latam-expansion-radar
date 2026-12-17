from __future__ import annotations

from datetime import datetime

import pandas as pd

from ExcelDataManager import ExcelDataManager
from RadarIndex import RadarIndex


class ScenarioManager:
    """A scenario is a workbook with its own weights. Applies the weights of the sliders on top of the workbook (like
    the SimulationDataManager of densurbam3) and builds the workbook to save: the four input sheets with those weights,
    so it reopens exactly as simulated, plus the radar and configuracion sheets as a readable report."""

    # table -> (key column, weight column) of the weights a scenario can change
    WEIGHT_COLUMNS = {
        "countries": ("country_id", "importance"),
        "dimensions": ("dimension_id", "weight"),
        "variables": ("variable_id", "weight"),
    }
    LATEST_YEAR = "Último disponible"

    @staticmethod
    def apply_weights(
        tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]] | None
    ) -> dict[str, pd.DataFrame]:
        tables = dict(tables)
        for table, (key, column) in ScenarioManager.WEIGHT_COLUMNS.items():
            overrides = (weights or {}).get(table)
            if overrides:
                frame = tables[table]
                tables[table] = frame.assign(**{column: frame[key].map(overrides).fillna(frame[column])})
        return tables

    @staticmethod
    def radar_sheet(result: dict[str, pd.DataFrame]) -> pd.DataFrame:
        # one row per country: position, index and the 0-100 score of every dimension and variable
        ranking = result["ranking"].rename(
            columns={
                "country_id": "PAIS_ID",
                "country_name": "PAIS_NOMBRE",
                "position": "PUESTO",
                "index": "INDICE",
                "importance": "IMPORTANCIA",
                "coverage": "COBERTURA",
            }
        )[["PAIS_ID", "PAIS_NOMBRE", "PUESTO", "INDICE", "IMPORTANCIA", "COBERTURA"]]
        dimensions = result["dimension_scores"].pivot(index="country_id", columns="dimension_id", values="score")
        variables = result["variable_scores"].pivot(index="country_id", columns="variable_id", values="score")
        scores = dimensions.join(variables).round(2)
        return ranking.round(2).merge(scores, left_on="PAIS_ID", right_index=True, how="left")

    @staticmethod
    def settings_sheet(origin: str, year: int | None) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "ID": ["ORIGEN", "AÑO", "FECHA_GUARDADO"],
                "VALOR": [
                    origin,
                    ScenarioManager.LATEST_YEAR if year is None else year,
                    f"{datetime.now():%Y-%m-%d %H:%M}",
                ],
            }
        )

    @staticmethod
    def build(
        tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]], year: int | None, origin: str
    ) -> bytes:
        scenario = ScenarioManager.apply_weights(tables, weights)
        result = RadarIndex.calculate(scenario, year)
        return ExcelDataManager.to_bytes(
            scenario,
            {
                ExcelDataManager.RADAR_SHEET: ScenarioManager.radar_sheet(result),
                ExcelDataManager.SETTINGS_SHEET: ScenarioManager.settings_sheet(origin, year),
            },
        )
