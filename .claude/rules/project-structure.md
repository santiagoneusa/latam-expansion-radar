# Project structure and data contract

Read it before creating, moving or renaming a file or folder. The pattern comes from densurbam3: classes by
responsibility (FileManager, ExcelDataManager, ExcelValidator, an index class like its IRS) and thin views that only
orchestrate them. Fewer folders and files is better: no tests, no seed scripts, no fixtures, no subpackages in 1-src.

## Zones

```text
latam-expansion-radar/
├── 0-data/    # sources/<year>/ (raw downloads + fuentes.xlsx, read by people only), scenarios/, validated/
├── 1-src/     # flat: FileManager, ExcelDataManager, ExcelValidator, RadarIndex, ScenarioManager
└── 2-app/     # Streamlit: app.py orchestrates, components/ (panel, charts), views/ (one class per view)
```

- The app reads only `scenarios/` and `validated/`, never `sources/`. There is no ETL: the team builds the workbook by hand.
- `FileManager` is the only place that builds paths and touches files; `ExcelDataManager` the only place that knows the
  Spanish sheet and column names.
- The radar is always calculated on the fly by `RadarIndex`; the `radar` and `configuracion` sheets are written when a
  scenario is saved, as a report, and never read back.
- A workbook is checked by `ExcelValidator` before it is saved (upload) and before it is used (open).

## Naming

- Code, file names and identifiers in English; the workbook (sheets, columns) and every text the user reads in Spanish.
- Workbook: sheets lowercase snake_case (`paises`, `dimensiones`, `variables`, `mediciones`, `radar`, `configuracion`),
  columns UPPERCASE (`PAIS_ID`, `PAIS_NOMBRE`, `AÑO`, `VALOR`), renamed to `country_id`, `year`, `value`… on read.
- One class per file, file name = class name; `*Manager` / `*Validator` for file and data handling (densurbam3),
  `*View` for views, `*Util` for static helpers of the app (`ChartUtil`).
- Folders and data files lowercase snake_case; saved files are sanitized by `FileManager.file_name`.

## Visual identity

- No brand or institution name anywhere (code, UI, README, workbook).
- One blue family for data and interface. In data, paler is less attractive and deeper blue more attractive
  (`#f3f7fc` → `#7eaad8` → `#2f6db3` → `#0b3a75`); controls use `#2f6db3`. Maps and the ranking bars stretch the scale
  between the lowest and highest score shown (Comparar shares one range for both maps); plotly bars, heatmap and
  progress columns use the fixed 0-100 scale. Rank changes are text (▲▼), never color.
- Layout (densurbam3): tabs centered on top (`st.navigation`), then a header row with the view title and the selectors
  (file, year, a primary button to Simulación); each block of content is a bordered card with a bold title. The
  weights have their own tab, Simulación (like densurbam3's Simulaciones), so the other tabs show only results; unsaved
  weights are called "escenario temporal". The file in use is "Seleccionado", with a green badge in Configuración.
- HTML for what widgets cannot do: Jinja2 templates in `2-app/templates` drawn by `HtmlUtil` (`st.html` for cards and
  lists, `st.iframe` for the Leaflet maps of `MapUtil`); shared classes in `2-app/static/app.css`, prefixed `lr-`.
  Templates only draw: colors and numbers are computed in Python (`ChartUtil.color`).
- `2-app/static` is served at `/app/static` (`server.enableStaticServing`); `latam.geojson` holds the borders.
- Palette in `components/ChartUtil.py`, theme in `.streamlit/config.toml`.

## READMEs

The root `README.md` is the map (zones, install, run, views). `0-data/README.md` owns the workbook contract and the
scenario flow; `METHODOLOGY.md` (Spanish) owns the formula, the weight shares, the simulation and the limits. A change to a path, a sheet, a column or the formula updates them in the same change.
