# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura de carpetas](#2-estructura-de-carpetas)
3. [Lógica: 1-src](#3-lógica-1-src)
4. [Aplicación: 2-app](#4-aplicación-2-app)
5. [Flujo de un clic](#5-flujo-de-un-clic)
6. [Archivos de configuración](#6-archivos-de-configuración)

# 1. Definición

La aplicación es [_Streamlit_](https://streamlit.io/) con plantillas [_Jinja2_](https://jinja.palletsprojects.com/)
para lo que los widgets no hacen (tarjetas, ranking, barras con flecha) y [_Leaflet_](https://leafletjs.com/) para
los mapas. Sigue el patrón de densurbam3: **clases por responsabilidad** en `1-src` y **vistas delgadas** en `2-app`
que solo las llaman y dibujan.

No hay base de datos: los datos viven en los Excel de `0-data`, y el índice se calcula al vuelo cada vez que cambia el
archivo, el año o un peso.

# 2. Estructura de carpetas

```text
latam-expansion-radar/
├── 0-data/
│   ├── sources/<año>/      # descargas originales y fuentes.xlsx; la app no las lee
│   ├── scenarios/          # escenarios de trabajo
│   └── validated/          # escenarios aprobados
├── 1-src/                  # la lógica, plana: una clase por archivo, sin subcarpetas
├── 2-app/
│   ├── app.py              # pestañas, cabecera y contexto compartido
│   ├── components/         # piezas que usan varias vistas
│   ├── views/              # una clase por pestaña
│   ├── templates/          # plantillas Jinja2
│   └── static/             # app.css y latam.geojson, servidos en /app/static
├── docs/                   # esta documentación
└── .streamlit/config.toml  # tema y servidor
```

# 3. Lógica: 1-src

| Clase | Responsabilidad |
|---|---|
| `FileManager` | El único lugar que arma rutas y toca archivos: listar validados y escenarios (el más reciente primero), guardar con nombre saneado sin sobrescribir y validar (copiar un escenario a `validated/`). |
| `ExcelDataManager` | El único lugar que conoce los nombres en español de hojas y columnas. Lee el Excel y lo renombra a `countries`, `dimensions`, `variables`, `measurements`; al guardar hace lo contrario. |
| `ExcelValidator` | `validate` devuelve la lista de errores (el archivo no se usa) y `warnings` la de avisos (se usa, pero falta algo). Ver [Validaciones del Excel](Excel-Validations.md). |
| `RadarIndex` | La fórmula: último valor por año, normalización 0-100, promedios ponderados, cobertura e índice. Ver [Método de cálculo](Calculation-Method.md). |
| `ScenarioManager` | Aplica los pesos de Simulación sobre una copia de las tablas y arma el Excel de un escenario con las hojas `radar` y `configuracion`. |

Los módulos se importan por nombre (`from RadarIndex import RadarIndex`); `app.py` agrega `1-src` al path. Para
calcular sin la interfaz, desde `1-src`:

```powershell
uv run python -c "from FileManager import FileManager as F; from ExcelDataManager import ExcelDataManager as E; from RadarIndex import RadarIndex as R; print(R.calculate(E.to_tables(E.read_sheets(F.default_file())))['ranking'])"
```

# 4. Aplicación: 2-app

## 4.1 app.py

Arma la navegación de arriba (`st.navigation`), dibuja la cabecera (archivo, año y el botón a Simulación), carga y
valida el archivo (en caché por ruta y fecha de modificación), calcula el resultado con los pesos actuales y lo deja
en un diccionario `context` que lee cada pestaña.

## 4.2 views

| Vista | Pestaña |
|---|---|
| `RankingView` | Ranking |
| `VariableView` | Por variable |
| `CountryView` | Por país |
| `SimulationView` | Simulación (la única que dibuja los deslizadores y el formulario de guardar) |
| `CompareView` | Comparar (escoge su propio archivo y año por lado) |
| `ConfigView` | Configuración |

## 4.3 components

| Componente | Para qué |
|---|---|
| `VariablesPanel` | Guarda los pesos en `st.session_state` para que todas las pestañas los usen, y dibuja los deslizadores. |
| `ScenarioSummary` | Las tres tarjetas de arriba del Ranking. |
| `HtmlUtil` | Dibuja una plantilla Jinja2 con `st.html`. |
| `MapUtil` | Arma los datos del mapa Leaflet y lo muestra en `st.iframe`. |
| `ChartUtil` | La paleta azul, el color de cada puntaje y las gráficas Plotly. |

## 4.4 templates y static

Las plantillas solo dibujan: los colores y los números se calculan en Python. Las clases CSS compartidas están en
`static/app.css`, con el prefijo `lr-`.

| Plantilla | Qué dibuja |
|---|---|
| `cards.html` | Tarjetas de cifras |
| `ranking.html` | Lista de los primeros puestos con barra y cambio de puesto |
| `gauge.html` | Barras con flecha de fortalezas y debilidades |
| `map.html` | Mapa Leaflet; lee las fronteras de `/app/static/latam.geojson` |

# 5. Flujo de un clic

```mermaid
flowchart LR
    A[Excel] --> B[ExcelDataManager<br>read_sheets]
    B --> C[ExcelValidator<br>validate y warnings]
    C --> D[ExcelDataManager<br>to_tables]
    D --> E[ScenarioManager<br>apply_weights]
    E --> F[RadarIndex<br>calculate]
    F --> G[Vista]
```

Mover un deslizador vuelve a correr desde `apply_weights`; cambiar de archivo, desde el principio. Guardar hace el
camino de vuelta: `ScenarioManager.build` → `ExcelDataManager` → `FileManager.save`.

# 6. Archivos de configuración

| Archivo | Para qué |
|---|---|
| `.streamlit/config.toml` | Tema (colores, tipografía) y `enableStaticServing` para servir `2-app/static` |
| `pyproject.toml` | Dependencias y configuración de ruff |
| `uv.lock` / `requirements.txt` | Versiones exactas para uv / pip |
| `CLAUDE.md` y `.claude/rules/` | Reglas para el asistente de código |
