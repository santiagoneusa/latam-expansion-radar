import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil


class CountryView:
    """One country across every variable, with its strengths and weaknesses told by its place among the countries."""

    HIGHLIGHTS = 3

    @staticmethod
    def number(value: float) -> str:
        if abs(value) >= 100:
            return f"{value:,.0f}"

        return f"{value:,.2f}".rstrip("0").rstrip(".")

    @staticmethod
    def gauge(name: str, values: pd.Series, value: float, higher_better: bool) -> dict:
        count = len(values)
        place = int((values > value).sum() if higher_better else (values < value).sum()) + 1

        # the bar runs from the lowest value (left) to the highest (right); the arrow sits by place, not by value
        below = (values < value).sum() + ((values == value).sum() - 1) / 2
        position = 50
        share = 0.5
        if count > 1:
            position = round(below / (count - 1) * 100, 1)
            share = (place - 1) / (count - 1)

        bad, middle, good = ChartUtil.GAUGE
        low = CountryView.number(values.min())
        high = CountryView.number(values.max())
        if higher_better:
            gradient = [bad, middle, good]
            left, right = f"{low} peor", f"{high} mejor"
        else:
            gradient = [good, middle, bad]
            left, right = f"{low} mejor", f"{high} peor"

        return {
            "name": name,
            "value": CountryView.number(value),
            "position": position,
            "gradient": ", ".join(gradient),
            "left": left,
            "right": right,
            "rank": f"{place}.º de {count}",
            "share": share,
        }

    @staticmethod
    def gauge_rows(country_id: str, variable_scores: pd.DataFrame, variables: pd.DataFrame) -> list[dict]:
        # one gauge per variable of the country, from its best place among the countries to its worst
        info = variables.set_index("variable_id")

        rows = []
        for variable_id, group in variable_scores.groupby("variable_id"):
            if country_id not in set(group["country_id"]):
                continue

            value = group.loc[group["country_id"] == country_id, "value"].iloc[0]
            higher_better = info.loc[variable_id, "direction"] > 0
            name = info.loc[variable_id, "variable_name"]
            rows.append(CountryView.gauge(name, group["value"], value, higher_better))

        return sorted(rows, key=lambda row: row["share"])

    @staticmethod
    def cards(ranking: pd.DataFrame, country_id: str) -> list[dict]:
        row = ranking.set_index("country_id").loc[country_id]
        if pd.isna(row["index"]):
            position = {"label": "Puesto", "value": "—", "note": "peso 0: no compite"}
            index = {"label": "Índice", "value": "—", "note": "de 0 a 100"}
        else:
            competing = ranking["index"].notna().sum()
            position = {"label": "Puesto", "value": int(row["position"]), "note": f"de {competing} países"}
            index = {"label": "Índice", "value": f"{row['index']:.1f}", "note": "de 0 a 100"}

        coverage = {"label": "Datos disponibles", "value": f"{row['coverage']:.0f}%", "note": "del modelo"}
        return [position, index, coverage]

    @staticmethod
    def variable_hover(row: pd.Series) -> str:
        return f"{row['variable_name']}<br>Valor {row['value']:,.2f} ({row['year']}) · puntaje {row['score']:.1f}"

    @staticmethod
    def render(result: dict, baseline: dict, tables: dict[str, pd.DataFrame]) -> None:
        ranking = result["ranking"]
        names = ranking.set_index("country_id")["country_name"]
        variables = tables["variables"]
        dimensions = tables["dimensions"]

        country_column, _ = st.columns([1, 2.4])
        country_id = country_column.selectbox("País", names.index, format_func=names.get)

        HtmlUtil.show("cards.html", cards=CountryView.cards(ranking, country_id))

        # scores of the country, by dimension in the order of the workbook and from best to worst
        scores = result["variable_scores"]
        scores = scores[scores["country_id"] == country_id]
        scores = scores.merge(variables[["variable_id", "variable_name"]], on="variable_id")
        scores = scores.merge(dimensions[["dimension_id", "dimension_name"]], on="dimension_id")
        order = dimensions["dimension_id"].tolist()
        scores = scores.assign(order=scores["dimension_id"].map(order.index))
        scores = scores.sort_values(["order", "score"], ascending=[True, False])

        variables_column, side_column = st.columns([1.6, 1], gap="medium")

        # variables
        with variables_column.container(border=True):
            st.markdown(f"**{names[country_id]}: variables**")
            st.caption("Puntaje 0-100 frente a los demás países.")
            bars = scores.assign(
                group=scores["dimension_name"],
                label=scores["variable_name"],
                text=scores["score"].map("{:.0f}".format),
                hover=scores.apply(CountryView.variable_hover, axis=1),
            )
            st.plotly_chart(ChartUtil.bar_figure(bars), width="stretch")

            missing = variables.loc[~variables["variable_id"].isin(scores["variable_id"]), "variable_name"].tolist()
            if missing:
                st.caption(f"Sin dato: {', '.join(missing)}.")

        # dimensions
        with side_column.container(border=True):
            st.markdown("**Por dimensión**")
            dimension_scores = result["dimension_scores"]
            dimension_scores = dimension_scores[dimension_scores["country_id"] == country_id]
            dimension_scores = dimension_scores.merge(dimensions[["dimension_id", "dimension_name"]], on="dimension_id")
            dimension_scores = dimension_scores.sort_values("score", ascending=False)
            bars = dimension_scores.assign(
                label=dimension_scores["dimension_name"],
                text=dimension_scores["score"].map("{:.0f}".format),
                hover=dimension_scores["score"].map("Puntaje {:.1f}".format),
            )
            st.plotly_chart(ChartUtil.bar_figure(bars), width="stretch")

        # strengths and weaknesses
        gauges = CountryView.gauge_rows(country_id, result["variable_scores"], variables)
        highlights = {
            "Fortalezas": gauges[: CountryView.HIGHLIGHTS],
            "Debilidades": gauges[::-1][: CountryView.HIGHLIGHTS],
        }
        for title, rows in highlights.items():
            with side_column.container(border=True):
                st.markdown(f"**{title}**")
                HtmlUtil.show("gauge.html", rows=rows)

        side_column.caption("Flecha: puesto del país. Verde: lado bueno. Marca blanca: mediana.")
