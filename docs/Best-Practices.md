# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura y nombres](#2-estructura-y-nombres)
3. [Python](#3-python)
4. [Interfaz](#4-interfaz)
5. [Revisión del código](#5-revisión-del-código)
6. [Commits](#6-commits)
7. [Documentación](#7-documentación)

# 1. Definición

Las reglas para mantener el proyecto pequeño y fácil de leer. Las versiones completas, para el asistente de código,
están en `.claude/rules/project-structure.md` y `.claude/rules/python.md`.

# 2. Estructura y nombres

- Menos carpetas y archivos es mejor: sin pruebas automáticas, sin scripts de datos de ejemplo y sin subpaquetes en
  `1-src`.
- El código, los nombres de archivo y los identificadores van en inglés; el Excel (hojas, columnas) y todo lo que lee
  una persona, en español.
- Una clase por archivo y el archivo se llama como la clase: `*Manager` y `*Validator` para archivos y datos, `*View`
  para pestañas, `*Util` para ayudas estáticas de la app.
- Hojas del Excel en minúscula (`paises`), columnas en MAYÚSCULA (`PAIS_ID`).
- Carpetas y archivos de datos en minúscula, sin tildes ni espacios; `FileManager.file_name` los sanea al guardar.
- Ningún nombre de marca o institución en el código, la interfaz, la documentación ni el Excel.

# 3. Python

El código lo leen personas que no programan todos los días: se escribe sencillo, con aire y con el estilo de
densurbam3. Lo formatea black (líneas de hasta 120 caracteres) y lo revisa flake8.

**Archivos y clases**

- Una clase por archivo, con métodos estáticos. `1-src` no tiene subcarpetas: las clases se importan por su nombre
  (`from ExcelDataManager import ExcelDataManager`).
- Las constantes van en MAYÚSCULA al comienzo de la clase, agrupadas con una línea en blanco. No hay constantes sueltas
  en el módulo, salvo las claves de sesión de `app.py`, que no tiene clase.
- Los imports van en tres bloques separados por una línea en blanco: librerías, clases de `1-src` y, en la app,
  `components` y `views`.

**Dentro de una función**

- Una línea en blanco entre bloques. Una función larga marca sus bloques con un comentario corto, como en densurbam3
  (`# map`, `# ranking`, `# calculate`).
- Las listas y diccionarios se arman con un ciclo `for`. Una comprensión solo para algo de una línea y sin condición.
- `if` / `else` y retornos tempranos en vez de condicionales anidados en una sola línea.
- Los resultados intermedios llevan nombre (`scores`, `ranking`) en vez de encadenar muchas operaciones de pandas.

```python
# así no
missing = [column for column in columns if column not in sheet.columns]

# así sí
missing = []
for column in columns:
    if column not in sheet.columns:
        missing.append(column)
```

```python
# así no
return steps.map(lambda step: "" if pd.isna(step) else "=" if step == 0 else f"▲ {step}" if step > 0 else f"▼ {-step}")

# así sí
if pd.isna(step):
    return ""
if step == 0:
    return "="
if step > 0:
    return f"▲ {step}"

return f"▼ {-step}"
```

**Comentarios**

- Una clase tiene un docstring de una línea que dice para qué sirve. Los métodos no llevan docstring: su nombre lo dice.
- Un comentario solo explica un porqué que el código no muestra (una regla del negocio, una particularidad de
  Streamlit). Nunca repite el código.

**Otras reglas**

- Rutas con `pathlib`, armadas desde `FileManager.DATA_ROOT`; nunca absolutas. Sin `print` ni `logging`.
- Los errores que el equipo puede corregir (un Excel, un nombre de archivo) se devuelven con un mensaje en español y
  la app los muestra.
- Las vistas son delgadas: llaman a las clases de `1-src` y dibujan; ninguna fórmula ni manejo de archivos dentro de
  una vista.
- En Streamlit, el valor de un widget se cambia asignando su clave antes de dibujarlo, nunca borrándola. Lo que debe
  sobrevivir al cambio de pestaña vive en claves propias de la sesión, no en la del widget.
- Para validar un cambio se abre la app y se revisa un país a mano (por ejemplo, México: índice 67.71 con
  `scenarios/default.xlsx`).

# 4. Interfaz

- Una sola familia de azules: más pálido es menos atractivo, más profundo es más atractivo
  (`#f3f7fc` → `#7eaad8` → `#2f6db3` → `#0b3a75`). Los controles usan `#2f6db3`.
- Los cambios de puesto van en texto (▲▼), nunca en color.
- Una excepción a los azules son las barras con flecha de Por país (rojo → verde hacia el lado bueno), que
  siempre llevan las palabras «mejor» y «peor».
- La otra: la simulación sin guardar siempre se ve en amarillo (su opción en los selectores, el botón de la cabecera y la
  etiqueta de Simulación): avisa que esos pesos no están guardados en ningún Excel.
- Dos palabras, nunca otras: **escenario** es un Excel guardado y **simulación sin guardar** son los pesos movidos
  que aún no se guardan.
- Textos cortos y directos: una idea por frase, sin repetir lo que ya se ve (`A vs B`, no «Cómo cambia el ranking
  de A a B»).
- Cada bloque de contenido es una tarjeta con borde y título en negrilla.
- Lo que los widgets no hacen va en una plantilla Jinja2 de `2-app/templates`; las plantillas solo dibujan, los
  colores y números se calculan en Python.

# 5. Revisión del código

Antes de guardar un cambio, formatear y revisar:

```powershell
uv run black .
```

```powershell
uv run flake8 .
```

Si una dependencia cambió, regenerar `requirements.txt` (ver [Entorno de desarrollo](Dev-Environment.md)).

# 6. Commits

- Commits pequeños a medida que avanza el trabajo, cada uno con un solo tema; nunca un commit grande al final.
- El mensaje empieza con su tipo y sigue en español: `feat:` algo nuevo, `fix:` una corrección, `refactor:` el
  código cambia pero el resultado no, `style:` textos o formato, `docs:` documentación, `build:` dependencias y
  herramientas.
- Si el porqué no es obvio, va en el cuerpo del mensaje (por ejemplo, qué fallaba y por qué).

# 7. Documentación

Un cambio en una ruta, una hoja, una columna o la fórmula actualiza en el mismo cambio la página que le corresponde:

| Si cambia… | Se actualiza |
|---|---|
| Hojas, columnas o reglas del Excel | [Estructura del Excel](Excel-Structure.md) y [Validaciones del Excel](Excel-Validations.md) |
| La fórmula o los pesos | [Método de cálculo](Calculation-Method.md) |
| Una pestaña | [Guía de uso](User-Guide.md) |
| Carpetas o clases | [Arquitectura de la aplicación](App-Architecture.md) |
| Dependencias o instalación | [Entorno de desarrollo](Dev-Environment.md) |
| Fuentes de un año | `0-data/sources/<año>/fuentes.xlsx` y [Fuentes de datos](Data-Sources.md) |
