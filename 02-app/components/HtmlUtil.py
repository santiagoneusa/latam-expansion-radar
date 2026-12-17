from __future__ import annotations

from pathlib import Path

import streamlit as st
from jinja2 import Environment, FileSystemLoader

APP_ROOT = Path(__file__).resolve().parents[1]


class HtmlUtil:
    """Draws the Jinja2 templates of 02-app/templates: cards, the ranking list and the Leaflet maps.

    Streamlit widgets keep the controls and the state; HTML gives the freedom of layout the widgets lack. Values are
    escaped by Jinja2, so a country or variable name from the workbook can never inject HTML.
    """

    TEMPLATES = APP_ROOT / "templates"
    STYLES = APP_ROOT / "static" / "app.css"
    ENVIRONMENT = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True, trim_blocks=True, lstrip_blocks=True)

    @staticmethod
    def render(template: str, **context) -> str:
        return HtmlUtil.ENVIRONMENT.get_template(template).render(**context)

    @staticmethod
    def styles() -> None:
        # once per run, before any template: the classes of static/app.css used by cards and lists
        st.html(HtmlUtil.STYLES)

    @staticmethod
    def show(template: str, **context) -> None:
        st.html(HtmlUtil.render(template, **context))

    @staticmethod
    def frame(template: str, height: int, label: str, **context) -> None:
        # pages with their own scripts (Leaflet) run in an iframe
        st.iframe(HtmlUtil.render(template, **context), height=height, alt=label)
