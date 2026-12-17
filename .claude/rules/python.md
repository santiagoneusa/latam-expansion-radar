---
paths:
  - "1-src/**"
  - "2-app/**"
---

# Python style

The code is read by a non-technical team: plain, airy and close to densurbam3. The same rules, in Spanish and with
examples, are in `docs/Best-Practices.md`.

## Files and classes

- One class per file, file name = class name, static methods. `1-src` has no packages: modules import each other by
  name (`from ExcelDataManager import ExcelDataManager`) and `app.py` puts `1-src` on the path.
- Constants are UPPERCASE class attributes at the top of the class, one idea per line, grouped with a blank line.
  No module-level constants, except the session keys of `app.py`, which has no class.
- Imports in three blocks separated by a blank line: (1) standard library and external libraries, (2) classes of
  `1-src`, (3) `components` and `views` of the app. No `from __future__ import annotations` (Python 3.12 reads
  `str | None`).

## Inside a function

- A blank line between logical blocks; a long function splits its blocks with a short label comment, like densurbam3
  (`# load`, `# calculate`, `# draw`).
- Build lists and dicts with a `for` loop. A comprehension only for a plain one-line map without a condition
  (`[str(path) for path in files]`).
- `if` / `elif` / `else` and early returns instead of nested ternaries; one ternary at most per line.
- Name intermediate results (`scores`, `ranking`) instead of chaining many pandas calls in one expression.

## Comments

- A class has a one-line docstring that says what it is for. Methods have no docstring: the name says what they do.
- A comment only explains a why that the code cannot show (a Streamlit quirk, a business rule). Never restate the code.

## Other rules

- Paths with `pathlib`, built from `FileManager.DATA_ROOT`; never absolute. No `print` or `logging`.
- Errors the team can fix (a workbook, a file name) are returned or raised with a message in Spanish; the app shows it.
- Views stay thin: they call the classes of `1-src` and draw; no formula or file handling inside a view.
- No automated tests (project rule): validate by running the app and checking a country by hand.
- `uv run black .` formats (line length 120) and `uv run flake8 .` must pass.
