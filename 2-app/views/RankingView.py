from __future__ import annotations

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil
from components.MapUtil import MAP_HEIGHT, MapUtil

TOP_RANKING = 10


class RankingView:
    """The whole picture: attractiveness map, the leading countries with their change against the weights of the
    open file and, on demand, the score of each dimension."""

    @staticmethod
    def map_frame(ranking: pd.DataFrame) -> pd.DataFrame:
        hover = ranking.apply(
            lambda row: (
                "Fuera del ranking (importancia 0)"
                if pd.isna(row["index"])
                else f"Puesto {row['position']} · índice {row['index']:.1f}"
            ),
            axis=1,
        )
        return ranking.assign(score=ranking["index"], hover=hover)

    @staticmethod
    def ranking_rows(rows: pd.DataFrame, baseline: pd.DataFrame, score_range: tuple[float, float]) -> list[dict]:
        # the bars use the colors of the map, so a country has the same blue in both
        before = rows["country_id"].map(baseline.set_index("country_id")["position"])
        changes = ChartUtil.position_change(before, rows["position"])
        low, high = score_range
        return [
            {
                "position": row.position,
                "name": row.country_name,
                "index": f"{row.index:.1f}",
                "width": round(row.index),
                "color": ChartUtil.color((row.index - low) / (high - low)),
                "change": change,
            }
            for row, change in zip(rows.itertuples(), changes)
        ]

    @staticmethod
    def dimension_summary(result: dict, ranked: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
        names = tables["dimensions"].set_index("dimension_id")["dimension_name"]
        legend = " · ".join(f"**{dimension_id}** {name}" for dimension_id, name in names.items())
        st.caption(f"Puntaje 0-100 de cada dimensión en los {TOP_RANKING} primeros. {legend}.")
        leaders = ranked.head(TOP_RANKING)
        scores = result["dimension_scores"]
        summary = (
            scores[scores["country_id"].isin(leaders["country_id"])]
            .pivot(index="country_id", columns="dimension_id", values="score")
            .reindex(index=leaders["country_id"], columns=names.index)
            .set_axis(leaders["country_name"], axis=0)
        )
        st.plotly_chart(ChartUtil.heatmap_figure(summary, names.to_dict()), width="stretch")

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        ranking = result["ranking"]
        ranked = ranking.dropna(subset=["index"])
        score_range = MapUtil.score_range(ranked["index"])
        map_column, list_column = st.columns([1.8, 1], gap="medium")

        with map_column.container(border=True):
            st.markdown("**Mapa de atractivo**")
            labels = ranking["position"].astype("string")
            MapUtil.render(RankingView.map_frame(ranking), "Índice de atractivo", labels, score_range=score_range)
            st.caption(
                "Más azul, más atractivo. Los colores van del último al primero del ranking; el número es el puesto "
                "y en gris quedan los países con importancia 0."
            )

        with list_column.container(border=True, height=MAP_HEIGHT + 92):
            st.markdown(f"**Los {TOP_RANKING} primeros**")
            leaders, rest = ranked.head(TOP_RANKING), ranked.iloc[TOP_RANKING:]
            HtmlUtil.show("ranking.html", rows=RankingView.ranking_rows(leaders, baseline["ranking"], score_range))
            if not rest.empty:
                with st.expander("Ver el resto del ranking"):
                    HtmlUtil.show("ranking.html", rows=RankingView.ranking_rows(rest, baseline["ranking"], score_range))

        with st.expander("Puntaje por dimensión de los primeros", icon=":material/grid_view:"):
            RankingView.dimension_summary(result, ranked, tables)
