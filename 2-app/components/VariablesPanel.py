from __future__ import annotations

import pandas as pd
import streamlit as st

# table -> (key column, name column, weight column)
WEIGHT_TABLES = {
    "countries": ("country_id", "country_name", "weight"),
    "dimensions": ("dimension_id", "dimension_name", "weight"),
    "variables": ("variable_id", "variable_name", "weight"),
}
WEIGHTS_KEY = "weights"
WEIGHTS_SOURCE_KEY = "weights_source"
SLIDER_PREFIX = "slider"
SLIDER_STEP = 0.05
WEIGHT_MAX = 1.0


class VariablesPanel:
    """Weights of the Simulación tab: the dimensions, their variables and the countries, with a slider per weight.

    The weights start as those of the base scenario and live in the session, so they survive the search filter and
    the change of tab; once they differ from the base they are the simulation in progress, which every tab can show.
    """

    # the one name of the unsaved weights, in every selector and badge
    SIMULATION = "Simulación sin guardar"

    @staticmethod
    def workbook_weights(tables: dict[str, pd.DataFrame]) -> dict[str, dict[str, float]]:
        return {
            table: tables[table].set_index(key)[column].astype(float).to_dict()
            for table, (key, _, column) in WEIGHT_TABLES.items()
        }

    @staticmethod
    def slider_key(table: str, item_id: str) -> str:
        return f"{SLIDER_PREFIX}_{table}_{item_id}"

    @staticmethod
    def reset(tables: dict[str, pd.DataFrame]) -> None:
        weights = VariablesPanel.workbook_weights(tables)
        st.session_state[WEIGHTS_KEY] = weights
        # a slider keeps the value the browser sends back unless its key is assigned; deleting the key is not enough
        for table, values in weights.items():
            for item_id, value in values.items():
                st.session_state[VariablesPanel.slider_key(table, item_id)] = value

    @staticmethod
    def sync() -> None:
        # a moved slider is already in the session before it is drawn again; read it first so totals are current
        for table, values in st.session_state[WEIGHTS_KEY].items():
            for item_id in values:
                key = VariablesPanel.slider_key(table, item_id)
                if key in st.session_state:
                    values[item_id] = st.session_state[key]

    @staticmethod
    def slider(table: str, item_id: str, label: str, help_text: str = "") -> None:
        weights = st.session_state[WEIGHTS_KEY][table]
        key = VariablesPanel.slider_key(table, item_id)
        # the session holds the value (a slider hidden by the search or another tab loses its own state)
        if key not in st.session_state:
            st.session_state[key] = weights[item_id]
        weights[item_id] = st.slider(
            label,
            min_value=0.0,
            max_value=WEIGHT_MAX,
            step=SLIDER_STEP,
            key=key,
            help=help_text or None,
        )

    @staticmethod
    def current(tables: dict[str, pd.DataFrame], source: str) -> dict[str, dict[str, float]]:
        # a new or changed file starts again from its own weights
        if st.session_state.get(WEIGHTS_SOURCE_KEY) != source:
            VariablesPanel.reset(tables)
            st.session_state[WEIGHTS_SOURCE_KEY] = source
        VariablesPanel.sync()
        return {table: dict(values) for table, values in st.session_state[WEIGHTS_KEY].items()}

    @staticmethod
    def changed(tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]]) -> bool:
        return weights != VariablesPanel.workbook_weights(tables)

    @staticmethod
    def render(tables: dict[str, pd.DataFrame]) -> None:
        weights = st.session_state[WEIGHTS_KEY]

        query = st.text_input("Buscar", placeholder="Variable, dimensión o país").strip().lower()
        st.button("Restablecer pesos", on_click=VariablesPanel.reset, args=(tables,), width="stretch")

        dimensions, variables, countries = tables["dimensions"], tables["variables"], tables["countries"]
        total_weight = sum(weights["dimensions"].values()) or 1.0
        for dimension in dimensions.itertuples():
            dimension_id = dimension.dimension_id
            members = variables[variables["dimension_id"] == dimension_id]
            if query and query not in dimension.dimension_name.lower():
                members = members[members["variable_name"].str.lower().str.contains(query, regex=False)]
                if members.empty:
                    continue
            with st.expander(f"**{dimension.dimension_name}**", expanded=bool(query)):
                VariablesPanel.slider("dimensions", dimension_id, "Peso de la dimensión", dimension.description)
                share = weights["dimensions"][dimension_id] / total_weight
                st.caption(f"Pesa el {share:.0%} del índice.")
                for variable in members.itertuples():
                    VariablesPanel.slider(
                        "variables",
                        variable.variable_id,
                        variable.variable_name,
                        f"{variable.description}  \nFuente: {variable.source}",
                    )

        if query:
            countries = countries[countries["country_name"].str.lower().str.contains(query, regex=False)]
        if not countries.empty:
            with st.expander("**Peso de los países**", expanded=bool(query)):
                st.caption("0 lo saca del ranking; 1 cuenta completo.")
                for country in countries.itertuples():
                    VariablesPanel.slider(
                        "countries",
                        country.country_id,
                        country.country_name,
                        country.description,
                    )
