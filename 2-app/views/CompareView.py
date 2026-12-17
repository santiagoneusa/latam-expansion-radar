from collections.abc import Callable
from pathlib import Path

import pandas as pd
import streamlit as st

from FileManager import FileManager
from ScenarioManager import ScenarioManager

from components.ChartUtil import ChartUtil
from components.MapUtil import MapUtil
from components.VariablesPanel import VariablesPanel
from views.RankingView import RankingView


class CompareView:
    """Two scenarios side by side, each with its year; one of them can be the simulation in progress."""

    SIMULATION = VariablesPanel.SIMULATION
    SIDES = ["A", "B"]
    MAP_HEIGHT = 460

    @staticmethod
    def label(item: str) -> str:
        if item == CompareView.SIMULATION:
            return item

        return FileManager.label(Path(item))

    @staticmethod
    def side_names(labels: dict[str, str]) -> dict[str, str]:
        # the same scenario and year on both sides still needs two column names
        if labels["A"] != labels["B"]:
            return labels

        names = {}
        for side, label in labels.items():
            names[side] = f"{label} ({side})"

        return names

    @staticmethod
    def comparison_table(ranking_a: pd.DataFrame, ranking_b: pd.DataFrame, names: dict[str, str]) -> pd.DataFrame:
        side_a = ranking_a[["country_id", "country_name", "position", "index"]]
        side_b = ranking_b[["country_id", "position", "index"]]

        merged = side_a.merge(side_b, on="country_id", suffixes=("_a", "_b"))
        merged = merged.dropna(subset=["index_a", "index_b"], how="all")
        merged = merged.sort_values("position_b", na_position="last")

        return pd.DataFrame(
            {
                "País": merged["country_name"],
                f"Puesto · {names['A']}": merged["position_a"],
                f"Puesto · {names['B']}": merged["position_b"],
                "Cambio": ChartUtil.position_change(merged["position_a"], merged["position_b"]),
                f"Índice · {names['A']}": merged["index_a"],
                f"Índice · {names['B']}": merged["index_b"],
                # adding 0.0 turns -0.0 into 0.0
                "Diferencia": (merged["index_b"] - merged["index_a"]).round(1) + 0.0,
            }
        )

    @staticmethod
    def table_columns(names: dict[str, str]) -> dict:
        columns = {}
        for name in names.values():
            columns[f"Índice · {name}"] = st.column_config.ProgressColumn(
                format="%.1f", min_value=0, max_value=100, color=ChartUtil.BLUE
            )

        columns["Diferencia"] = st.column_config.NumberColumn(format="%+.1f", help=f"{names['B']} menos {names['A']}")
        return columns

    @staticmethod
    def render(
        simulation_weights: dict | None,
        files: list[Path],
        active: Path,
        calculate: Callable[[Path, int | None, dict | None], dict | None],
        file_years: Callable[[Path], list[int]],
    ) -> None:
        simulation = CompareView.SIMULATION

        # the simulation is offered only while it differs from its base
        options = [str(path) for path in files]
        if simulation_weights:
            options.insert(0, simulation)

        # A starts on the base; B on the simulation, or else on another scenario
        defaults = {"A": str(active), "B": str(active)}
        others = [str(path) for path in files if path != active]
        if simulation_weights:
            defaults["B"] = simulation
        elif others:
            defaults["B"] = others[0]

        columns = dict(zip(CompareView.SIDES, st.columns(2, gap="medium")))
        results = {}
        labels = {}

        # scenario and year of each side
        for side in CompareView.SIDES:
            scenario_column, year_column = columns[side].columns([2.2, 1], vertical_alignment="bottom")

            # the simulation is yellow (app.css), so it is never mistaken for a saved scenario
            box = "scenario_box"
            if st.session_state.get(f"compare_{side}", defaults[side]) == simulation and simulation_weights:
                box = "simulation_box"

            choice = scenario_column.container(key=f"{box}_{side}").selectbox(
                f"Escenario {side}",
                options,
                index=options.index(defaults[side]),
                format_func=CompareView.label,
                key=f"compare_{side}",
            )

            path = Path(choice)
            weights = None
            if choice == simulation:
                columns[side].badge(
                    f"Pesos de Simulación sobre «{CompareView.label(str(active))}»",
                    icon=":material/warning:",
                    color="yellow",
                )
                path = active
                weights = simulation_weights

            year_label = year_column.selectbox(
                "Año", [ScenarioManager.LATEST_YEAR, *file_years(path)], key=f"compare_year_{side}_{path.name}"
            )
            year = None
            labels[side] = CompareView.label(choice)
            if year_label != ScenarioManager.LATEST_YEAR:
                year = year_label
                labels[side] += f" · {year}"

            result = calculate(path, year, weights)
            if result is None:
                columns[side].error("Tiene errores. Revísalo en Configuración.")
                return
            results[side] = result

        names = CompareView.side_names(labels)
        if not simulation_weights:
            st.caption("Para comparar una simulación, mueve los pesos en Simulación.")

        # maps, with one color range for both, so the same color means the same index in A and in B
        indexes = pd.concat([results[side]["ranking"]["index"] for side in CompareView.SIDES])
        score_range = MapUtil.score_range(indexes)

        for side in CompareView.SIDES:
            ranking = results[side]["ranking"]
            with columns[side].container(border=True):
                MapUtil.render(
                    RankingView.map_frame(ranking),
                    f"Índice · {names[side]}",
                    ranking["position"].astype("string"),
                    height=CompareView.MAP_HEIGHT,
                    score_range=score_range,
                )
        st.caption("Los dos mapas usan la misma escala de color.")

        # table
        with st.container(border=True):
            st.markdown(f"**{names['A']} vs {names['B']}**")
            st.dataframe(
                CompareView.comparison_table(results["A"]["ranking"], results["B"]["ranking"], names),
                hide_index=True,
                width="stretch",
                column_config=CompareView.table_columns(names),
            )
