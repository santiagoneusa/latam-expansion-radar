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
            st.caption(
                "Mueve un peso y todas las pestañas se recalculan con él. Los cambios forman un escenario temporal "
                "que no se guarda hasta que le pongas nombre."
            )
            VariablesPanel.render(tables)

        with result_column.container(border=True):
            st.markdown(f"**Así quedan los {TOP_RANKING} primeros**")
            if changed:
                st.badge("Escenario temporal sin guardar", icon=":material/edit:", color="blue")
            else:
                st.caption("Sin cambios: son los pesos del archivo seleccionado.")
            ranked = result["ranking"].dropna(subset=["index"])
            score_range = MapUtil.score_range(ranked["index"])
            HtmlUtil.show(
                "ranking.html",
                rows=RankingView.ranking_rows(ranked.head(TOP_RANKING), baseline["ranking"], score_range),
            )
            st.caption("▲▼ son los puestos que gana o pierde cada país frente a los pesos del archivo.")

        with result_column.container(border=True):
            st.markdown("**Guardar como escenario**")
            st.caption("Crea un Excel nuevo en Escenarios con estos pesos; el archivo seleccionado no cambia.")
            save()
