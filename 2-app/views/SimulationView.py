from __future__ import annotations

from collections.abc import Callable

import pandas as pd
import streamlit as st

from components.HtmlUtil import HtmlUtil
from components.MapUtil import MapUtil
from components.VariablesPanel import VariablesPanel
from views.RankingView import TOP_RANKING, RankingView


class SimulationView:
    """The weights being edited (the temporary scenario), like the Simulaciones tab of densurbam3: the sliders on the
    left and, on the right, how the ranking moves against the open file and the form that saves it as a scenario."""

    @staticmethod
    def render(
        result: dict, baseline: dict, tables: dict[str, pd.DataFrame], changed: bool, save: Callable[[], None]
    ) -> None:
        weights_column, result_column = st.columns([1.3, 1], gap="medium")
        with weights_column.container(border=True):
            st.markdown("**Pesos**")
            st.caption("Mueve un peso para simular. Las demás pestañas lo muestran como «Simulación sin guardar».")
            VariablesPanel.render(tables)

        with result_column.container(border=True):
            st.markdown(f"**Los {TOP_RANKING} primeros**")
            if changed:
                st.badge(VariablesPanel.SIMULATION, icon=":material/warning:", color="yellow")
            else:
                st.caption("Sin cambios.")
            ranked = result["ranking"].dropna(subset=["index"])
            score_range = MapUtil.score_range(ranked["index"])
            HtmlUtil.show(
                "ranking.html",
                rows=RankingView.ranking_rows(ranked.head(TOP_RANKING), baseline["ranking"], score_range),
            )
            st.caption("▲▼: puestos frente al escenario base.")

        with result_column.container(border=True):
            st.markdown("**Guardar como escenario**")
            st.caption("Crea un Excel nuevo. El escenario base no cambia.")
            save()
