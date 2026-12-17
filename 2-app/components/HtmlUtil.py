from pathlib import Path

import streamlit as st
from jinja2 import Environment, FileSystemLoader


class HtmlUtil:
    """Draws the Jinja2 templates of 2-app/templates; Jinja2 escapes every value, so a name can never inject HTML."""

    APP_ROOT = Path(__file__).resolve().parents[1]
    TEMPLATES = APP_ROOT / "templates"
    STYLES = APP_ROOT / "static" / "app.css"

    ENVIRONMENT = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True, trim_blocks=True, lstrip_blocks=True)

    @staticmethod
    def render(template: str, **context) -> str:
        return HtmlUtil.ENVIRONMENT.get_template(template).render(**context)

    @staticmethod
    def styles() -> None:
        # once per run, before any template
        st.html(HtmlUtil.STYLES)

    @staticmethod
    def show(template: str, **context) -> None:
        st.html(HtmlUtil.render(template, **context))

    @staticmethod
    def frame(template: str, height: int, label: str, **context) -> None:
        # pages with their own scripts (Leaflet) run in an iframe
        st.iframe(HtmlUtil.render(template, **context), height=height, alt=label)
