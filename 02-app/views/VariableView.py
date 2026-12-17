from __future__ import annotations

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.MapUtil import MAP_HEIGHT, MapUtil

WHOLE_DIMENSION = "Toda la dimensión"


class VariableView:
    """One dimension or one variable across every country: map and bars from the best to the worst."""

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        dimensions, variables, countries = tables["dimensions"], tables["variables"], tables["countries"]
        dimension_names = dimensions.set_index("dimension_id")["dimension_name"]

        pick_dimension, pick_variable, _ = st.columns([1, 1.4, 1])
        dimension_id = pick_dimension.selectbox("Dimensión", dimension_names.index, format_func=dimension_names.get)
        members = variables[variables["dimension_id"] == dimension_id].set_index("variable_id")
        variable_id = pick_variable.selectbox(
            "Variable",
            [WHOLE_DIMENSION, *members.index],
            format_func=lambda item: members["variable_name"].get(item, item),
        )

        if variable_id == WHOLE_DIMENSION:
            title = dimension_names[dimension_id]
            note = dimensions.set_index("dimension_id").loc[dimension_id, "description"]
            scores = result["dimension_scores"].query("dimension_id == @dimension_id")
            scores = scores.assign(text=scores["score"].map("{:.0f}".format))
            scores = scores.assign(hover=scores["score"].map("Puntaje {:.1f}".format))
        else:
            variable = members.loc[variable_id]
            title = variable["variable_name"]
            note = f"{variable['description']} · Fuente: {variable['source']}"
            scores = result["variable_scores"].query("variable_id == @variable_id")
            scores = scores.assign(
                text=scores["value"].map("{:,.2f}".format),
                hover=scores.apply(
                    lambda row: f"Valor {row['value']:,.2f} ({row['year']}) · puntaje {row['score']:.1f}", axis=1
                ),
            )

        frame = countries[["country_id", "country_name"]].merge(scores, on="country_id", how="left")
        frame["hover"] = frame["hover"].fillna("Sin dato")

        map_column, bars_column = st.columns([1.8, 1], gap="medium")
        with map_column.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(note)
            MapUtil.render(frame, "Puntaje (0 peor · 100 mejor)", score_range=ChartUtil.SCORE_RANGE)
            missing = frame.loc[frame["score"].isna(), "country_name"].tolist()
            if missing:
                st.caption(f"Sin dato (en gris): {', '.join(missing)}.")

        with bars_column.container(border=True, height=MAP_HEIGHT + 130):
            st.markdown("**De mejor a peor**")
            st.caption(
                "La barra y el número son el puntaje 0-100."
                if variable_id == WHOLE_DIMENSION
                else "La barra es el puntaje 0-100; el número, el valor original de la variable."
            )
            bars = frame.dropna(subset=["score"]).sort_values("score", ascending=False)
            st.plotly_chart(ChartUtil.bar_figure(bars.assign(label=bars["country_name"])), width="stretch")
