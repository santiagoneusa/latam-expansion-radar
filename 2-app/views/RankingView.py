import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil
from components.MapUtil import MapUtil


class RankingView:
    """The whole picture: the map, the leading countries and, on demand, the score of each dimension."""

    TOP = 10

    @staticmethod
    def hover(row: pd.Series) -> str:
        if pd.isna(row["index"]):
            return "Fuera del ranking (peso 0)"

        return f"Puesto {row['position']} · índice {row['index']:.1f}"

    @staticmethod
    def map_frame(ranking: pd.DataFrame) -> pd.DataFrame:
        return ranking.assign(score=ranking["index"], hover=ranking.apply(RankingView.hover, axis=1))

    @staticmethod
    def ranking_rows(rows: pd.DataFrame, baseline: pd.DataFrame, score_range: tuple[float, float]) -> list[dict]:
        before = rows["country_id"].map(baseline.set_index("country_id")["position"])
        changes = ChartUtil.position_change(before, rows["position"])
        low, high = score_range

        items = []
        for row, change in zip(rows.itertuples(), changes):
            items.append(
                {
                    "position": row.position,
                    "name": row.country_name,
                    "index": f"{row.index:.1f}",
                    "width": round(row.index),
                    # the colors of the map, so a country has the same blue in both
                    "color": ChartUtil.color((row.index - low) / (high - low)),
                    "change": change,
                }
            )

        return items

    @staticmethod
    def dimension_summary(result: dict, ranked: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
        names = tables["dimensions"].set_index("dimension_id")["dimension_name"]

        legend = []
        for dimension_id, name in names.items():
            legend.append(f"**{dimension_id}** {name}")
        st.caption(f"Puntaje 0-100. {' · '.join(legend)}.")

        leaders = ranked.head(RankingView.TOP)
        scores = result["dimension_scores"]
        scores = scores[scores["country_id"].isin(leaders["country_id"])]

        summary = scores.pivot(index="country_id", columns="dimension_id", values="score")
        summary = summary.reindex(index=leaders["country_id"], columns=names.index)
        summary = summary.set_axis(leaders["country_name"], axis=0)

        st.plotly_chart(ChartUtil.heatmap_figure(summary, names.to_dict()), width="stretch")

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        ranking = result["ranking"]
        ranked = ranking.dropna(subset=["index"])
        score_range = MapUtil.score_range(ranked["index"])

        map_column, list_column = st.columns([1.8, 1], gap="medium")

        # map
        with map_column.container(border=True):
            st.markdown("**Mapa de atractivo**")
            labels = ranking["position"].astype("string")
            MapUtil.render(RankingView.map_frame(ranking), "Índice de atractivo", labels, score_range=score_range)
            st.caption("Más azul, mejor puesto. El número es el puesto; en gris, los países con peso 0.")

        # ranking
        with list_column.container(border=True, height=MapUtil.HEIGHT + 92):
            st.markdown(f"**Los {RankingView.TOP} primeros**")
            leaders = ranked.head(RankingView.TOP)
            rest = ranked.iloc[RankingView.TOP :]

            HtmlUtil.show("ranking.html", rows=RankingView.ranking_rows(leaders, baseline["ranking"], score_range))
            if not rest.empty:
                with st.expander("Ver el resto"):
                    rows = RankingView.ranking_rows(rest, baseline["ranking"], score_range)
                    HtmlUtil.show("ranking.html", rows=rows)

        # dimensions
        with st.expander("Puntaje por dimensión", icon=":material/grid_view:"):
            RankingView.dimension_summary(result, ranked, tables)
