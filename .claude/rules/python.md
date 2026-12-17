---
paths:
  - "01-src/**"
  - "02-app/**"
---

# Python style

Write code that reads like the code around it.

- `from __future__ import annotations`, type hints, double quotes, lines up to 120 characters.
- One class per file, file name = class name, static methods and named constants. `01-src` has no packages: modules
  import each other by name (`from ExcelDataManager import ExcelDataManager`) and `app.py` puts `01-src` on the path.
- A class docstring says what it is responsible for and why; comments are one short lowercase line that says what or
  why. Never restate the code.
- Paths with `pathlib`, built from `FileManager.DATA_ROOT`; never absolute. No `print` or `logging`.
- Errors the team can fix (a workbook, a file name) are returned or raised with a message in Spanish; the app shows it.
- Views stay thin: they call the classes of `01-src` and draw; no formula or file handling inside a view.
- No automated tests (project rule): validate by running the app and checking a country by hand.
- `uv run ruff check .` and `uv run ruff format --check .` pass.
