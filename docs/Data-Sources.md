# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura de la carpeta de fuentes](#2-estructura-de-la-carpeta-de-fuentes)
3. [El registro fuentes.xlsx](#3-el-registro-fuentesxlsx)
4. [Fuentes de 2026](#4-fuentes-de-2026)
5. [Preparar un año nuevo](#5-preparar-un-año-nuevo)

# 1. Definición

`0-data/sources/` guarda los archivos originales de donde salen los valores del Excel, tal como se descargaron, y un
registro de cada descarga. Sirve para saber de dónde salió cada número y para repetir la descarga. **La app nunca lee
esta carpeta:** el equipo pasa los valores al Excel a mano (ver [Estructura del Excel](Excel-Structure.md)).

# 2. Estructura de la carpeta de fuentes

```text
0-data/sources/
└── 2026/                       # una carpeta por año
    ├── fuentes.xlsx            # el registro de las descargas de ese año
    └── banco_mundial_*.json    # los archivos originales, sin modificar
```

Cada año tiene su propia carpeta y su propio `fuentes.xlsx`, porque de un año a otro pueden cambiar las fuentes, los
indicadores, las URL o los países con dato. Los años anteriores no se tocan: quedan como registro de dónde salió cada
versión del Excel.

# 3. El registro fuentes.xlsx

Hoja `descargas`, una fila por fuente:

| Columna | Qué es |
|---|---|
| `FECHA` | Día de la descarga |
| `FUENTE` | Quién publica el dato |
| `URL` | De dónde se descarga; abrirla en el navegador repite la descarga |
| `ARCHIVO` | Nombre del archivo guardado en la carpeta del año (vacío si falta descargarlo) |
| `VARIABLE_ID` | Variables del Excel que alimenta (una o varias, separadas por coma) |
| `NOTAS` | Cobertura, alternativas y cómo se descarga |

# 4. Fuentes de 2026

| Fuente | Cómo se obtiene | Estado |
|---|---|---|
| Banco Mundial (WDI, API) | Descarga automática en JSON, 2015-2025, los 18 países | 12 archivos descargados |
| FMI (World Economic Outlook) | A mano | Pendiente |
| Heritage Foundation (Index of Economic Freedom) | A mano (licencia) | Pendiente |
| FMI (Financial Soundness Indicators) | A mano | Pendiente |
| Banco Mundial (Global Financial Development) | A mano | Pendiente |
| Calificación soberana y EMBI | A mano (licencia) | Pendiente |

Las fuentes pendientes no permiten la descarga automática o tienen licencia. Al bajarlas se guardan en
`sources/2026/` y se completan `FECHA` y `ARCHIVO` en el registro. Mientras tanto, los valores del Excel de esas
variables son ilustrativos (su `FUENTE` lo dice).

# 5. Preparar un año nuevo

1. Crear `0-data/sources/<año>/`.
2. Copiar el `fuentes.xlsx` del año anterior como punto de partida.
3. Vaciar `FECHA` y `ARCHIVO`, y ajustar las filas que cambiaron.
4. Descargar de nuevo cada fuente a la carpeta del año, sin modificar los archivos, y completar el registro.
5. Pasar los valores a un Excel nuevo y cargarlo en Configuración (ver [Guía de uso](User-Guide.md)).
