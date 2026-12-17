from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.MapUtil import MapUtil
from components.VariablesPanel import VariablesPanel
from FileManager import FileManager
from ScenarioManager import ScenarioManager

SIMULATION = VariablesPanel.SIMULATION


class CompareView:
    """Two scenarios side by side: any saved scenario (with its own weights) or, when the weights were changed in
    Simulación, the simulation in progress. Every map and column says which scenario and year it is."""

    @staticmethod
    def map_frame(ranking: pd.DataFrame) -> pd.DataFrame:
        hover = ranking.apply(
            lambda row: (
                "Fuera del ranking (peso 0)"
                if pd.isna(row["index"])
                else f"Puesto {row['position']} · índice {row['index']:.1f}"
            ),
            axis=1,
        )
        return ranking.assign(score=ranking["index"], hover=hover)

    @staticmethod
    def side_names(labels: dict[str, str]) -> dict[str, str]:
        # the same scenario and year on both sides still needs two column names
        if labels["A"] == labels["B"]:
            return {side: f"{label} ({side})" for side, label in labels.items()}
        return labels

    @staticmethod
    def comparison_table(ranking_a: pd.DataFrame, ranking_b: pd.DataFrame, names: dict[str, str]) -> pd.DataFrame:
        columns = ["country_id", "country_name", "position", "index"]
        merged = ranking_a[columns].merge(ranking_b[columns[0:1] + columns[2:]], on="country_id", suffixes=("_a", "_b"))
        merged = merged.dropna(subset=["index_a", "index_b"], how="all").sort_values("position_b", na_position="last")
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
    def render(
        simulation_weights: dict | None,
        files: list[Path],
        active: Path,
        calculate: Callable[[Path, int | None, dict | None], dict | None],
        file_years: Callable[[Path], list[int]],
    ) -> None:
        # the simulation in progress (weights of Simulación over its base scenario) is offered only while it differs
        paths = [str(path) for path in files]
        options = ([SIMULATION] if simulation_weights else []) + paths
        others = [path for path in paths if path != str(active)]
        default_b = SIMULATION if simulation_weights else (others[0] if others else str(active))

        def label(item: str) -> str:
            return item if item == SIMULATION else FileManager.label(Path(item))

        columns = dict(zip("AB", st.columns(2, gap="medium")))
        results, labels = {}, {}
        for side, default in [("A", str(active)), ("B", default_b)]:
            scenario_column, year_column = columns[side].columns([2.2, 1], vertical_alignment="bottom")
            # the box of the simulation is yellow (app.css), so it is never mistaken for a saved scenario
            picked = st.session_state.get(f"compare_{side}", default)
            box = "simulation_box" if picked == SIMULATION and simulation_weights else "scenario_box"
            choice = scenario_column.container(key=f"{box}_{side}").selectbox(
                f"Escenario {side}", options, index=options.index(default), format_func=label, key=f"compare_{side}"
            )
            if choice == SIMULATION:
                columns[side].badge(
                    f"Pesos de Simulación sobre «{label(str(active))}»",
                    icon=":material/warning:",
                    color="yellow",
                )
            path = active if choice == SIMULATION else Path(choice)
            year_label = year_column.selectbox(
                "Año", [ScenarioManager.LATEST_YEAR, *file_years(path)], key=f"compare_year_{side}_{path.name}"
            )
            year = None if year_label == ScenarioManager.LATEST_YEAR else year_label
            result = calculate(path, year, simulation_weights if choice == SIMULATION else None)
            if result is None:
                columns[side].error("Tiene errores. Revísalo en Configuración.")
                return
            results[side] = result
            labels[side] = label(choice) if year is None else f"{label(choice)} · {year}"
        names = CompareView.side_names(labels)
        if not simulation_weights:
            st.caption("Para comparar una simulación, mueve los pesos en Simulación.")

        # one color range for both maps, so the same color means the same index in A and in B
        score_range = MapUtil.score_range(pd.concat([result["ranking"]["index"] for result in results.values()]))
        for side, result in results.items():
            ranking = result["ranking"]
            with columns[side].container(border=True):
                MapUtil.render(
                    CompareView.map_frame(ranking),
                    f"Índice · {names[side]}",
                    ranking["position"].astype("string"),
                    height=460,
                    score_range=score_range,
                )
        st.caption("Los dos mapas usan la misma escala de color.")

        with st.container(border=True):
            st.markdown(f"**{names['A']} vs {names['B']}**")
            st.dataframe(
                CompareView.comparison_table(results["A"]["ranking"], results["B"]["ranking"], names),
                hide_index=True,
                width="stretch",
                column_config={
                    **{
                        f"Índice · {name}": st.column_config.ProgressColumn(
                            format="%.1f", min_value=0, max_value=100, color=ChartUtil.BLUE
                        )
                        for name in names.values()
                    },
                    "Diferencia": st.column_config.NumberColumn(
                        format="%+.1f", help=f"{names['B']} menos {names['A']}"
                    ),
                },
            )
