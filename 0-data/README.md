# 0-data

Los datos del proyecto. La aplicación lee los Excel de `validated/` y `scenarios/`; nunca lee `sources/`.

```text
0-data/
├── sources/        # fuentes: una carpeta por año, la app no la lee
│   └── 2026/       #   archivos originales descargados ese año, sin modificar, y su fuentes.xlsx
│       ├── fuentes.xlsx
│       └── banco_mundial_*.json
├── scenarios/      # escenarios de trabajo: guardados desde la app o cargados en Configuración
└── validated/      # escenarios aprobados; al abrir la app se muestra el más reciente
```

## Fuentes de cada año

Cada año tiene su propia carpeta en `sources/` con su `fuentes.xlsx`, porque de un año a otro pueden cambiar las
fuentes, los indicadores, las URL o los países con dato. Los años anteriores no se tocan: quedan como registro de dónde
salió cada versión del Excel.

`fuentes.xlsx` (hoja `descargas`) tiene una fila por fuente:

| Columna | Qué es |
|---|---|
| `FECHA` | Día de la descarga |
| `FUENTE` | Quién publica el dato |
| `URL` | De dónde se descarga; abrirla en el navegador repite la descarga |
| `ARCHIVO` | Nombre del archivo guardado en la misma carpeta del año (vacío si falta descargarlo) |
| `VARIABLE_ID` | Variables del Excel que alimenta (una o varias, separadas por coma) |
| `NOTAS` | Cobertura, alternativas y cómo se descarga |

En `2026/` las filas con archivo se descargaron solas desde la API del Banco Mundial (JSON, 2015-2025, los 18 países).
Las filas sin archivo (FMI, Heritage, ROE bancario, concentración, calificación soberana, EMBI) se descargan a mano
porque esos sitios no permiten la descarga automática o tienen licencia: al bajarlas, se guardan en `2026/` y se
completan `FECHA` y `ARCHIVO`.

Para un año nuevo: se crea `sources/<año>/`, se copia el `fuentes.xlsx` del año anterior como punto de partida, se
vacían `FECHA` y `ARCHIVO`, se ajustan las filas que cambiaron y se vuelve a descargar.

## Cómo se trabaja

1. Se descargan los archivos oficiales a `sources/<año>/`, sin cambios, y se anota cada descarga en el
   `fuentes.xlsx` de ese año.
2. A mano, se pasan los valores a un Excel con las cuatro hojas de abajo.
3. En la app, **Configuración → Cargar archivo**: se revisa la estructura y, si está bien, se guarda como escenario o
   como validado. Si tiene errores, se listan y no se guarda.
4. Se mueven los pesos en la pestaña **Simulación** (escenario temporal) y **Guardar** crea un Excel nuevo en `scenarios/`.
5. En **Configuración**, **Validar** copia un escenario a `validated/` (el escenario se conserva).

Los archivos se pueden abrir también directamente desde esta carpeta con Excel. Los nombres se guardan en minúscula y
sin tildes (`Escenario México` → `escenario_mexico.xlsx`); no se sobrescribe un archivo que ya existe.

## El Excel: cuatro hojas de entrada

Los nombres de las hojas y de las columnas deben ser exactamente estos.

| Hoja | Columna | Qué es |
|---|---|---|
| `paises` | `PAIS_ID` | Código ISO de 3 letras (`MEX`, `PAN`, `SLV`); con él se dibuja el mapa |
| | `PAIS_NOMBRE` | Nombre que se muestra |
| | `PESO` | 0 a 1. Multiplica el puntaje del país; 0 lo saca del ranking (Colombia, país de origen) |
| | `DESCRIPCION` | Nota libre |
| `dimensiones` | `DIMENSION_ID` | Código corto (`MAC`, `BAN`) |
| | `DIMENSION_NOMBRE` | Nombre que se muestra |
| | `PESO` | 0 a 1. Peso de la dimensión en el índice; no tiene que sumar 1, se reparte en proporción |
| | `DESCRIPCION` | Qué mide la dimensión |
| `variables` | `DIMENSION_ID` | Dimensión a la que pertenece |
| | `VARIABLE_ID` | Código corto (`MAC_INFLACION`) |
| | `VARIABLE_NOMBRE` | Nombre que se muestra, con su unidad: `Inflación (%)` |
| | `PESO` | 0 a 1. Peso dentro de su dimensión; se reparte en proporción |
| | `DIRECCION` | `1` si un valor más alto es mejor, `-1` si un valor más bajo es mejor |
| | `FUENTE` | De dónde sale el dato |
| | `DESCRIPCION` | Qué mide y cómo leerla |
| `mediciones` | `PAIS_ID`, `VARIABLE_ID`, `AÑO` | Una fila por país, variable y año |
| | `VALOR` | El valor en la unidad original (sin normalizar) |

Todos los pesos (países, dimensiones y variables) van de 0 a 1; un valor fuera de ese rango no pasa la validación.

Si falta un dato de un país, se deja sin fila: la aplicación reparte el peso entre las variables que sí tienen dato y lo
muestra en la columna de cobertura.

## Hojas de salida (las escribe la app al guardar un escenario)

| Hoja | Contenido |
|---|---|
| `radar` | Una fila por país: `PUESTO`, `INDICE`, `PESO`, `COBERTURA` y el puntaje 0-100 de cada dimensión y variable |
| `configuracion` | `ORIGEN` (archivo del que salió), `AÑO` usado y `FECHA_GUARDADO` |

Sirven para leer el resultado en Excel sin la app. La app no las usa: al abrir un archivo recalcula el radar desde las
cuatro hojas de entrada.

## Cómo se calcula el radar

1. Para cada país y variable se toma el último año disponible (o el año elegido en la aplicación).
2. Cada variable se lleva a 0-100 entre países: 100 el mejor, 0 el peor, según su `DIRECCION`.
3. Puntaje de la dimensión = promedio ponderado de sus variables.
4. Puntaje total = promedio ponderado de las dimensiones.
5. Índice = puntaje total × `PESO` del país. El ranking ordena por índice.

El detalle, con un ejemplo, qué hace la simulación con los pesos y los límites del método: [METHODOLOGY.md](../METHODOLOGY.md).
