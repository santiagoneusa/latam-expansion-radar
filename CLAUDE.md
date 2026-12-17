# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Streamlit simulator that ranks Latin American countries for expansion from Excel workbooks, with scenarios that can be
saved, compared and promoted to validated. Reviewed by an ML engineer, maintained by a non-technical team: keep it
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
uv run ruff check . ; uv run ruff format --check .
```

Dependencies are declared in `pyproject.toml` (`uv add` / `uv remove`); after any change regenerate the pip file with
`uv export --format requirements-txt --no-hashes --no-dev --no-annotate -o requirements.txt`.

Calculate without the UI (from `1-src`):

```powershell
uv run python -c "from FileManager import FileManager as F; from ExcelDataManager import ExcelDataManager as E; from RadarIndex import RadarIndex as R; print(R.calculate(E.to_tables(E.read_sheets(F.default_file())))['ranking'])"
```

## Architecture

- `0-data/validated/` and `0-data/scenarios/` hold workbooks; `FileManager.default_file()` is the most recent
  validated one. `sources/<year>/` holds that year's raw downloads and its own `fuentes.xlsx` (sources can change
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
  (report only, never read back) → `FileManager.save(SCENARIOS, …)`. `FileManager.promote` copies a scenario to validated.
- `2-app/app.py` runs `st.navigation` (top, centered by `app.css`) with one page function per view, draws the header
  row (file, year, a button to Simulación that reads "Escenario temporal sin guardar" when the weights differ from the
  file), fills a module-level `context` dict and then runs the page. `VariablesPanel.current` keeps the weights in
  `st.session_state` (synced from slider keys) so every tab uses them; only `SimulationView` draws the sliders and the
  save form. `CompareView` draws its own file and year per side (the header skips them there; the selected file lives
  in `active_file`, apart from the picker widget) and offers the temporary scenario only while it differs from the
  file. `ConfigView` changes the selected file through `st.session_state["requested_file"]` + `st.rerun()`, because
  the file picker is drawn before it.
- HTML: `HtmlUtil` renders Jinja2 templates (`2-app/templates`); `MapUtil` builds the Leaflet choropleth data
  (colors from `ChartUtil.color`) and shows `map.html` in `st.iframe`, which fetches `/app/static/latam.geojson`.

## Backlog

Pending decision in `RadarIndex.normalize` (`TODO(human)`: score when every country has the same value). Next: fill
`0-data/sources/2026` with the manual downloads listed in its `fuentes.xlsx`. Later: naming pattern of the
workbooks, deleting scenarios from the app, a Leaflet swipe (curtain) map in Comparar, like densurbam3's MapCurtain.
