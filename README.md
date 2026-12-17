# Latam Expansion Radar

Simulador para decidir a qué países de Latinoamérica conviene expandirse. Combina variables públicas de
macroeconomía, microeconomía, libertad económica, mercado de capitales y sistema bancario en un índice por país; deja
mover los pesos, guardar escenarios, compararlos y marcar los aprobados como validados.

## Estructura

```text
latam-expansion-radar/
├── 0-data/     # fuentes por año, escenarios y validados
├── 1-src/      # la lógica, una clase por archivo
├── 2-app/      # la aplicación web (Streamlit + plantillas HTML)
└── docs/       # la documentación
```

## Inicio rápido

Con [uv](https://docs.astral.sh/uv/) instalado, desde la carpeta del proyecto:

```powershell
uv sync
```

```powershell
uv run streamlit run 2-app/app.py
```

Se abre en `http://localhost:8501`. La instalación con pip y los problemas frecuentes están en
[Entorno de desarrollo](docs/Dev-Environment.md).

## Documentación

| | |
|---|---|
| **Primeros pasos** | [Glosario](docs/Glossary.md) · [Guía de uso](docs/User-Guide.md) |
| **Instalación** | [Entorno de desarrollo](docs/Dev-Environment.md) |
| **Desarrollo** | [Arquitectura de la aplicación](docs/App-Architecture.md) · [Buenas prácticas](docs/Best-Practices.md) |
| **Datos y formatos** | [Estructura del Excel](docs/Excel-Structure.md) · [Validaciones del Excel](docs/Excel-Validations.md) · [Estructura del GeoJSON](docs/GeoJSON-Structure.md) · [Fuentes de datos](docs/Data-Sources.md) |
| **Cálculo** | [Método de cálculo](docs/Calculation-Method.md) |

El índice completo está en [docs/README.md](docs/README.md).
