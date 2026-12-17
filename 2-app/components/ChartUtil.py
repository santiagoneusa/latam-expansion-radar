import pandas as pd
import plotly.graph_objects as go


class ChartUtil:
    """Colors and plotly charts of the app: one blue family, paler is less attractive and deeper blue more."""

    WHITE = "#ffffff"
    PANEL = "#f5f7fa"
    LINE = "#e3e8ef"
    TEXT = "#1b2433"
    SOFT_TEXT = "#5b6577"
    NEUTRAL = "#c3cad5"
    BLUE = "#2f6db3"
    DEEP_BLUE = "#0b3a75"
    SCALE = [[0.0, "#f3f7fc"], [0.25, "#c6daf0"], [0.5, "#7eaad8"], [0.75, BLUE], [1.0, DEEP_BLUE]]
    SCORE_RANGE = (0, 100)

    # above this share of the scale the fill is dark enough for white labels
    LIGHT_LABEL_FROM = 0.6

    # the one exception to the blue family: the gauges of Por país say good or bad, from the bad end to the good one
    GAUGE = ["#e4a49c", "#f1e2b4", "#8cc5a0"]

    # streamlit ships Source Sans 3 as "Source Sans", its default body font
    FONT = '"Source Sans", "Segoe UI", sans-serif'
    ROW_HEIGHT = 26

    @staticmethod
    def _layout(figure: go.Figure, height: int) -> go.Figure:
        figure.update_layout(
            height=height,
            margin=dict(l=0, r=0, t=8, b=0),
            paper_bgcolor=ChartUtil.WHITE,
            plot_bgcolor=ChartUtil.WHITE,
            font=dict(family=ChartUtil.FONT, color=ChartUtil.TEXT, size=13),
            hoverlabel=dict(bgcolor=ChartUtil.WHITE, font_family=ChartUtil.FONT),
        )
        return figure

    @staticmethod
    def step_text(step) -> str:
        # "▲ 2" gained two places, "▼ 1" lost one, "=" kept it; text only, color keeps its single meaning
        if pd.isna(step):
            return ""
        if step == 0:
            return "="
        if step > 0:
            return f"▲ {step}"

        return f"▼ {-step}"

    @staticmethod
    def position_change(before: pd.Series, after: pd.Series) -> pd.Series:
        steps = (before - after).astype("Int64")
        return steps.map(ChartUtil.step_text)

    @staticmethod
    def color(share: float) -> str:
        # share of the scale, 0-1, to its hex color; the HTML maps use it so they match the plotly charts
        share = min(max(share, 0.0), 1.0)

        for (start, low), (end, high) in zip(ChartUtil.SCALE, ChartUtil.SCALE[1:]):
            if share > end:
                continue

            # mix the two colors of this stretch of the scale
            weight = (share - start) / (end - start)
            color = "#"
            for low_part, high_part in zip(bytes.fromhex(low[1:]), bytes.fromhex(high[1:])):
                color += f"{round(low_part + (high_part - low_part) * weight):02x}"
            return color

        return ChartUtil.SCALE[-1][1]

    @staticmethod
    def bar_figure(frame: pd.DataFrame, height: int | None = None) -> go.Figure:
        # frame: label (str, or a two-level list for grouped bars), score, text, hover; drawn top to bottom
        low, high = ChartUtil.SCORE_RANGE

        labels = frame["label"]
        if "group" in frame:
            labels = [frame["group"], frame["label"]]

        figure = go.Figure(
            go.Bar(
                x=frame["score"],
                y=labels,
                orientation="h",
                marker=dict(
                    color=frame["score"],
                    colorscale=ChartUtil.SCALE,
                    cmin=low,
                    cmax=high,
                    line=dict(color=ChartUtil.NEUTRAL, width=0.6),
                ),
                text=frame["text"],
                textposition="outside",
                cliponaxis=False,
                customdata=frame["hover"],
                hovertemplate="%{customdata}<extra></extra>",
            )
        )
        figure.update_xaxes(range=[low, high * 1.25], showgrid=True, gridcolor=ChartUtil.LINE, zeroline=False)
        figure.update_yaxes(autorange="reversed", showgrid=False)
        return ChartUtil._layout(figure, height or 60 + ChartUtil.ROW_HEIGHT * len(frame))

    @staticmethod
    def heatmap_figure(frame: pd.DataFrame, names: dict[str, str]) -> go.Figure:
        # frame: one row per country, one column per dimension id, scores 0-100; the short ids never touch at any
        # width, and names gives the full name for the hover
        low, high = ChartUtil.SCORE_RANGE
        full_names = [[names.get(column, column) for column in frame.columns]] * len(frame)

        figure = go.Figure(
            go.Heatmap(
                z=frame.values,
                x=list(frame.columns),
                customdata=full_names,
                y=frame.index,
                zmin=low,
                zmax=high,
                colorscale=ChartUtil.SCALE,
                showscale=False,
                xgap=2,
                ygap=2,
                texttemplate="%{z:.0f}",
                hovertemplate="<b>%{y}</b><br>%{customdata}: %{z:.1f}<extra></extra>",
            )
        )
        figure.update_xaxes(
            side="top", showgrid=False, tickangle=0, tickfont=dict(size=11), tickvals=list(frame.columns)
        )
        figure.update_yaxes(autorange="reversed", showgrid=False)
        return ChartUtil._layout(figure, 80 + ChartUtil.ROW_HEIGHT * len(frame))
