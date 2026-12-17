import pandas as pd

from components.ChartUtil import ChartUtil
from components.HtmlUtil import HtmlUtil


class ScenarioSummary:
    """Cards above the ranking: who leads, the biggest change of place and how complete the data is."""

    @staticmethod
    def biggest_move(ranking: pd.DataFrame, baseline: pd.DataFrame) -> tuple[str, str]:
        before = ranking["country_id"].map(baseline.set_index("country_id")["position"])
        steps = (before - ranking["position"]).dropna()
        if steps.empty or steps.abs().max() == 0:
            return "Sin cambios", "frente al escenario"

        mover = steps.abs().idxmax()
        arrow = ChartUtil.step_text(int(steps[mover]))
        return ranking.loc[mover, "country_name"], f"{arrow} puestos frente al escenario"

    @staticmethod
    def render(result: dict, baseline: dict) -> None:
        ranking = result["ranking"]
        ranked = ranking.dropna(subset=["index"])
        mover, move = ScenarioSummary.biggest_move(ranked, baseline["ranking"])

        leader = {"label": "Primer lugar", "value": "—", "note": ""}
        if not ranked.empty:
            first = ranked.iloc[0]
            leader["value"] = first["country_name"]
            leader["note"] = f"Índice {first['index']:.1f} de 100"

        cards = [
            leader,
            {"label": "Mayor cambio de puesto", "value": mover, "note": move},
            {
                "label": "Países en el ranking",
                "value": f"{len(ranked)} de {len(ranking)}",
                "note": f"{ranked['coverage'].mean():.0f}% de datos en promedio",
            },
        ]
        HtmlUtil.show("cards.html", cards=cards)
