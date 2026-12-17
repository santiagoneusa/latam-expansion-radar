# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Streamlit simulator that ranks Latin American countries for expansion from Excel workbooks, with scenarios that can be
saved as new workbooks and compared. Reviewed by an ML engineer, maintained by a non-technical team: keep it
small and plain. The pattern follows densurbam3, another project of the user: classes by responsibility and thin views.

## Rules (read before creating, moving or editing files)

| Topic | Rule |
|---|---|
| Zones, data contract, naming, visual identity, documentation (`docs/`) | `.claude/rules/project-structure.md` |
| Python style | `.claude/rules/python.md` |

Out of scope: tests of any kind, seed or fixture files in the repo, ETL from `0-data/sources`.

## Commands

```powershell
uv sync                                  # install
uv run streamlit run 2-app/app.py       # run the app (from the repo root, so .streamlit/config.toml applies)
uv run black --check . ; uv run flake8 .
```

Dependencies are declared in `pyproject.toml` (`uv add` / `uv remove`); after any change regenerate the pip file with
`uv export --format requirements-txt --no-hashes --no-dev --no-annotate -o requirements.txt`.

Calculate without the UI (from `1-src`):

```powershell
uv run python -c "from FileManager import FileManager as F; from ExcelDataManager import ExcelDataManager as E; from RadarIndex import RadarIndex as R; print(R.calculate(E.to_tables(E.read_sheets(F.default_file())))['ranking'])"
```

## Architecture

- `0-data/scenarios/` holds every workbook (no validated stage: the name says what a scenario is, starting with
  `default.xlsx`, which the app always opens first and lists first); `FileManager.default_file()` returns it, or the
  most recent scenario if it is missing. `sources/<year>/` holds that year's raw downloads and its own `fuentes.xlsx` (sources can change
  between years); the app never reads it.
- Load: `ExcelDataManager.read_sheets` → `ExcelValidator.validate` (list of Spanish errors; an unreadable file is an
  error too) and `ExcelValidator.warnings` (missing data that does not block) → `ExcelDataManager.to_tables`
  (Spanish sheets/columns renamed to `countries`, `dimensions`, `variables`, `measurements`). `app.py` caches this by
  path + mtime.
- Calculate: `ScenarioManager.apply_weights(tables, weights)` with the slider overrides
  (`{"countries"|"dimensions"|"variables": {id: weight}}`), then `RadarIndex.calculate(tables, year)` → `variable_scores`,
  `dimension_scores`, `ranking` (min-max 0-100 with `direction`, weighted means renormalized over present values,
  `index = total × country weight`, every weight 0-1, country weight 0 = out of the ranking; explained for the team in `docs/Calculation-Method.md`).
- Save: `ScenarioManager.build` writes the four input sheets with the scenario weights plus `radar` and `configuracion`
  (report only, never read back) → `FileManager.save(name, …)`, which never overwrites, so the base stays intact.
- `2-app/app.py` runs `st.navigation` (top, centered by `app.css`) with one page function per view, draws the header
  row, fills a module-level `context` dict and then runs the page. Two scenarios live in the session apart from the
  picker widgets (which lose their state on tabs that do not draw them): the **base** (`active_file`, the one
  Simulación edits and Configuración marks "Seleccionado") and the **shown** one (`shown_scenario`, a file or
  `VariablesPanel.SIMULATION`). Ranking/Por variable/Por país pick the shown one, the simulation first and yellow while
  it exists; picking another file keeps the simulation, and with no simulation it becomes the new base. Simulación
  picks the base (changing it starts a new simulation). `VariablesPanel.current` keeps the weights in
  `st.session_state`, the one source of truth: each slider writes to it through `on_change` and is drawn from it, because a hidden slider keeps a stale value in the session; only `SimulationView` draws the
  sliders and the save form. `CompareView` draws its own scenario and year per side, offers the simulation only while
  it differs from the base, and names maps and columns after each side. `ConfigView` changes the base through
  `st.session_state["requested_file"]` + `st.rerun()`, because the header is drawn before it.
- HTML: `HtmlUtil` renders Jinja2 templates (`2-app/templates`); `MapUtil` builds the Leaflet choropleth data
  (colors from `ChartUtil.color`) and shows `map.html` in `st.iframe`, which fetches `/app/static/latam.geojson`.

## Backlog

Pending decision in `RadarIndex.normalize` (`TODO(human)`: score when every country has the same value). Next: fill
`0-data/sources/2026` with the manual downloads listed in its `fuentes.xlsx`. Later: naming pattern of the
workbooks, deleting scenarios from the app, a Leaflet swipe (curtain) map in Comparar, like densurbam3's MapCurtain.
