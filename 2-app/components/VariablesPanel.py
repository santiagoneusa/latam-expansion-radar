import pandas as pd
import streamlit as st

from ScenarioManager import ScenarioManager


class VariablesPanel:
    """The weights of the simulation: one slider per dimension, variable and country, kept in the session."""

    # the one name of the unsaved weights, in every selector and badge
    SIMULATION = "Simulación sin guardar"

    WEIGHTS_KEY = "weights"
    WEIGHTS_SOURCE_KEY = "weights_source"
    SLIDER_PREFIX = "slider"

    SLIDER_STEP = 0.05
    WEIGHT_MAX = 1.0

    @staticmethod
    def workbook_weights(tables: dict[str, pd.DataFrame]) -> dict[str, dict[str, float]]:
        weights = {}
        for table, (key, column) in ScenarioManager.WEIGHT_COLUMNS.items():
            weights[table] = tables[table].set_index(key)[column].astype(float).to_dict()

        return weights

    @staticmethod
    def slider_key(table: str, item_id: str) -> str:
        return f"{VariablesPanel.SLIDER_PREFIX}_{table}_{item_id}"

    @staticmethod
    def reset(tables: dict[str, pd.DataFrame]) -> None:
        st.session_state[VariablesPanel.WEIGHTS_KEY] = VariablesPanel.workbook_weights(tables)

    @staticmethod
    def store(table: str, item_id: str) -> None:
        # runs when a slider moves, before the page is drawn again, so every total is already current
        value = st.session_state[VariablesPanel.slider_key(table, item_id)]
        st.session_state[VariablesPanel.WEIGHTS_KEY][table][item_id] = value

    @staticmethod
    def current(tables: dict[str, pd.DataFrame], source: str) -> dict[str, dict[str, float]]:
        if st.session_state.get(VariablesPanel.WEIGHTS_SOURCE_KEY) != source:
            VariablesPanel.reset(tables)
            st.session_state[VariablesPanel.WEIGHTS_SOURCE_KEY] = source

        weights = {}
        for table, values in st.session_state[VariablesPanel.WEIGHTS_KEY].items():
            weights[table] = dict(values)

        return weights

    @staticmethod
    def changed(tables: dict[str, pd.DataFrame], weights: dict[str, dict[str, float]]) -> bool:
        return weights != VariablesPanel.workbook_weights(tables)

    @staticmethod
    def slider(table: str, item_id: str, label: str, help_text: str = "") -> None:
        weights = st.session_state[VariablesPanel.WEIGHTS_KEY][table]
        key = VariablesPanel.slider_key(table, item_id)

        # the weights hold the value, never the slider: a slider hidden by the search or by another tab keeps an old
        # value in the session, so it is set from the weights every time before it is drawn
        st.session_state[key] = weights[item_id]

        st.slider(
            label,
            min_value=0.0,
            max_value=VariablesPanel.WEIGHT_MAX,
            step=VariablesPanel.SLIDER_STEP,
            key=key,
            help=help_text or None,
            on_change=VariablesPanel.store,
            args=(table, item_id),
        )

    @staticmethod
    def matches(text: str, query: str) -> bool:
        return query in text.lower()

    @staticmethod
    def render(tables: dict[str, pd.DataFrame]) -> None:
        weights = st.session_state[VariablesPanel.WEIGHTS_KEY]
        dimensions = tables["dimensions"]
        variables = tables["variables"]
        countries = tables["countries"]

        query = st.text_input("Buscar", placeholder="Variable, dimensión o país").strip().lower()
        st.button("Restablecer pesos", on_click=VariablesPanel.reset, args=(tables,), width="stretch")

        # dimensions and their variables
        total_weight = sum(weights["dimensions"].values()) or 1.0
        for dimension in dimensions.itertuples():
            members = variables[variables["dimension_id"] == dimension.dimension_id]

            # a dimension that does not match shows only its variables that do
            if query and not VariablesPanel.matches(dimension.dimension_name, query):
                members = members[members["variable_name"].str.lower().str.contains(query, regex=False)]
                if members.empty:
                    continue

            with st.expander(f"**{dimension.dimension_name}**", expanded=bool(query)):
                VariablesPanel.slider(
                    "dimensions", dimension.dimension_id, "Peso de la dimensión", dimension.description
                )
                share = weights["dimensions"][dimension.dimension_id] / total_weight
                st.caption(f"Pesa el {share:.0%} del índice.")

                for variable in members.itertuples():
                    help_text = f"{variable.description}  \nFuente: {variable.source}"
                    VariablesPanel.slider("variables", variable.variable_id, variable.variable_name, help_text)

        # countries
        if query:
            countries = countries[countries["country_name"].str.lower().str.contains(query, regex=False)]
        if countries.empty:
            return

        with st.expander("**Peso de los países**", expanded=bool(query)):
            st.caption("0 lo saca del ranking; 1 cuenta completo.")
            for country in countries.itertuples():
                VariablesPanel.slider("countries", country.country_id, country.country_name, country.description)
