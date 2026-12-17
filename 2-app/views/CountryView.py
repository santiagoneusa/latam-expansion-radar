from __future__ import annotations

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil

HIGHLIGHTS = 3


class CountryView:
    """One country across every variable: where it stands out and where it falls behind."""

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        ranking = result["ranking"]
        names = ranking.set_index("country_id")["country_name"]

        pick_country, _ = st.columns([1, 2.4])
        country_id = pick_country.selectbox("País", names.index, format_func=names.get)
        scores = (
            result["variable_scores"]
            .query("country_id == @country_id")
            .merge(tables["variables"][["variable_id", "variable_name"]], on="variable_id")
            .merge(tables["dimensions"][["dimension_id", "dimension_name"]], on="dimension_id")
        )
        order = tables["dimensions"]["dimension_id"].tolist()
        scores = scores.assign(order=scores["dimension_id"].map(order.index)).sort_values(
            ["order", "score"], ascending=[True, False]
        )

        row = ranking.set_index("country_id").loc[country_id]
        competes = pd.notna(row["index"])
        HtmlUtil.show(
            "cards.html",
            cards=[
                {
                    "label": "Puesto",
                    "value": int(row["position"]) if competes else "—",
                    "note": f"de {ranking['index'].notna().sum()} países" if competes else "importancia 0: no compite",
                },
                {"label": "Índice", "value": f"{row['index']:.1f}" if competes else "—", "note": "de 0 a 100"},
                {"label": "Datos disponibles", "value": f"{row['coverage']:.0f}%", "note": "del modelo con dato"},
            ],
        )

        variables_column, side_column = st.columns([1.6, 1], gap="medium")
        with variables_column.container(border=True):
            st.markdown(f"**{names[country_id]}: todas las variables**")
            st.caption("Puntaje 0-100 frente a los demás países, agrupado por dimensión.")
            bars = scores.assign(
                group=scores["dimension_name"],
                label=scores["variable_name"],
                text=scores["score"].map("{:.0f}".format),
                hover=scores.apply(
                    lambda item: (
                        f"{item['variable_name']}<br>Valor {item['value']:,.2f} ({item['year']}) "
                        f"· puntaje {item['score']:.1f}"
                    ),
                    axis=1,
                ),
            )
            st.plotly_chart(ChartUtil.bar_figure(bars), width="stretch")
            missing = (
                tables["variables"]
                .loc[~tables["variables"]["variable_id"].isin(scores["variable_id"]), "variable_name"]
                .tolist()
            )
            if missing:
                st.caption(f"Sin dato: {', '.join(missing)}.")

        with side_column.container(border=True):
            st.markdown("**Por dimensión**")
            dimension_scores = (
                result["dimension_scores"]
                .query("country_id == @country_id")
                .merge(tables["dimensions"][["dimension_id", "dimension_name"]], on="dimension_id")
                .sort_values("score", ascending=False)
            )
            st.plotly_chart(
                ChartUtil.bar_figure(
                    dimension_scores.assign(
                        label=dimension_scores["dimension_name"],
                        text=dimension_scores["score"].map("{:.0f}".format),
                        hover=dimension_scores["score"].map("Puntaje {:.1f}".format),
                    )
                ),
                width="stretch",
            )

        with side_column.container(border=True):
            best, worst = st.columns(2)
            best.markdown("**Fortalezas**")
            for variable in scores.nlargest(HIGHLIGHTS, "score").itertuples():
                best.caption(f"{variable.variable_name} · {variable.score:.0f}")
            worst.markdown("**Debilidades**")
            for variable in scores.nsmallest(HIGHLIGHTS, "score").itertuples():
                worst.caption(f"{variable.variable_name} · {variable.score:.0f}")
