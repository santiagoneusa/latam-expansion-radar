from collections.abc import Callable

import pandas as pd
import streamlit as st

from components.HtmlUtil import HtmlUtil
from components.MapUtil import MapUtil
from components.VariablesPanel import VariablesPanel
from views.RankingView import RankingView


class SimulationView:
    """The weights being simulated (like the Simulaciones tab of densurbam3): sliders, top ten and the save form."""

    @staticmethod
    def render(
        result: dict, baseline: dict, tables: dict[str, pd.DataFrame], changed: bool, save: Callable[[], None]
    ) -> None:
        weights_column, result_column = st.columns([1.3, 1], gap="medium")

        # weights
        with weights_column.container(border=True):
            st.markdown("**Pesos**")
            st.caption("Mueve un peso para simular. Las demás pestañas lo muestran como «Simulación sin guardar».")
            VariablesPanel.render(tables)

        # top ten
        with result_column.container(border=True):
            st.markdown(f"**Los {RankingView.TOP} primeros**")
            if changed:
                st.badge(VariablesPanel.SIMULATION, icon=":material/warning:", color="yellow")
            else:
                st.caption("Sin cambios.")

            ranked = result["ranking"].dropna(subset=["index"])
            score_range = MapUtil.score_range(ranked["index"])
            rows = RankingView.ranking_rows(ranked.head(RankingView.TOP), baseline["ranking"], score_range)
            HtmlUtil.show("ranking.html", rows=rows)
            st.caption("▲▼: puestos frente al escenario base.")

        # save
        with result_column.container(border=True):
            st.markdown("**Guardar como escenario**")
            st.caption("Crea un Excel nuevo. El escenario base no cambia.")
            save()
