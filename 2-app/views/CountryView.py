from __future__ import annotations

import pandas as pd
import streamlit as st

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil

HIGHLIGHTS = 3


class CountryView:
    """One country across every variable: where it stands out and where it falls behind, told by its place among the
    countries (gauges), because a min-max score of 99 can hide a middle place when another country is extreme."""

    @staticmethod
    def number(value: float) -> str:
        return f"{value:,.0f}" if abs(value) >= 100 else f"{value:,.2f}".rstrip("0").rstrip(".")

    @staticmethod
    def gauge_rows(country_id: str, variable_scores: pd.DataFrame, variables: pd.DataFrame) -> list[dict]:
        # one gauge per variable of the country, from its best place among the countries to its worst
        info = variables.set_index("variable_id")
        rows = []
        for variable_id, group in variable_scores.groupby("variable_id"):
            if country_id not in set(group["country_id"]):
                continue
            values, value = group["value"], group.loc[group["country_id"] == country_id, "value"].iloc[0]
            higher_better = info.loc[variable_id, "direction"] > 0
            # the bar runs from the lowest value (left) to the highest (right); the arrow sits by place, not by value
            below, count = (values < value).sum() + ((values == value).sum() - 1) / 2, len(values)
            place = int((values > value).sum() if higher_better else (values < value).sum()) + 1
            bad, middle, good = ChartUtil.GAUGE
            low, high = CountryView.number(values.min()), CountryView.number(values.max())
            rows.append(
                {
                    "name": info.loc[variable_id, "variable_name"],
                    "value": CountryView.number(value),
                    "position": round(below / (count - 1) * 100, 1) if count > 1 else 50,
                    "gradient": ", ".join([bad, middle, good] if higher_better else [good, middle, bad]),
                    "left": f"{low} {'peor' if higher_better else 'mejor'}",
                    "right": f"{high} {'mejor' if higher_better else 'peor'}",
                    "rank": f"{place}.º de {count}",
                    "share": (place - 1) / (count - 1) if count > 1 else 0.5,
                }
            )
        return sorted(rows, key=lambda row: row["share"])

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
                    "note": f"de {ranking['index'].notna().sum()} países" if competes else "peso 0: no compite",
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

        gauges = CountryView.gauge_rows(country_id, result["variable_scores"], tables["variables"])
        for title, rows in [("Fortalezas", gauges[:HIGHLIGHTS]), ("Debilidades", gauges[::-1][:HIGHLIGHTS])]:
            with side_column.container(border=True):
                st.markdown(f"**{title}**")
                HtmlUtil.show("gauge.html", rows=rows)
        side_column.caption(
            "La flecha es el puesto del país entre los que tienen el dato; verde es el lado bueno y la marca blanca, "
            "la mediana. Se eligen por puesto, no por puntaje, para que un valor extremo no las deforme."
        )
