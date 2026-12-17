# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura del archivo Excel](#2-estructura-del-archivo-excel)
3. [Hojas de entrada](#3-hojas-de-entrada)
4. [Hojas de salida](#4-hojas-de-salida)
5. [Reglas del Excel](#5-reglas-del-excel)
6. [Carpetas y nombres de archivo](#6-carpetas-y-nombres-de-archivo)
7. [Trabajo con el Excel](#7-trabajo-con-el-excel)

# 1. Definición

El Excel es la única fuente de datos de la aplicación. Tiene los países, las dimensiones y variables que se miden, sus
pesos y el valor de cada variable en cada país y año. El equipo lo arma a mano con los datos de
`0-data/sources/<año>/` (ver [Fuentes de datos](Data-Sources.md)); la app no tiene ETL.

El Excel se conecta con el mapa por `PAIS_ID`: es el código ISO de 3 letras que también usa el GeoJSON (ver
[Estructura del GeoJSON](GeoJSON-Structure.md)).

# 2. Estructura del archivo Excel

| Hoja | Tipo | Descripción |
|---|---|---|
| `paises` | Entrada | Un país por fila, con su peso en el ranking |
| `dimensiones` | Entrada | Los grupos de variables y su peso en el índice |
| `variables` | Entrada | Lo que se mide, a qué dimensión pertenece, su peso y su dirección |
| `mediciones` | Entrada | El valor de cada variable en cada país y año |
| `radar` | Salida | El resultado del cálculo; la escribe la app al guardar un escenario |
| `configuracion` | Salida | De dónde salió el escenario; la escribe la app al guardar |

```mermaid
erDiagram
    paises ||--o{ mediciones : PAIS_ID
    dimensiones ||--o{ variables : DIMENSION_ID
    variables ||--o{ mediciones : VARIABLE_ID
```

# 3. Hojas de entrada

Los nombres de las hojas y de las columnas deben ser exactamente estos.

## 3.1 paises

| Columna | Qué es | Ejemplo |
|---|---|---|
| `PAIS_ID` | Código ISO de 3 letras; con él se dibuja el mapa | `MEX` |
| `PAIS_NOMBRE` | Nombre que se muestra | `México` |
| `PESO` | 0 a 1. Multiplica el puntaje del país; 0 lo saca del ranking (el país de origen) | `1` |
| `DESCRIPCION` | Nota libre | |

## 3.2 dimensiones

| Columna | Qué es | Ejemplo |
|---|---|---|
| `DIMENSION_ID` | Código corto | `MAC` |
| `DIMENSION_NOMBRE` | Nombre que se muestra | `Macroeconomía` |
| `PESO` | 0 a 1. Peso de la dimensión en el índice; no tiene que sumar 1, se reparte en proporción | `0.25` |
| `DESCRIPCION` | Qué mide la dimensión | |

## 3.3 variables

| Columna | Qué es | Ejemplo |
|---|---|---|
| `DIMENSION_ID` | Dimensión a la que pertenece | `MAC` |
| `VARIABLE_ID` | Código corto | `MAC_INFLACION` |
| `VARIABLE_NOMBRE` | Nombre que se muestra, con su unidad | `Inflación (%)` |
| `PESO` | 0 a 1. Peso dentro de su dimensión; se reparte en proporción | `0.2` |
| `DIRECCION` | `1` si un valor más alto es mejor, `-1` si un valor más bajo es mejor | `-1` |
| `FUENTE` | De dónde sale el dato | `FMI (World Economic Outlook)` |
| `DESCRIPCION` | Qué mide y cómo leerla | |

## 3.4 mediciones

| Columna | Qué es | Ejemplo |
|---|---|---|
| `PAIS_ID` | País de la hoja `paises` | `MEX` |
| `VARIABLE_ID` | Variable de la hoja `variables` | `MAC_INFLACION` |
| `AÑO` | Año del dato | `2025` |
| `VALOR` | El valor en su unidad original, sin normalizar | `4.61` |

Una fila por país, variable y año. Si falta un dato, se deja sin fila: la app reparte el peso entre las variables que
sí tienen dato y lo muestra en «datos disponibles».

# 4. Hojas de salida

Las escribe la app al guardar un escenario, para leer el resultado en Excel sin la app. **La app nunca las lee:** al
abrir un archivo recalcula todo desde las cuatro hojas de entrada.

| Hoja | Contenido |
|---|---|
| `radar` | Una fila por país: `PAIS_ID`, `PAIS_NOMBRE`, `PUESTO`, `INDICE`, `PESO`, `COBERTURA` y el puntaje 0-100 de cada dimensión y variable |
| `configuracion` | Columnas `ID` y `VALOR`: `ORIGEN` (archivo del que salió), `AÑO` usado y `FECHA_GUARDADO` |

# 5. Reglas del Excel

1. **Nombres**: hojas en minúscula y columnas en MAYÚSCULA, exactamente como arriba. Se pueden agregar columnas o
   hojas propias; la app las ignora.
2. **Identificadores**: cada `PAIS_ID`, `DIMENSION_ID` y `VARIABLE_ID` es único y no está vacío.
3. **Relaciones**: cada variable pertenece a una dimensión que existe, y cada medición usa un país y una variable que
   existen.
4. **Pesos**: todos (países, dimensiones y variables) van de 0 a 1. Al menos una dimensión y un país deben tener peso
   mayor que 0.
5. **Dirección**: solo `1` o `-1`.
6. **Mediciones**: números, sin celdas vacías y sin repetir país, variable y año.

Lo que la app revisa exactamente está en [Validaciones del Excel](Excel-Validations.md).

# 6. Carpetas y nombres de archivo

| Carpeta | Qué guarda |
|---|---|
| `0-data/scenarios/` | Todos los escenarios: `default.xlsx`, los guardados desde Simulación y los cargados en Configuración. La app abre siempre `default.xlsx`. |

Los nombres se guardan en minúscula, sin tildes ni espacios (`Escenario México` → `escenario_mexico.xlsx`) y nunca se
sobrescribe un archivo que ya existe: el escenario del que partió una simulación queda intacto. Para reemplazar o
borrar un escenario se hace directamente en la carpeta. Los archivos se pueden abrir con Excel directamente desde su carpeta.

# 7. Trabajo con el Excel

| Para… | Se hace así |
|---|---|
| Cambiar un dato | Se abre el Excel desde `0-data/scenarios/`, se edita y se guarda. La app lo vuelve a leer y a revisar sola, porque nota que el archivo cambió. |
| Agregar una variable | Una fila en `variables` (con su `DIMENSION_ID`, `PESO` y `DIRECCION`) y sus filas en `mediciones`, una por país y año. |
| Agregar un país | Una fila en `paises` con su código ISO de 3 letras y sus filas en `mediciones`. Para verse en el mapa, el país debe estar en el GeoJSON. |
| Agregar un año | Filas nuevas en `mediciones` con ese `AÑO`; aparece solo en el selector de año. |
| Sacar algo del índice sin borrarlo | `PESO` en 0: un país con 0 queda fuera del ranking, y una dimensión o variable con 0 no cuenta. |
| Cambiar el escenario de partida | Se reemplaza `default.xlsx` en la carpeta por el Excel que se quiera, con ese mismo nombre. |
| Guardar una simulación | Desde Simulación: crea un Excel nuevo con los pesos movidos y no toca el escenario base. |
| Cargar un Excel hecho fuera de la carpeta | Desde Configuración: se revisa antes de guardarlo y, si tiene errores, no se guarda. |

Tres cosas que conviene saber:

- Las hojas `radar` y `configuracion` son solo un informe. Si se editan a mano, la app no las tiene en cuenta.
- Mientras un Excel está abierto, Excel crea al lado un archivo `~$<nombre>.xlsx`. La app lo ignora.
- Un Excel con errores no se usa: la app muestra la lista de errores (ver [Validaciones del Excel](Excel-Validations.md))
  y deja escoger otro escenario.
