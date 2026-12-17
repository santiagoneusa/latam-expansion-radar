from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.MapUtil import MapUtil
from FileManager import FileManager
from ScenarioManager import ScenarioManager

TEMPORARY = "Escenario temporal (sin guardar)"


class CompareView:
    """Two scenarios side by side: any saved file (with its own weights) or, when the weights were changed in
    Simulación, the temporary scenario."""

    @staticmethod
    def map_frame(ranking: pd.DataFrame) -> pd.DataFrame:
        hover = ranking.apply(
            lambda row: (
                "Fuera del ranking"
                if pd.isna(row["index"])
                else f"Puesto {row['position']} · índice {row['index']:.1f}"
            ),
            axis=1,
        )
        return ranking.assign(score=ranking["index"], hover=hover)

    @staticmethod
    def comparison_table(ranking_a: pd.DataFrame, ranking_b: pd.DataFrame) -> pd.DataFrame:
        columns = ["country_id", "country_name", "position", "index"]
        merged = ranking_a[columns].merge(ranking_b[columns[0:1] + columns[2:]], on="country_id", suffixes=("_a", "_b"))
        merged = merged.dropna(subset=["index_a", "index_b"], how="all").sort_values("position_b", na_position="last")
        return pd.DataFrame(
            {
                "País": merged["country_name"],
                "Puesto A": merged["position_a"],
                "Puesto B": merged["position_b"],
                "Cambio": ChartUtil.position_change(merged["position_a"], merged["position_b"]),
                "Índice A": merged["index_a"],
                "Índice B": merged["index_b"],
                # adding 0.0 turns -0.0 into 0.0
                "Diferencia": (merged["index_b"] - merged["index_a"]).round(1) + 0.0,
            }
        )

    @staticmethod
    def render(
        temporary_weights: dict | None,
        files: list[Path],
        active: Path,
        calculate: Callable[[Path, int | None, dict | None], dict | None],
        file_years: Callable[[Path], list[int]],
    ) -> None:
        # the temporary scenario (weights of Simulación over the selected file) is offered only while it differs
        paths = [str(path) for path in files]
        options = ([TEMPORARY] if temporary_weights else []) + paths
        others = [path for path in paths if path != str(active)]
        default_b = TEMPORARY if temporary_weights else (others[0] if others else str(active))

        def label(item: str) -> str:
            return item if item == TEMPORARY else FileManager.label(Path(item))

        columns = dict(zip("AB", st.columns(2, gap="medium")))
        results = {}
        for side, default in [("A", str(active)), ("B", default_b)]:
            scenario_column, year_column = columns[side].columns([2.2, 1], vertical_alignment="bottom")
            choice = scenario_column.selectbox(
                f"Escenario {side}", options, index=options.index(default), format_func=label, key=f"compare_{side}"
            )
            path = active if choice == TEMPORARY else Path(choice)
            year_label = year_column.selectbox(
                "Año", [ScenarioManager.LATEST_YEAR, *file_years(path)], key=f"compare_year_{side}_{path.name}"
            )
            year = None if year_label == ScenarioManager.LATEST_YEAR else year_label
            result = calculate(path, year, temporary_weights if choice == TEMPORARY else None)
            if result is None:
                columns[side].error("Ese archivo tiene errores; revísalo en Configuración.")
                return
            results[side] = result
        if not temporary_weights:
            st.caption(
                "Para comparar pesos sin guardarlos, cámbialos en Simulación: aparecerán como escenario temporal."
            )

        # one color range for both maps, so the same color means the same index in A and in B
        score_range = MapUtil.score_range(pd.concat([result["ranking"]["index"] for result in results.values()]))
        for side, result in results.items():
            ranking = result["ranking"]
            with columns[side].container(border=True):
                MapUtil.render(
                    CompareView.map_frame(ranking),
                    f"Índice · escenario {side}",
                    ranking["position"].astype("string"),
                    height=460,
                    score_range=score_range,
                )
        st.caption("Los dos mapas usan la misma escala: el mismo azul es el mismo índice en A y en B.")

        with st.container(border=True):
            st.markdown("**Cómo cambia el ranking de A a B**")
            st.dataframe(
                CompareView.comparison_table(results["A"]["ranking"], results["B"]["ranking"]),
                hide_index=True,
                width="stretch",
                column_config={
                    "Índice A": st.column_config.ProgressColumn(
                        format="%.1f", min_value=0, max_value=100, color=ChartUtil.BLUE
                    ),
                    "Índice B": st.column_config.ProgressColumn(
                        format="%.1f", min_value=0, max_value=100, color=ChartUtil.BLUE
                    ),
                    "Diferencia": st.column_config.NumberColumn(format="%+.1f"),
                },
            )
