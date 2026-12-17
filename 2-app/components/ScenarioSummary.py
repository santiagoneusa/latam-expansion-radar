from __future__ import annotations

import pandas as pd

from components.HtmlUtil import HtmlUtil


class ScenarioSummary:
    """Row of headline cards above the ranking: who leads, the biggest move against the weights of the open file
    and how complete the data is. It changes as the weights move."""

    @staticmethod
    def biggest_move(ranking: pd.DataFrame, baseline: pd.DataFrame) -> tuple[str, str]:
        before = ranking["country_id"].map(baseline.set_index("country_id")["position"])
        steps = (before - ranking["position"]).dropna()
        if steps.empty or steps.abs().max() == 0:
            return "Sin cambios", "frente a los pesos del archivo"
        mover = steps.abs().idxmax()
        step = int(steps[mover])
        arrow = f"▲ {step}" if step > 0 else f"▼ {-step}"
        return ranking.loc[mover, "country_name"], f"{arrow} puestos frente a los pesos del archivo"

    @staticmethod
    def render(result: dict, baseline: dict) -> None:
        ranking = result["ranking"]
        ranked = ranking.dropna(subset=["index"])
        mover, move = ScenarioSummary.biggest_move(ranked, baseline["ranking"])
        leader = ranked.iloc[0] if not ranked.empty else None
        cards = [
            {
                "label": "Primer lugar",
                "value": leader["country_name"] if leader is not None else "—",
                "note": f"Índice {leader['index']:.1f} de 100" if leader is not None else "",
            },
            {"label": "Mayor cambio de puesto", "value": mover, "note": move},
            {
                "label": "Países en el ranking",
                "value": f"{len(ranked)} de {len(ranking)}",
                "note": f"datos disponibles: {ranked['coverage'].mean():.0f}% en promedio",
            },
        ]
        HtmlUtil.show("cards.html", cards=cards)
