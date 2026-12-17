import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.MapUtil import MapUtil


class VariableView:
    """One dimension or one variable across every country: the map and the bars from the best to the worst."""

    WHOLE_DIMENSION = "Toda la dimensión"

    @staticmethod
    def variable_hover(row: pd.Series) -> str:
        return f"Valor {row['value']:,.2f} ({row['year']}) · puntaje {row['score']:.1f}"

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        dimensions = tables["dimensions"].set_index("dimension_id")
        variables = tables["variables"]
        countries = tables["countries"]
        dimension_names = dimensions["dimension_name"]

        # selectors
        dimension_column, variable_column, _ = st.columns([1, 1.4, 1])
        dimension_id = dimension_column.selectbox("Dimensión", dimension_names.index, format_func=dimension_names.get)
        members = variables[variables["dimension_id"] == dimension_id].set_index("variable_id")
        variable_id = variable_column.selectbox(
            "Variable",
            [VariableView.WHOLE_DIMENSION, *members.index],
            format_func=lambda item: members["variable_name"].get(item, item),
        )
        whole_dimension = variable_id == VariableView.WHOLE_DIMENSION

        # scores of the dimension or of the variable
        if whole_dimension:
            title = dimension_names[dimension_id]
            note = dimensions.loc[dimension_id, "description"]
            scores = result["dimension_scores"]
            scores = scores[scores["dimension_id"] == dimension_id]
            scores = scores.assign(
                text=scores["score"].map("{:.0f}".format),
                hover=scores["score"].map("Puntaje {:.1f}".format),
            )
        else:
            variable = members.loc[variable_id]
            title = variable["variable_name"]
            note = f"{variable['description']} · Fuente: {variable['source']}"
            scores = result["variable_scores"]
            scores = scores[scores["variable_id"] == variable_id]
            scores = scores.assign(
                text=scores["value"].map("{:,.2f}".format),
                hover=scores.apply(VariableView.variable_hover, axis=1),
            )

        frame = countries[["country_id", "country_name"]].merge(scores, on="country_id", how="left")
        frame["hover"] = frame["hover"].fillna("Sin dato")

        map_column, bars_column = st.columns([1.8, 1], gap="medium")

        # map
        with map_column.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(note)
            MapUtil.render(frame, "Puntaje (0 peor, 100 mejor)", score_range=ChartUtil.SCORE_RANGE)

            missing = frame.loc[frame["score"].isna(), "country_name"].tolist()
            if missing:
                st.caption(f"Sin dato (en gris): {', '.join(missing)}.")

        # bars
        with bars_column.container(border=True, height=MapUtil.HEIGHT + 130):
            st.markdown("**De mejor a peor**")
            if whole_dimension:
                st.caption("Barra y número: puntaje 0-100.")
            else:
                st.caption("Barra: puntaje 0-100. Número: valor real.")

            bars = frame.dropna(subset=["score"]).sort_values("score", ascending=False)
            st.plotly_chart(ChartUtil.bar_figure(bars.assign(label=bars["country_name"])), width="stretch")
