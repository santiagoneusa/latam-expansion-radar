import pandas as pd

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil


class MapUtil:
    """Leaflet map of the countries (templates/map.html), like MapBaseUtil in densurbam3."""

    # 2-app/static is served by streamlit at /app/static (server.enableStaticServing)
    GEOMETRY_URL = "/app/static/latam.geojson"
    HEIGHT = 560

    @staticmethod
    def score_range(scores: pd.Series) -> tuple[float, float]:
        # the colors stretch from the lowest to the highest score shown, so the first and the last are far apart
        low = scores.min()
        high = scores.max()
        if pd.isna(low) or high <= low:
            return ChartUtil.SCORE_RANGE

        return low, high

    @staticmethod
    def country(row: pd.Series, label, low: float, high: float) -> dict:
        if pd.isna(row["score"]):
            color = ChartUtil.NEUTRAL
            label_color = ChartUtil.TEXT
        else:
            share = (row["score"] - low) / (high - low)
            color = ChartUtil.color(share)
            label_color = ChartUtil.TEXT
            if share >= ChartUtil.LIGHT_LABEL_FROM:
                label_color = ChartUtil.WHITE

        if pd.isna(label):
            label = ""

        return {
            "name": row["country_name"],
            "hover": row["hover"],
            "color": color,
            "label": str(label),
            "label_color": label_color,
        }

    @staticmethod
    def render(
        frame: pd.DataFrame,
        title: str,
        labels: pd.Series | None = None,
        height: int = HEIGHT,
        score_range: tuple[float, float] | None = None,
    ) -> None:
        # frame: country_id, country_name, score (nan = no score, drawn in gray), hover
        low, high = score_range or MapUtil.score_range(frame["score"])

        countries = {}
        for row_id, row in frame.iterrows():
            label = None
            if labels is not None:
                label = labels[row_id]
            countries[row["country_id"]] = MapUtil.country(row, label, low, high)

        gradient = []
        for position, color in ChartUtil.SCALE:
            gradient.append(f"{color} {position:.0%}")

        data = {
            "countries": countries,
            "geometry_url": MapUtil.GEOMETRY_URL,
            "context": ChartUtil.PANEL,
            "outline": ChartUtil.TEXT,
        }
        legend = {
            "title": title,
            "low": f"{low:.0f}",
            "high": f"{high:.0f}",
            "gradient": ", ".join(gradient),
        }
        colors = {"text": ChartUtil.TEXT, "soft_text": ChartUtil.SOFT_TEXT}

        HtmlUtil.frame("map.html", height, f"Mapa: {title}", data=data, legend=legend, colors=colors)
