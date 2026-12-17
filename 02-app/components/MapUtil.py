from __future__ import annotations

import pandas as pd

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil

# 02-app/static is served by streamlit at /app/static (server.enableStaticServing)
GEOMETRY_URL = "/app/static/latam.geojson"
MAP_HEIGHT = 560


class MapUtil:
    """Leaflet choropleth of the radar countries (templates/map.html), like MapBaseUtil in densurbam3.

    The colors stretch from the lowest to the highest score shown, so the first and the last country are far apart;
    two maps that must be compared share one score_range.
    """

    @staticmethod
    def score_range(scores: pd.Series) -> tuple[float, float]:
        low, high = scores.min(), scores.max()
        return (low, high) if pd.notna(low) and high > low else ChartUtil.SCORE_RANGE

    @staticmethod
    def render(
        frame: pd.DataFrame,
        title: str,
        labels: pd.Series | None = None,
        height: int = MAP_HEIGHT,
        score_range: tuple[float, float] | None = None,
    ) -> None:
        # frame: country_id, country_name, score (nan = no score, drawn in neutral), hover
        low, high = score_range or MapUtil.score_range(frame["score"])
        countries = {}
        for row_id, row in frame.iterrows():
            share = None if pd.isna(row["score"]) else (row["score"] - low) / (high - low)
            countries[row["country_id"]] = {
                "name": row["country_name"],
                "hover": row["hover"],
                "color": ChartUtil.NEUTRAL if share is None else ChartUtil.color(share),
                "label": "" if labels is None or pd.isna(labels[row_id]) else str(labels[row_id]),
                "label_color": ChartUtil.WHITE if (share or 0) >= ChartUtil.LIGHT_LABEL_FROM else ChartUtil.TEXT,
            }
        data = {
            "countries": countries,
            "geometry_url": GEOMETRY_URL,
            "context": ChartUtil.PANEL,
            "outline": ChartUtil.TEXT,
        }
        legend = {
            "title": title,
            "low": f"{low:.0f}",
            "high": f"{high:.0f}",
            "gradient": ", ".join(f"{color} {position:.0%}" for position, color in ChartUtil.SCALE),
        }
        colors = {"text": ChartUtil.TEXT, "soft_text": ChartUtil.SOFT_TEXT}
        HtmlUtil.frame("map.html", height, f"Mapa: {title}", data=data, legend=legend, colors=colors)
